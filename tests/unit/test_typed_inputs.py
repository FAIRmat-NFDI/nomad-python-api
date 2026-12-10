import json
from datetime import datetime

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, units
from nomad_python_api._core.values import archive_required, metadata_required, order_value, query_value
from nomad_python_api.data import A, Entries, Entry, F, Selection
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.metainfo import PackageDefinitionResponse
from nomad.datamodel import results

ARCHIVE = {"run": [{"program": {"name": "VASP"}, "calculation": [
    {"energy": {"total": {"value": -1.6e-19}}, "n_scf_iterations": 5},
    {"energy": {"total": {"value": -1.7e-19}}, "n_scf_iterations": 3}]}],
    "results": {"material": {"chemical_formula_hill": "Si2"}}}


def select(data, required):
    if required == "*" or not isinstance(data, dict):
        return data
    picked = {}
    for key, sub in required.items():
        if key in data:
            value = data[key]
            picked[key] = [select(v, sub) for v in value] if isinstance(value, list) else select(value, sub)
    return picked


@pytest.fixture
def server(nomad_http):
    bodies = []

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        body = json.loads(request.content) if request.content else None
        bodies.append((path, body))
        if path.endswith("/archive/query") and path.startswith("/entries/E1"):
            return httpx.Response(200, json={"entry_id": "E1", "data": {
                "entry_id": "E1", "upload_id": "UP1", "archive": select(ARCHIVE, body["required"])}})
        if path == "/entries/archive/query":
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [
                {"entry_id": "E1", "upload_id": "UP1", "archive": select(ARCHIVE, body["required"])}]})
        if path == "/entries/query":
            return httpx.Response(200, json={"pagination": {"total": 0}, "data": []})
        if path == "/entries/E1":
            return httpx.Response(200, json={"entry_id": "E1", "data": {
                "entry_id": "E1", "upload_id": "UP1", "upload_create_time": "2026-11-18T09:00:00+00:00",
                "results": ARCHIVE["results"]}})
        if path == "/datasets":
            return httpx.Response(200, json={"dataset_id": "DS1", "data": {"dataset_id": "DS1"}})
        return httpx.Response(404)

    nomad_http.respond = respond
    return bodies


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_archive_paths():
    assert A.run.calculation.energy.required == {"run": {"calculation": {"energy": "*"}}}
    assert A.run[0].calculation[-1].energy.required == {"run[0]": {"calculation[-1]": {"energy": "*"}}}
    combined = A.results.material | A.run.program | A.results.method
    assert isinstance(combined, Selection)
    assert combined.required == {"results": {"material": "*", "method": "*"}, "run": {"program": "*"}}
    assert (A.run | A.run.program).required == {"run": "*"}
    assert A.workflow2.results.is_converged_geometry.path == "workflow2.results.is_converged_geometry"
    assert A.data.anything_custom.required == {"data": {"anything_custom": "*"}}
    assert A.required == "*" and "calculation" in dir(A.run)
    with pytest.raises(AttributeError, match="Did you mean calculation"):
        A.run.calculaton
    with pytest.raises(TypeError, match="not a repeating section"):
        A.run.program[0]
    with pytest.raises(TypeError, match="with a number"):
        A.run["x"]
    with pytest.raises(AttributeError, match="is a quantity"):
        A.run.calculation.n_scf_iterations.more
    with pytest.raises(AttributeError, match="fixed"):
        A.run.x = 1


def test_typed_helpers():
    condition = F.entry_type == "SinglePoint"
    assert query_value(condition) == {"entry_type": "SinglePoint"} and query_value({"a": 1}) == {"a": 1}
    assert query_value(None) is None
    with pytest.raises(TypeError):
        query_value(3)
    assert metadata_required([F.entry_id, F.results.material]) == {"include": ["entry_id", "results.material"]}
    assert metadata_required(F.entry_id) == {"include": ["entry_id"]} and metadata_required({"x": 1}) == {"x": 1}
    with pytest.raises(TypeError):
        metadata_required(3)
    assert archive_required(A.results) == {"results": "*"} and archive_required("*") == "*"
    assert archive_required([A.results.material, A.run.program]) == {"results": {"material": "*"},
                                                                     "run": {"program": "*"}}
    with pytest.raises(ValueError):
        archive_required("results")
    assert order_value(F.entry_create_time) == "entry_create_time" and order_value(None) is None


def test_operations_take_typed_inputs(client, server):
    list(client.entries.iter_query(owner="visible", query=F.results.material.elements.contains("Si"),
                                   required=[F.entry_id, F.mainfile], order_by=F.entry_create_time))
    path, body = server[-1]
    assert body["query"] == {"results.material.elements": {"all": ["Si"]}}
    assert body["required"] == {"include": ["entry_id", "mainfile"]}
    assert body["pagination"]["order_by"] == "entry_create_time"
    client.entries.query(query=Entries(client=client).of_type(results.Material))
    assert server[-1][1]["query"] == {"section_defs.definition_qualified_name": "nomad.datamodel.results.Material"}
    archive = client.entries.get_archive("E1", required=A.results.material | A.run.program)
    assert server[-1][1]["required"] == {"results": {"material": "*"}, "run": {"program": "*"}}
    assert sorted(archive.archive) == ["results", "run"]
    client.datasets.create(dataset_name="x", query=F.upload_id == "UP1")
    assert server[-1][1]["query"] == {"upload_id": "UP1"}


def test_narrow_projection_is_detached_from_connected_archive(client, server):
    entry = Entry("E1", client=client)
    with pytest.raises(ValueError, match="detached narrow projection"):
        entry.prefetch(A.run.calculation.energy)

    projected = entry.archive.project(A.run.calculation.energy)
    assert server[-1][1]["required"] == {"run": {"calculation": {"energy": "*"}}}
    assert projected.run[0].calculation[-1].energy.total.value.units == units.unit("joule")

    assert entry.run[0].program.name == "VASP"
    assert server[-1][1]["required"] == {"run": "*"}


def test_projection_with_indices_loads_whole_lists(client, server):
    projected = Entry("E1", client=client).archive.project(A.run[0].calculation[-1].energy)
    assert server[-1][1]["required"] == {"run": {"calculation": {"energy": "*"}}}   # indices dropped
    assert projected.run[0].calculation[-1].energy.total.value.magnitude == -1.7e-19


def test_query_prefetch_takes_paths(client, server):
    with pytest.raises(ValueError, match="complete top-level branches"):
        next(Entries(client=client).prefetch(A.results.material))

    for entry in Entries(client=client).prefetch(A.results):
        assert entry.results.material.chemical_formula_hill == "Si2"
    assert server[-1][1]["required"] == {"results": "*"}


def test_typed_metadata(client, server):
    metadata = Entry("E1", client=client).metadata
    assert isinstance(metadata.results.material, results.Material)
    assert metadata.results.material.chemical_formula_hill == "Si2"
    assert isinstance(metadata.upload_create_time, datetime)
    assert metadata["results"] == ARCHIVE["results"]                                # raw access stays


def test_units_as_objects():
    assert F.results.properties.electronic.band_gap.value.to(units.eV)._display == units.eV
    assert round(units.Quantity(1.602176634e-19, "J").to(units.eV).magnitude, 6) == 1.0


def test_schema_package_definitions():
    package = PackageDefinitionResponse(data={"name": "Lab", "section_definitions": [{"name": "S", "quantities": [
        {"name": "mass", "type": {"type_kind": "numpy", "type_data": "float64"}, "unit": "milligram"}]}]})
    (section,) = package.section_definitions
    assert package.name == "Lab" and section.name == "S"
    mass = section.all_quantities["mass"]
    assert str(mass.unit) == "milligram"
    assert "float64" in str(mass.type)
