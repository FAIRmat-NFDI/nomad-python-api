import copy
import gc
import json
import pickle

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import Entry, Project, Reference
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.uploads import _operations as upload_ops


def upload(**fields):
    return {"upload_id": "UP1", "upload_name": "Si study", "published": False, "entries": 1,
            "process_running": False, "process_status": "SUCCESS", "errors": [], "warnings": [], **fields}


ENTRY = {"entry_id": "E1", "upload_id": "UP1", "mainfile": "relax/vasprun.xml", "comment": None,
         "references": [], "parser_name": "parsers/vasp"}


@pytest.fixture
def server(nomad_http, monkeypatch):
    monkeypatch.setattr(upload_ops.time, "sleep", lambda seconds: None)
    state = {"upload": upload(), "entry": dict(ENTRY), "edits": [], "polls": 0}

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        if (request.method, path) == ("GET", "/uploads"):
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [state["upload"]]})
        if (request.method, path) == ("POST", "/uploads"):
            state["upload"] = upload(upload_name=request.url.params["upload_name"], process_running=True,
                                     process_status="PENDING")
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path == "/uploads/UP1":
            state["polls"] += 1
            if state["polls"] >= 2:
                state["upload"] = upload(upload_name=state["upload"]["upload_name"])
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path == "/uploads/UP1/action/process":
            state["upload"], state["polls"] = upload(process_running=True, process_status="PENDING"), 0
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path == "/uploads/UP1/entries":
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [
                {"entry_id": "E1", "upload_id": "UP1", "mainfile": "relax/vasprun.xml",
                 "process_status": "SUCCESS", "process_running": False}]})
        if path == "/entries/E1":
            return httpx.Response(200, json={"entry_id": "E1", "data": state["entry"]})
        if path == "/entries/edit":
            body = json.loads(request.content)
            state["edits"].append(body)
            if not body["verify_only"]:
                state["entry"].update(body["metadata"])
            return httpx.Response(200, json=body)
        return httpx.Response(404)

    nomad_http.respond = respond
    return state


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as c:
        yield c


def test_project_is_lazy_and_identity_mapped(client, nomad_http, server):
    project = client.data.project("UP1")
    assert repr(project) == "<Project UP1>" and not nomad_http.requests
    assert client.data.project("UP1") is project
    assert project.name == "Si study"
    assert len(nomad_http.requests) == 1
    assert repr(project) == "<Project 'Si study' UP1 · 1 entries · SUCCESS · unpublished>"
    assert project.reference == "nomad:/uploads/UP1"


def test_identity_map_releases_unused_objects(client, server):
    client.data.project("UP1")
    gc.collect()
    assert not client.data._objects


def test_create_project_waits_until_processed(client, server, tmp_path):
    (tmp_path / "INCAR").write_text("ENCUT = 520\n")
    project = client.data.create_project("Si PBE", files=[tmp_path / "INCAR"])
    assert not project.metadata.process_running and project.name == "Si PBE"
    pending = client.data.create_project("Si PBE", wait=False)
    assert pending is project and project.metadata.process_running


def test_projects_iterates_with_snapshots(client, nomad_http, server):
    projects = list(client.data.projects(published=False))
    assert projects == [client.data.project("UP1")]
    assert "is_published=false" in str(nomad_http.requests[0].url)
    assert len(nomad_http.requests) == 1


def test_project_entries_chain_back_to_project(client, nomad_http, server):
    project = client.data.project("UP1")
    entries = list(project)
    assert entries == [client.data.entry("E1")]
    entry = entries[0]
    assert entry.mainfile == "relax/vasprun.xml" and entry.project is project
    assert repr(entry) == "<Entry E1 relax/vasprun.xml>"
    assert len(project.entries) == 1
    assert project.entries["E1"] is entry
    assert entry.reference == "nomad:/uploads/UP1/archive/E1"
    assert all("/entries/E1" not in r.url.path for r in nomad_http.requests)


def test_project_entry_lookup_does_not_fabricate_membership(client, server):
    project = client.data.project("UP1")
    foreign = client.data.entry("FOREIGN")
    foreign._upload_id = "UP2"
    with pytest.raises(KeyError, match="does not belong"):
        project.entries["FOREIGN"]


def test_reprocess_waits(client, server):
    project = client.data.project("UP1").reprocess()
    assert project.metadata.process_status == "SUCCESS"


def test_entry_metadata_reads_and_saves_changes(client, server):
    metadata = client.data.entry("E1").metadata
    assert metadata.mainfile == "relax/vasprun.xml" and metadata["parser_name"] == "parsers/vasp"
    assert "comment" in metadata and "mainfile" in dir(metadata)
    metadata.comment = "converged"
    assert metadata.comment == "converged" and metadata.unsaved_changes == {"comment": "converged"}
    assert metadata.save_changes(verify_only=True) is metadata and server["entry"]["comment"] is None
    saved = metadata.save_changes()
    assert saved.comment == "converged" and not saved.unsaved_changes
    assert server["edits"][-1] == {
        "owner": "visible",
        "query": {"entry_id": {"any": ["E1"]}},
        "metadata": {"comment": "converged"},
        "verify_only": False,
    }
    assert saved.to_rest()["comment"] == "converged"


def test_entry_metadata_guards(client, server):
    metadata = client.data.entry("E1").metadata
    with pytest.raises(AttributeError, match="cannot be edited"):
        metadata.mainfile = "x"
    with pytest.raises(AttributeError, match="no metadata field 'missing'"):
        metadata.missing
    assert metadata.save_changes() is metadata and not server["edits"]


def test_references_parse_and_resolve(client, server):
    assert str(Reference.parse("/uploads/UP1/archive/E1")) == "nomad:/uploads/UP1/archive/E1"
    assert Reference.parse("nomad:/uploads/UP1/archive/E1#/run/0").fragment == "#/run/0"
    assert client.data.resolve("nomad:/uploads/UP1") is client.data.project("UP1")
    entry = client.data("nomad:/uploads/UP1/archive/E1")
    assert isinstance(entry, Entry) and entry.reference == "nomad:/uploads/UP1/archive/E1"
    with pytest.raises(ValueError, match="not a NOMAD reference"):
        Reference.parse("https://example.org/uploads/UP1")
    with pytest.raises(ValueError, match="Only entry references"):
        client.data.resolve("nomad:/uploads/UP1#/run/0")
    with pytest.raises(ValueError, match="could be a project or an entry"):
        client.data("UP1")
    with pytest.raises(TypeError):
        client.data(42)


def test_rebinding_uses_keys_and_checks_deployment(nomad_http, server):
    with NomadClient(credential=BearerTokenCredential("a")) as first, \
            NomadClient(credential=BearerTokenCredential("b")) as second, \
            NomadClient(credential=BearerTokenCredential("c", endpoint="https://oasis.example.org/nomad-oasis/api/v1")) as other:
        project = first.data.project("UP1")
        rebound = second.data(project)
        assert isinstance(rebound, Project) and rebound is not project and rebound._data is second.data
        assert second.data.entry(first.data.entry("E1")) is second.data.entry("E1")
        with pytest.raises(ValueError, match="only valid on the deployment"):
            other.data(project)


def test_objects_are_not_picklable(client):
    for obj in (client.data.project("UP1"), client.data.entry("E1")):
        with pytest.raises(TypeError, match="cannot be pickled"):
            pickle.dumps(obj)
        with pytest.raises(TypeError, match="cannot be pickled"):
            copy.copy(obj)


def test_invalid_ids_are_rejected(client):
    with pytest.raises(ValueError):
        client.data.project("../UP1")
    with pytest.raises(ValueError):
        client.data.entry("")
