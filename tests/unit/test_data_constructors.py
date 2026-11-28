import copy
import pickle

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import Data, Dataset, Datasets, Entries, Entry, EntryQuery, NomadData, Project
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.uploads import Upload
from nomad_python_api.uploads import _operations as upload_ops

OASIS = "https://oasis.example.org/nomad-oasis/api/v1"


@pytest.fixture
def clients(nomad_http):
    with NomadClient(credential=BearerTokenCredential("a")) as first, \
            NomadClient(credential=BearerTokenCredential("b")) as second, \
            NomadClient(credential=BearerTokenCredential("c", endpoint=OASIS)) as oasis:
        yield first, second, oasis


def test_both_directions_give_the_same_object(clients):
    c, _, _ = clients
    assert Data(client=c) is c.data and NomadData is Data
    assert Project("UP1", client=c) is c.data.project("UP1")
    assert Project("nomad:/uploads/UP1", client=c) is c.data.project("UP1")
    assert Project(Upload(upload_id="UP1"), client=c) is c.data.project("UP1")
    assert Project({"upload_id": "UP1"}, client=c) is c.data.project("UP1")
    assert Entry("E1", client=c) is c.data.entry("E1")
    assert Entry("nomad:/uploads/UP1/archive/E1", client=c) is c.data.entry("E1")
    assert Dataset("DS1", client=c) is c.data.datasets["DS1"]
    assert isinstance(Entries(client=c), EntryQuery) and Entries(client=c, owner="public")._owner == "public"
    assert Datasets(client=c)._data is c.data


def test_objects_rebind_and_check_the_deployment(clients):
    first, second, oasis = clients
    project = Project("UP1", client=first)
    assert Project(project) is project                         # no client: the object's own
    moved = Project(project, client=second)
    assert moved is second.data.project("UP1") and moved is not project
    assert Entry(Entry("E1", client=first), client=second) is second.data.entry("E1")
    with pytest.raises(ValueError, match="only valid on the deployment"):
        Project(project, client=oasis)


def test_constructor_errors(clients):
    c, _, _ = clients
    with pytest.raises(TypeError, match=r"Project\('UP1', client=client\)"):
        Project("UP1")
    with pytest.raises(TypeError, match="must be a NomadClient"):
        Entry("E1", client="not a client")
    with pytest.raises(ValueError, match="does not name an entry"):
        Entry("nomad:/uploads/UP1", client=c)
    with pytest.raises(ValueError):
        Project("../UP1", client=c)
    with pytest.raises(TypeError):
        Data()


def test_constructed_objects_stay_unpicklable(clients):
    c, _, _ = clients
    for obj in (Project("UP1", client=c), Entry("E1", client=c), Dataset("DS1", client=c)):
        with pytest.raises(TypeError, match="cannot be pickled"):
            pickle.dumps(obj)
        with pytest.raises(TypeError, match="cannot be pickled"):
            copy.copy(obj)


def test_class_methods_mirror_the_chained_calls(nomad_http, monkeypatch):
    monkeypatch.setattr(upload_ops.time, "sleep", lambda seconds: None)
    sent = []

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        sent.append((request.method, path))
        upload = {"upload_id": "UP9", "upload_name": "Si", "process_running": False, "process_status": "SUCCESS",
                  "errors": [], "warnings": []}
        if path in ("/uploads", "/uploads/UP9") and request.method != "GET" or path == "/uploads/UP9":
            return httpx.Response(200, json={"upload_id": "UP9", "data": upload})
        if path == "/uploads":
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [upload]})
        if path == "/datasets":
            return httpx.Response(200, json={"dataset_id": "DS9", "data": {"dataset_id": "DS9", "dataset_name": "x"}})
        return httpx.Response(404)

    nomad_http.respond = respond
    with NomadClient(credential=BearerTokenCredential("a")) as c:
        created = Project.create(client=c, name="Si")
        assert created is Project("UP9", client=c) and created.name == "Si"
        assert list(Project.list(client=c, published=False)) == [created]
        dataset = Dataset.create(client=c, name="x")
        assert dataset is Dataset("DS9", client=c) and dataset.name == "x"
    assert ("POST", "/uploads") in sent and ("POST", "/datasets") in sent
