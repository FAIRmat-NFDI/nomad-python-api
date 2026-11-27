from datetime import datetime, timezone

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, models, units
from nomad_python_api.data import Section, SectionList
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.models._definitions import QuantityDefinition, convert_value


def test_lookup_by_every_name_form():
    full = models.get("simulationworkflowschema.geometry_optimization.GeometryOptimization")
    assert full is models.get("simulationworkflowschema.GeometryOptimization")
    assert models.get("nomad.datamodel.metainfo.eln.ELNSample") is models.eln.ELNSample
    assert models.get("no.such.Definition") is None and models.get(None) is None
    assert models.nomad_version() == "2.0.1"
    with pytest.raises(AttributeError):
        models.not_a_module


def test_inheritance_and_merged_members():
    from nomad_python_api.models import basesections, eln

    assert issubclass(eln.ELNProcess, basesections.Process) and issubclass(eln.ELNProcess, basesections.Activity)
    assert issubclass(basesections.Activity, Section)
    definition = eln.ELNProcess._m_definition
    assert {"datetime", "end_time", "method", "lab_id"} <= set(definition.all_quantities)
    assert definition.all_sub_sections["steps"].repeats and definition.all_quantities["datetime"].type == "datetime"
    assert definition.cls is eln.ELNProcess and definition.name == "ELNProcess"


def test_every_unit_parses_and_every_class_imports():
    from nomad_python_api.models._generated._index import INDEX

    classes = {models.get(alias) for alias in INDEX}
    assert None not in classes and len(classes) >= 890
    for cls in classes:
        for quantity in cls._m_definition.quantities.values():
            if quantity.unit:
                units.unit(quantity.unit)


def test_convert_value():
    stamp = QuantityDefinition("t", "datetime")
    assert convert_value(stamp, "2026-11-21T08:00:00Z") == datetime(2026, 11, 21, 8, tzinfo=timezone.utc)
    assert convert_value(stamp, "not a date") == "not a date"
    energy = QuantityDefinition("e", "float", unit="joule")
    assert isinstance(convert_value(energy, -1.6e-19), units.Quantity)
    assert convert_value(energy, None) is None and convert_value(QuantityDefinition("n", "int"), 3) == 3


ARCHIVE = {
    "run": [{"program": {"name": "VASP"}, "calculation": [{"energy": {"total": {"value": -1.6e-19}}}]}],
    "workflow2": {"m_def": "simulationworkflowschema.GeometryOptimization", "results": {"optimization_steps": 2}},
    "data": {"m_def": "../upload/raw/x.archive.yaml#/definitions/section_definitions/0", "custom": 1.5,
             "datetime": "2026-01-01T00:00:00+00:00"},
}


@pytest.fixture
def entry(nomad_http):
    def respond(request):
        import json

        if not request.url.path.endswith("/archive/query"):
            return httpx.Response(404, json={"detail": "not found"})     # e.g. the custom schema file
        required = json.loads(request.content)["required"]
        archive = {k: v for k, v in ARCHIVE.items() if required == "*" or k in required}
        return httpx.Response(200, json={"entry_id": "E1", "data": {"entry_id": "E1", "upload_id": "UP1",
                                                                    "archive": archive}})

    nomad_http.respond = respond
    with NomadClient(credential=BearerTokenCredential("token")) as client:
        yield client.data.entry("E1")


def test_sections_are_typed(entry):
    from nomad_python_api.models import runschema, simulationworkflowschema, workflow

    assert isinstance(entry.run, SectionList) and isinstance(entry.run[0], runschema.Run)
    assert isinstance(entry.run[0].program, runschema.Program)
    assert isinstance(entry.workflow2, simulationworkflowschema.GeometryOptimization)
    assert isinstance(entry.workflow2, workflow.Workflow)
    assert repr(entry.run[0].program) == "<Program /run/0/program: name>"
    assert entry.run[0].calculation[0].energy.total.value.unit == units.unit("joule")


def test_defined_but_absent_and_typos(entry):
    run = entry.run[0]
    assert run.system is not None and len(run.system) == 0          # repeating: empty list
    assert run.program.version is None                               # quantity: None
    assert "version" in dir(run.program) and "version" not in run.program
    with pytest.raises(AttributeError, match="Did you mean name"):
        run.program.nmae
    with pytest.raises(KeyError):
        run.program["nmae"]
    assert run.m_def == "runschema.run.Run"                           # from the definition
    assert entry.workflow2.m_def == "simulationworkflowschema.GeometryOptimization"   # as stored


def test_unknown_definitions_fall_back(entry):
    data = entry.data                                                 # custom m_def: parent's definition
    assert type(data).__name__ == "EntryData" and data.custom == 1.5
    assert isinstance(data.datetime, str)                             # not defined by EntryData
    assert data.m_definition.qualified_name == "nomad.datamodel.data.EntryData"
    assert Section.__name__ == "Section"
