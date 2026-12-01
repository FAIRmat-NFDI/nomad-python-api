import ast

import numpy as np
import pytest
from nomad.datamodel.metainfo.workflow import Workflow
from nomad.metainfo import Quantity
from runschema.calculation import Calculation

from nomad_python_api.data import Entry
from nomad_python_api.exceptions import DataModelMismatchError
from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.stubs import _quantity_type, generate_stubs


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as value:
        yield value


def test_entry_data_as_returns_the_exact_native_instance(client, monkeypatch):
    value = Calculation(n_scf_iterations=4)
    monkeypatch.setattr(Entry, "data", property(lambda self: value))
    entry = Entry("E1", client=client)

    assert entry.data_as(Calculation) is value
    with pytest.raises(DataModelMismatchError, match="Workflow"):
        entry.data_as(Workflow)
    with pytest.raises(TypeError, match="native NOMAD"):
        entry.data_as(dict)


def test_entry_data_as_reports_mapping_definition(client, monkeypatch):
    value = {"m_def": "institute.schema.Measurement", "serial": "A-1"}
    monkeypatch.setattr(Entry, "data", property(lambda self: value))
    with pytest.raises(DataModelMismatchError) as caught:
        Entry("E1", client=client).data_as(Calculation)
    assert caught.value.actual == "institute.schema.Measurement"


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
