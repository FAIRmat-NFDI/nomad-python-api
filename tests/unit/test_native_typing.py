import ast

import numpy as np
import pytest
from nomad.datamodel.metainfo.workflow import Workflow
from nomad.datamodel import EntryArchive
from nomad.datamodel.data import EntryData
from nomad.metainfo import MSection, Quantity
from runschema.calculation import Calculation

from nomad_python_api.data import ArchiveModelBinding, DataModelBinding, Entry
from nomad_python_api.exceptions import DataModelMismatchError
from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.stubs import _quantity_type, generate_stubs


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as value:
        yield value


def test_entry_data_as_model_returns_the_exact_native_instance(client, monkeypatch):
    value = Calculation(n_scf_iterations=4)
    monkeypatch.setattr(Entry, "data", property(lambda self: value))
    entry = Entry("E1", client=client)

    assert entry.data_as_model(Calculation) is value
    with pytest.raises(DataModelMismatchError, match="Workflow"):
        entry.data_as_model(Workflow)
    with pytest.raises(TypeError, match="native NOMAD"):
        entry.data_as_model(dict)


def test_entry_data_as_model_reports_mapping_definition(client, monkeypatch):
    value = {"m_def": "institute.schema.Measurement", "serial": "A-1"}
    monkeypatch.setattr(Entry, "data", property(lambda self: value))
    with pytest.raises(DataModelMismatchError) as caught:
        Entry("E1", client=client).data_as_model(Calculation)
    assert caught.value.actual == "institute.schema.Measurement"


def test_model_bindings_delegate_to_entry_and_preserve_identity(client, monkeypatch):
    value = EntryData()
    archive = EntryArchive(data=value)
    entry = Entry("E1", client=client)
    monkeypatch.setattr(Entry, "data", property(lambda self: value))
    monkeypatch.setattr(type(entry.archive), "m_load", lambda self, *items: self)
    monkeypatch.setattr(type(entry.archive), "native", property(lambda self: archive))

    data_binding = DataModelBinding(EntryData)
    archive_binding = ArchiveModelBinding[EntryArchive](data_binding)

    assert data_binding.bind(entry) is value
    assert entry.data_as_model(data_binding) is value
    assert archive_binding.bind(entry) is archive
    assert entry.archive_as_model(archive_binding) is archive


def test_model_bindings_reject_non_native_models():
    with pytest.raises(TypeError, match="native NOMAD"):
        DataModelBinding(dict)
    with pytest.raises(TypeError, match="data_model"):
        ArchiveModelBinding(dict)


def test_generated_binding_accepts_same_qualified_native_definition(client, monkeypatch):
    class LocalCalculationDeclaration(MSection):
        pass

    LocalCalculationDeclaration.m_def = Calculation.m_def
    value = Calculation(n_scf_iterations=7)
    monkeypatch.setattr(Entry, "data", property(lambda self: value))

    binding = DataModelBinding(LocalCalculationDeclaration)
    assert Entry("E1", client=client).data_as_model(binding) is value


def test_generate_stubs_for_explicit_installed_models(tmp_path):
    written = generate_stubs([Calculation], tmp_path, include_related=False)
    assert len(written) == 1 and written[0].suffix == ".pyi"
    source = written[0].read_text(encoding="utf-8")
    ast.parse(source)
    assert "class Calculation" in source
    assert "n_scf_iterations: int | None" in source
    assert "def __init__" in source

    with pytest.raises(FileExistsError):
        generate_stubs([Calculation], tmp_path, include_related=False)
    assert generate_stubs([Calculation], tmp_path, include_related=False, overwrite=True) == written


def test_generate_stubs_validates_models_and_bounds(tmp_path):
    with pytest.raises(TypeError):
        generate_stubs([], tmp_path)
    with pytest.raises(TypeError):
        generate_stubs([dict], tmp_path)
    with pytest.raises(ValueError):
        generate_stubs([Calculation], tmp_path, max_models=0)


def test_generate_stubs_preserves_complex_scalar_type():
    assert _quantity_type(Quantity(type=np.complex128)) == "complex"
