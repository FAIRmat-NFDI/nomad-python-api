"""How many requests common patterns send: these guard against N+1 regressions."""

import json

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import Deployment, Entry, Project, Schema
from nomad_python_api.identity import BearerTokenCredential
from fake_nomad import nomad_info

N_ENTRIES = 45
ARCHIVE = {"run": [{"program": {"name": "VASP"}, "calculation": [{"n_scf_iterations": 7}]}]}
CALC = "runschema.calculation.Calculation"


@pytest.fixture
def server(nomad_http):
    calls = []

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        body = json.loads(request.content) if request.content else {}
        calls.append(path)
        if path == "/entries/archive/query":
            pagination = body.get("pagination") or {}
            size, start = pagination.get("page_size", 10), int(pagination.get("page_after_value") or 0)
            ids = [f"E{i:02d}" for i in range(start, min(start + size, N_ENTRIES))]
            more = start + size < N_ENTRIES
            return httpx.Response(200, json={
                "pagination": {"page_size": size, "total": N_ENTRIES,
                               "next_page_after_value": str(start + size) if more else None},
                "data": [{"entry_id": i, "upload_id": "UP1", "archive": ARCHIVE} for i in ids]})
        if path.endswith("/archive/query"):
            entry_id = path.split("/")[2]
            return httpx.Response(200, json={"entry_id": entry_id, "data": {
                "entry_id": entry_id, "upload_id": "UP1", "archive": ARCHIVE}})
        if path == "/info":
            return httpx.Response(200, json=nomad_info(deployment="lab"))
        if path == f"/schemas/{CALC}":
            return httpx.Response(200, json={"$id": f"https://x/schemas/{CALC}@{'a' * 40}"})
        return httpx.Response(404, json={"detail": "not found"})

    nomad_http.respond = respond
    return calls


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_prefetch_sends_one_request_per_page(client, server):
    entries = list(Project("UP1", client=client).entries.prefetch("run", page_size=20))
    assert len(entries) == N_ENTRIES
    assert server.count("/entries/archive/query") == 3                  # ceil(45 / 20)
    assert sum(entry.run[0].calculation[0].n_scf_iterations for entry in entries) == 7 * N_ENTRIES
    assert len(server) == 3                                             # reading them sent nothing more


def test_one_entry_branch_is_read_once(client, server):
    entry = Entry("E01", client=client)
    entry.run[0]
    entry.run[0].calculation[0].n_scf_iterations
    entry.run[0].program.name
    assert server == ["/entries/E01/archive/query"]


def test_deployment_and_schema_are_read_once(client, server):
    deployment = Deployment(client=client)
    deployment.version, deployment.parsers, deployment.plugins, deployment.describe()
    schema = Schema(CALC, client=client)
    schema.json_schema(), schema.json_schema(), schema.definition_id
    assert server.count("/info") == 1 and server.count(f"/schemas/{CALC}") == 1
