import json

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, Scope
from nomad_python_api.data import A, Entry, F, StructureFormat, WrapMode
from nomad_python_api.entries._operations import system_path
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.models import eln

ATOMS = {"labels": ["Si"], "positions": [[0, 0, 0]], "lattice_vectors": [[1e-10, 0, 0], [0, 1e-10, 0], [0, 0, 1e-10]]}


@pytest.fixture
def server(nomad_http):
    calls = []

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        body = json.loads(request.content) if request.content else None
        calls.append((path, dict(request.url.params), body))
        if path.startswith("/systems/"):
            return httpx.Response(200, content=b"1\nSi\n")
        if path == "/suggestions":
            return httpx.Response(200, json={q["name"]: [{"value": "Si", "weight": 1}] for q in body["quantities"]})
        if path == "/apps/search-quantities":
            return httpx.Response(200, json=[{"quantity": "entry_type"},
                                             {"quantity": "data.x#a.B", "dynamic": True, "unit": "eV"}])
        if path.endswith("/archive/query"):
            return httpx.Response(200, json={"entry_id": "E1", "data": {"entry_id": "E1", "upload_id": "UP1",
                                                                        "archive": {"run": [{"system": [{"atoms": ATOMS}],
                                                                                             "calculation": [{}]}]}}})
        return httpx.Response(404)

    nomad_http.respond = respond
    return calls


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_system_paths():
    assert system_path("/run/0/system/-1") == "run/0/system/-1"
    assert system_path(A.run[0].system[-1]) == "run/0/system/-1"
    assert system_path("results.material.topology[2]") == "results/material/topology/2"
    with pytest.raises(ValueError, match="not a system"):
        system_path("run/0/calculation/1")


def test_get_and_download_system(client, server, tmp_path):
    assert client.entries.get_system("E1", path="run/0/system/0", format=StructureFormat.XYZ,
                                     wrap_mode=WrapMode.UNWRAP) == b"1\nSi\n"
    assert server[-1][1] == {"path": "run/0/system/0", "format": "xyz", "wrap_mode": "unwrap"}
    saved = client.entries.download_system("E1", path="run/0/system/0", destination=tmp_path / "si.cif")
    assert saved.read_bytes() == b"1\nSi\n" and server[-1][1]["format"] == "cif"
    with pytest.raises(ValueError):
        client.entries.get_system("E1", path="run/0/system/0", format="poscar")
    assert client.entries.get_operation_info("get_system").required_scopes == {Scope.SYSTEMS_READ}


def test_download_exists_only_on_systems(client, server, tmp_path):
    run = Entry("E1", client=client).run[0]
    assert run.system[0].download(format="xyz") == b"1\nSi\n"
    assert run.system[0].download(destination=tmp_path / "s.cif") == tmp_path / "s.cif"
    with pytest.raises(AttributeError, match="has no 'download'"):
        run.calculation[0].download
    with pytest.raises(AttributeError):
        eln.ELNSample(name="x").download


def test_suggestions(client, server):
    assert F.results.material.elements.suggest("S", client=client, size=3) == ["Si"]
    assert server[-1][2] == {"quantities": [{"name": "results.material.elements", "size": 3}], "input": "S"}
    with pytest.raises(TypeError, match="no suggestions"):
        F.results.material.suggest("S", client=client)
    assert client.entries.get_operation_info("get_suggestions").required_scopes == {Scope.SUGGESTIONS_READ}


def test_plugin_fields_and_search_quantities(client, server):
    with pytest.raises(TypeError, match="full class name"):
        F.of(str)
    with pytest.raises(TypeError, match="Start plugin fields from F"):
        F.results.of(eln.ELNSample)
    field = F.of(eln.ELNSample).lab_id
    assert field.path == "data.lab_id#nomad.datamodel.metainfo.eln.ELNSample"
    assert (field == "W-03").query == {"data.lab_id#nomad.datamodel.metainfo.eln.ELNSample": "W-03"}
    quantities = client.data.deployment.search_quantities(dynamic=True)
    assert quantities.names == ["data.x#a.B"] and quantities["data.x#a.B"].schema == "a.B"
    assert server[-1][2] == {"app_path": "entries", "query": {}, "pagination": {"page_size": 100}}
