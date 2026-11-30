from __future__ import annotations

import subprocess
import sys
from types import ModuleType

from nomad.datamodel import EntryArchive
from nomad.datamodel.metainfo.basesections.v1 import Process
from nomad.datamodel.metainfo.eln import ELNProcess, ELNSample
from nomad.metainfo import MSection, Package, Section
from runschema.calculation import Calculation

from nomad_python_api.data._metainfo import section_class


def test_models_are_imported_from_their_owning_packages():
    assert section_class(ELNSample.m_def.qualified_name()) is ELNSample
    assert section_class("runschema.calculation.Calculation") is Calculation
    assert section_class("runschema.Calculation") is Calculation


def test_native_metainfo_owns_inheritance_and_definitions():
    assert issubclass(ELNProcess, Process)
    assert issubclass(ELNProcess, MSection)
    assert isinstance(ELNProcess.m_def, Section)
    assert "name" in ELNProcess.m_def.all_quantities


def test_native_archive_round_trip_uses_real_objects():
    archive = EntryArchive.m_from_dict({
        "data": {
            "m_def": "nomad.datamodel.metainfo.eln.ELNSample",
            "name": "sample-1",
        }
    })

    assert isinstance(archive, EntryArchive)
    assert isinstance(archive.data, ELNSample)
    assert archive.data.name == "sample-1"
    assert archive.m_to_dict(with_meta=True)["data"]["m_def"] == ELNSample.m_def.qualified_name()


def test_unknown_server_definition_does_not_import_a_module():
    name = "server_controlled_package.must_not_import.Section"
    assert section_class(name) is None
    assert "server_controlled_package" not in sys.modules


def test_class_registered_after_first_lookup_becomes_visible(monkeypatch):
    section_class("nomad.datamodel.EntryArchive")
    module = ModuleType("test_late_oasis_plugin")
    module.m_package = Package(name=module.__name__)
    monkeypatch.setitem(sys.modules, module.__name__, module)
    LateSection = type("LateSection", (MSection,), {"__module__": module.__name__, "m_def": Section()})
    module.LateSection = LateSection
    module.m_package.__init_metainfo__()

    assert section_class(f"{module.__name__}.LateSection") is LateSection


def test_supported_model_packages_import_in_a_clean_process():
    source = """
from nomad.datamodel import EntryArchive
from nomad.datamodel.metainfo.eln import ELNSample
from runschema.calculation import Calculation
from simulationworkflowschema.single_point import SinglePoint
from nomad_simulations.schema_packages.general import Simulation
assert all(value.m_def for value in (EntryArchive, ELNSample, Calculation, SinglePoint, Simulation))
"""
    result = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr


def test_core_definition_lookup_initializes_in_a_clean_process():
    source = """
from nomad_python_api.data._metainfo import section_class
assert section_class("nomad.datamodel.metainfo.eln.ELNAnalysis").__name__ == "ELNAnalysis"
assert section_class("nomad.datamodel.metainfo.basesections.v1.Activity").__name__ == "Activity"
assert section_class("nomad.datamodel.data.EntryData").__name__ == "EntryData"
"""
    result = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
