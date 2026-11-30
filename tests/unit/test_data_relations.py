import json

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import Dataset, Entry, Project
from nomad_python_api.identity import BearerTokenCredential

REFERENCES = [
    {"source_path": "/data/inputs/0/reference", "target_entry_id": "E2", "target_upload_id": "UP2",
     "target_path": "/run/0/system/1"},
    {"source_path": "/data/inputs/1/reference", "target_entry_id": "E2", "target_upload_id": "UP2",
     "target_path": "/run/0"},
    {"source_path": "/data/self", "target_entry_id": "E1", "target_upload_id": "UP1", "target_path": "/data"},
    {"source_path": "/data/other", "target_entry_id": "E3", "target_upload_id": "UP1", "target_path": "/data"},
]


@pytest.fixture
def server(nomad_http):
    bodies = []

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        body = json.loads(request.content) if request.content else None
        bodies.append((path, body))
        if path == "/entries/E1":
            return httpx.Response(200, json={"entry_id": "E1", "data": {
                "entry_id": "E1", "upload_id": "UP1", "entry_references": REFERENCES}})
        if path == "/entries/E9":
            return httpx.Response(200, json={"entry_id": "E9", "data": {"entry_id": "E9", "upload_id": "UP1"}})
        if path == "/entries/query":
            aggregation = (body.get("aggregations") or {}).get("counts")
            if aggregation:
                values = {"upload_id": ["UP1", "UP2"], "datasets.dataset_id": ["DS1"]}[aggregation["terms"]["quantity"]]
                return httpx.Response(200, json={"pagination": {"total": 2}, "data": [], "aggregations": {
                    "counts": {"terms": {"data": [{"value": v, "count": 1} for v in values]}}}})
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [
                {"entry_id": "E5", "upload_id": "UP3", "mainfile": "a.archive.json"}]})
        if path.endswith("/archive/query"):
            return httpx.Response(200, json={"entry_id": "E1", "data": {
                "entry_id": "E1", "upload_id": "UP1", "archive": {"run": [{"system": [{}, {}]}]}}})
        return httpx.Response(404)

    nomad_http.respond = respond
    return bodies


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_referenced_by_is_a_search(client, server):
    query = Entry("E1", client=client).referenced_by()
    assert query.query == {"entry_references.target_entry_id": "E1"} and query._owner == "visible"
    found = list(query)
    assert [e.id for e in found] == ["E5"] and found[0].project.id == "UP3"      # from the search hit
    assert server[-1][1]["query"] == {"entry_references.target_entry_id": "E1"}
    assert Entry("E1", client=client).referenced_by(owner="public")._owner == "public"


def test_section_referenced_by_adds_the_path(client, server):
    system = Entry("E1", client=client).run[0].system[1]
    assert Entry("E1", client=client).referenced_by(path=system.m_path()).query == {
        "and": [
            {"entry_references.target_entry_id": "E1"},
            {"entry_references.target_path": "/run/0/system/1"},
        ]
    }


def test_refers_to_deduplicates_and_skips_itself(client, server):
    targets = Entry("E1", client=client).refers_to()
    assert [t.id for t in targets] == ["E2", "E3"]
    assert targets[0]._upload_id == "UP2" and targets[0] is Entry("E2", client=client)
    assert not [p for p, _ in server if p in ("/entries/E2", "/entries/E3")]     # nothing read yet
    assert Entry("E9", client=client).refers_to() == []


def test_projects_and_datasets_of_queries(client, server):
    assert Project("UP1", client=client).datasets == [Dataset("DS1", client=client)]
    assert server[-1][1]["query"] == {"upload_id": "UP1"}
    assert server[-1][1]["aggregations"]["counts"]["terms"]["quantity"] == "datasets.dataset_id"
    assert Dataset("DS1", client=client).projects == [Project("UP1", client=client), Project("UP2", client=client)]
    assert server[-1][1]["query"] == {"datasets.dataset_id": "DS1"}
