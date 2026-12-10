"""Long sessions: ``client.data.refresh()`` and the objects' ``refresh()`` read changed server data again."""

import time

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import Schema, SchemaPackage
from nomad_python_api.identity import BearerTokenCredential
from fake_nomad import nomad_info

ID = "9f1e2d3c4b5a69788776655443322110ffeeddcc"
CALC = "runschema.calculation.Calculation"


@pytest.fixture
def server(nomad_http):
    state = {"version": "2.0.1", "package": "Lab samples", "title": "Calculation", "calls": []}

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        state["calls"].append(path)
        if path == "/info":
            return httpx.Response(200, json=nomad_info(version=state["version"], deployment="lab"))
        if path == f"/metainfo/{ID}":
            return httpx.Response(200, json={"entry_id": "E_schema", "upload_id": "UPL", "snapshot_section_ids": [ID],
                                             "data": {"name": state["package"], "section_definitions": []}})
        if path == f"/schemas/{CALC}":
            return httpx.Response(200, json={"$id": f"https://x/schemas/{CALC}@{'a' * 40}", "title": state["title"]})
        return httpx.Response(404, json={"detail": "not found"})

    nomad_http.respond = respond
    return state


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_data_refresh_forgets_deployment_and_schemas(client, server):
    deployment, package, schema = client.data.deployment, SchemaPackage(ID, client=client), Schema(CALC, client=client)
    assert (deployment.version, package.name, schema.json_schema()["title"]) == ("2.0.1", "Lab samples", "Calculation")
    server.update(version="2.1.0", package="Lab samples v2", title="Calculation v2")
    assert (deployment.version, package.name, schema.json_schema()["title"]) == ("2.0.1", "Lab samples", "Calculation")

    calls = len(server["calls"])
    assert client.data.refresh() is client.data
    assert len(server["calls"]) == calls                           # lazy: nothing read until used
    assert (deployment.version, package.name, schema.json_schema()["title"]) == ("2.1.0", "Lab samples v2",
                                                                                 "Calculation v2")


def test_object_refresh_and_read_time(client, server):
    package, schema = SchemaPackage(ID, client=client), Schema(CALC, client=client)
    from nomad_python_api._describe import read_ago

    assert read_ago(package._read_at) == "not yet"
    package.name
    assert read_ago(package._read_at) == "just now"
    assert read_ago(0).endswith("h ago") and read_ago(time.time() - 125) == "2 min ago"
    server["package"] = "Renamed"
    assert package.refresh() is package and package.name == "Renamed"

    schema.json_schema()
    server["title"] = "New"
    assert schema.refresh().json_schema()["title"] == "New"

    deployment = client.data.deployment
    assert dict(deployment.describe().facts)["read"] == "just now"
    server["version"] = "2.2.0"
    assert deployment.refresh().version == "2.2.0"
