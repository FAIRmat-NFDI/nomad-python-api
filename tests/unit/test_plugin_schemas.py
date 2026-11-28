import json
from pathlib import Path

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, Scope
from nomad_python_api import schema as schema_module
from nomad_python_api.data import Entry
from nomad_python_api.data._plugins import PluginSchemas, definition_from_json_schema, python_source
from nomad_python_api.exceptions import SchemaNotFoundError
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.models import basesections, eln, runschema

REAL = Path(__file__).parent / "fixtures" / "jsonschema"              # shortened copies of Central's replies
OASIS = Path(__file__).parents[1] / "snippets" / "data" / "fixtures" / "hu_oasis"
XPS = "hu_lab.schema_packages.xps.XPSMeasurement"


def real(name):
    return json.loads((REAL / f"{name}.json").read_text(encoding="utf-8"))


def oasis_schema(name):
    return json.loads((OASIS / "schemas" / f"{name}.json").read_text(encoding="utf-8"))


# ── converting NOMAD's JSON Schema ─────────────────────────────────────────────
def test_real_eln_sample_matches_the_generated_class():
    definition, bases = definition_from_json_schema("nomad.datamodel.metainfo.eln.ELNSample",
                                                    real("nomad.datamodel.metainfo.eln.ELNSample"))
    generated = eln.ELNSample._m_definition
    assert sorted(bases) == sorted(b._m_definition.qualified_name for b in eln.ELNSample.__bases__)
    assert set(definition.quantities) == set(generated.quantities)
    assert set(definition.sub_sections) == set(generated.sub_sections)
    assert definition.quantities["tags"].shape == ("*",) and definition.quantities["tags"].type == "str"
    assert definition.definition_id and len(definition.definition_id) == 40


def test_real_references_units_subsections_and_enums():
    name = "runschema.calculation.BaseCalculation"
    calculation, _ = definition_from_json_schema(name, real(name))
    assert calculation.quantities["system_ref"].type == "reference"
    assert calculation.quantities["system_ref"].target == "runschema.system.System"
    assert calculation.quantities["time_calculation"].unit == runschema.Calculation._m_definition.all_quantities[
        "time_calculation"].unit
    assert calculation.sub_sections["energy"].section == "runschema.calculation.Energy"
    assert calculation.sub_sections["dos_electronic"].repeats is True
    energy, _ = definition_from_json_schema("runschema.calculation.Energy", real(name)["$defs"]["runschema.calculation.Energy"])
    assert energy.quantities["fermi"].unit == "joule" and energy.sub_sections["contributions"].repeats
    material, _ = definition_from_json_schema("nomad.datamodel.results.Material", real("nomad.datamodel.results.Material"))
    elements = material.quantities["elements"]
    assert (elements.type, elements.shape) == ("enum", ("0..*",)) and "Si" in elements.values
    assert material.quantities["n_elements"].type == "int" and not material.sub_sections["symmetry"].repeats


# ── the registry ───────────────────────────────────────────────────────────────
@pytest.fixture
def server(nomad_http):
    calls = []
    archive = json.loads((OASIS / "project" / "archive_E_xps.json").read_text(encoding="utf-8"))

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        calls.append(path)
        if path.startswith("/schemas/"):
            name = path.removeprefix("/schemas/")
            file = OASIS / "schemas" / f"{name}.json"
            return httpx.Response(200, json=json.loads(file.read_text())) if file.exists() else httpx.Response(404)
        if path == "/entries/E1/archive/query":
            return httpx.Response(200, json={"entry_id": "E1", "data": {"entry_id": "E1", "upload_id": "UPX",
                                                                        "archive": {"data": archive["data"]}}})
        return httpx.Response(404)

    nomad_http.respond = respond
    return calls


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t", endpoint="https://oasis.example.org/api/v1")) as c:
        yield c


@pytest.fixture(autouse=True)
def fresh_registry():
    saved = dict(schema_module._REGISTRY)
    yield
    schema_module._REGISTRY.clear()
    schema_module._REGISTRY.update(saved)


def test_get_schema_operation(client, server):
    assert client.metainfo.get_schema(XPS)["title"] == "XPSMeasurement"
    assert client.metainfo.get_operation_info("get_schema").required_scopes == {Scope.SCHEMAS_READ}
    with pytest.raises(SchemaNotFoundError, match="plugin installed"):
        client.metainfo.get_schema("hu_lab.schema_packages.xps.Missing")
    with pytest.raises(ValueError, match="full class name"):
        client.metainfo.get_schema("../upload/raw/x.archive.yaml#/definitions/section_definitions/0")


def test_plugin_data_is_typed_at_every_depth(client, server):
    data = Entry("E1", client=client).data
    assert type(data).__name__ == "XPSMeasurement" and isinstance(data, basesections.Measurement)
    assert data.excitation_energy.eV == 1486.6
    peak = data.regions[0].peaks[1]
    assert type(peak).__name__ == "Peak" and peak.position.eV == 103.4
    assert server.count(f"/schemas/{XPS}") == 1 and not any("Region" in c or "Peak" in c for c in server)


def test_registry_caches_hits_and_misses_and_skips_generated(client, server):
    plugins: PluginSchemas = client.data._plugins
    assert plugins.lookup(XPS) is plugins.lookup(XPS + "@" + "0" * 40)
    assert plugins.lookup("hu_lab.schema_packages.xps.Missing") is None
    assert plugins.lookup("hu_lab.schema_packages.xps.Missing") is None
    assert server.count("/schemas/hu_lab.schema_packages.xps.Missing") == 1
    assert plugins.lookup("nomad.datamodel.metainfo.eln.ELNSample") is eln.ELNSample
    assert plugins.lookup("../upload/raw/schema.archive.yaml#/definitions/section_definitions/0") is None
    assert len(server) == 2


def test_unreachable_schemas_fall_back_to_the_parent(client, nomad_http):
    archive = json.loads((OASIS / "project" / "archive_E_xps.json").read_text(encoding="utf-8"))

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        if path.startswith("/schemas/"):
            return httpx.Response(403, json={"detail": "schemas:read missing"})
        return httpx.Response(200, json={"entry_id": "E1", "data": {"entry_id": "E1", "upload_id": "UPX",
                                                                    "archive": {"data": archive["data"]}}})

    nomad_http.respond = respond
    data = Entry("E1", client=client).data
    assert type(data).__name__ == "EntryData" and data.excitation_energy == 1486.6    # as stored, no unit


# ── your own classes ───────────────────────────────────────────────────────────
def test_custom_section_with_a_plugin_name():
    from typing import Annotated

    from nomad_python_api.schema import CustomSection, unit
    from nomad_python_api.units import Quantity

    namespace = {"__annotations__": {"excitation_energy": Annotated[Quantity, unit("eV")]}, "__module__": __name__}
    cls = type("XPSMeasurement", (CustomSection, basesections.Measurement), namespace, name=XPS)
    definition = cls._m_definition
    assert (definition.qualified_name, definition.name) == (XPS, "XPSMeasurement")
    assert schema_module.registered(XPS) is cls


def test_normalize_runs_innermost_first():
    from nomad_python_api.schema import CustomSection, normalize

    order = []

    class Inner(CustomSection):
        value: float

        def normalize(self):
            order.append("inner")
            self.value = 2.0

    class Outer(CustomSection):
        inner: list[Inner]
        total: float

        def normalize(self):
            order.append("outer")
            self.total = sum(item.value for item in self.inner)

    data = Outer(inner=[Inner(value=1.0), Inner(value=1.0)])
    normalize(data)
    assert order == ["inner", "inner", "outer"] and data.total == 4.0
    assert data._values["inner"][0]["value"] == 2.0


def test_python_source_compiles_and_names_bases(client, server):
    xps = client.data._plugins.lookup(XPS)
    arxps = client.data._plugins.lookup("hu_lab.schema_packages.xps.AngleResolvedXPS")
    text = python_source([arxps], title="test", resolve=client.data._plugins.lookup)
    assert text.index("class Peak(") < text.index("class Region(") < text.index("class XPSMeasurement(")
    assert "class AngleResolvedXPS(XPSMeasurement," in text and "basesections.Measurement" in text
    namespace: dict = {"__name__": "generated_schemas"}
    exec(compile(text, "generated_schemas.py", "exec"), namespace)
    assert namespace["XPSMeasurement"]._m_definition.qualified_name == XPS
    assert xps is not None
