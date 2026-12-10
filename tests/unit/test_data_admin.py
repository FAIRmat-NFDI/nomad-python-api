import json

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data._admin import member_ref
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.identity.directory import User

WORKFLOWS = {
    "W0": {"workflow2": {"m_def": "nomad.datamodel.metainfo.workflow.Workflow", "name": "root", "tasks": [
        {"name": "first", "section": "../upload/archive/W1#/workflow2"},
        {"name": "shared", "section": "../upload/archive/W2#/workflow2"},
        {"name": "lost", "section": "../upload/archive/MISSING#/workflow2"},
        {"name": "manual step"}]}},
    "W1": {"workflow2": {"m_def": "nomad.datamodel.metainfo.workflow.Workflow", "name": "middle", "tasks": [
        {"name": "back", "section": "../upload/archive/W0#/workflow2"},
        {"name": "again", "section": "../upload/archive/W2#/workflow2"}]}},
    "W2": {"workflow2": {"m_def": "simulationworkflowschema.SinglePoint", "name": "leaf"}},
}


def upload(**fields):
    return {"upload_id": "UP1", "upload_name": "Si", "main_author": "alice-id", "coauthors": [], "reviewers": [],
            "coauthor_groups": [], "reviewer_groups": [], "writers": ["alice-id"], "viewers": ["alice-id"],
            "published": False, "process_running": False, "process_status": "SUCCESS", "errors": [],
            "warnings": [], **fields}


@pytest.fixture
def server(nomad_http):
    state = {"upload": upload(), "edits": [], "archive_queries": [], "single": []}

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        body = json.loads(request.content) if request.content else None
        if path == "/uploads/UP1" and request.method == "GET":
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path == "/uploads/UP1/edit":
            state["edits"].append(body["metadata"])
            fields = dict(state["upload"])
            for key, change in body["metadata"].items():
                if isinstance(change, dict):
                    current = list(fields.get(key, []))
                    current += change.get("add", [])
                    fields[key] = [v for v in current if v not in change.get("remove", [])]
                else:
                    fields[key] = change
            state["upload"] = upload(**{k: v for k, v in fields.items() if k != "upload_id"})
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path == "/entries/archive/query":
            wanted = body["query"]["entry_id"]["any"]
            state["archive_queries"].append(wanted)
            return httpx.Response(200, json={"pagination": {"total": 0}, "data": [
                {"entry_id": e, "upload_id": "UP1", "archive": WORKFLOWS[e]} for e in wanted if e in WORKFLOWS]})
        if path.endswith("/archive/query"):
            entry_id = path.split("/")[2]
            state["single"].append(entry_id)
            if entry_id not in WORKFLOWS:
                return httpx.Response(404, json={"detail": "not found"})
            return httpx.Response(200, json={"entry_id": entry_id, "data": {
                "entry_id": entry_id, "upload_id": "UP1", "archive": WORKFLOWS[entry_id]}})
        return httpx.Response(404, json={"detail": "not found"})

    nomad_http.respond = respond
    return state


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as c:
        yield c


def test_member_references():
    assert member_ref("bob-id") == ("user", "bob-id")
    assert member_ref(User(user_id="bob-id")) == ("user", "bob-id")
    assert member_ref({"group_id": "lab"}) == ("group", "lab") and member_ref({"user_id": "x"}) == ("user", "x")
    for bad in ("", 3, {"name": "x"}):
        with pytest.raises(TypeError, match="get_by_username"):
            member_ref(bad)


def test_member_changes_send_one_edit(client, server):
    project = client.data.project("UP1")
    project.add_member("bob-id", {"group_id": "lab"}, role="reviewer")
    assert server["edits"][-1] == {"reviewers": {"add": ["bob-id"]}, "reviewer_groups": {"add": ["lab"]}}
    project.remove_member("bob-id")
    assert server["edits"][-1] == {"coauthors": {"remove": ["bob-id"]}, "reviewers": {"remove": ["bob-id"]}}
    assert project.members.role_of({"group_id": "lab"}) == "reviewer" and project.members.role_of("bob-id") is None
    with pytest.raises(ValueError, match="at least one"):
        project.add_member()
    with pytest.raises(ValueError, match="0 to 36"):
        project.set_embargo(40)
    assert project.set_embargo(6).metadata.embargo_length == 6
    assert project.ownership_resource_type == "upload" and project.ownership_resource_id == "UP1"


def test_dataset_inputs(client):
    datasets = client.data.datasets
    assert datasets["DS1"] is datasets[datasets["DS1"]] and repr(datasets["DS1"]) == "<Dataset DS1>"
    with pytest.raises(ValueError):
        datasets["../x"]
    with pytest.raises(ValueError, match="but not both"):
        datasets["DS1"].add_entries()
    with pytest.raises(ValueError, match="but not both"):
        datasets["DS1"].add_entries("E1", query={"upload_id": "UP1"})
    with pytest.raises(ValueError, match="Pass confirm=True"):
        datasets["DS1"].delete(confirm="yes")


def test_graph_states_and_batching(client, server):
    graph = client.data.entry("W0").workflow_graph()
    assert str(graph) == "\n".join([
        "root (Workflow, W0)",
        "  middle (Workflow, W1)",
        "    root (Workflow, W0)  [cycle]",
        "    leaf (SinglePoint, W2)  [repeated]",
        "  leaf (SinglePoint, W2)",
        "  lost (?, MISSING)  [inaccessible]",
        "  manual step (Task)",                     # no reference: shown as the task itself
    ])
    states = {(node.name, node.state) for node in graph.walk()}
    assert {("root", "cycle"), ("leaf", "repeated"), ("leaf", "ok"), ("lost", "inaccessible"),
            ("manual step", "ok")} <= states
    assert server["archive_queries"] == [["MISSING", "W1", "W2"]]   # one batch for the first level
    assert server["single"] == ["W0", "MISSING"]                     # the root, and the failed lookup
    assert graph.requests == 1 and len(graph.problems) == 3


def test_graph_depth_and_validation(client, server):
    graph = client.data.entry("W0").workflow_graph(max_depth=1)
    assert [n.state for n in graph.walk() if n.depth == 1] == ["ok", "ok", "inaccessible", "ok"]
    assert {n.state for n in graph.walk() if n.depth > 1} == {"truncated"}    # shown, not followed
    assert not [n for n in graph.walk() if n.state == "cycle"]
    shallow = client.data.entry("W0").workflow_graph(max_depth=0)
    assert [n.state for n in shallow.walk()[1:]] == ["truncated", "truncated", "truncated", "ok"]
    with pytest.raises(ValueError):
        client.data.entry("W0").workflow_graph(max_depth=-1)
    bounded = client.data.entry("W0").workflow_graph(max_nodes=2)
    assert len(bounded.walk()) == 2 and bounded.truncated
    with pytest.raises(ValueError, match="max_nodes"):
        client.data.entry("W0").workflow_graph(max_nodes=0)
    assert "flowchart LR" in graph.to_mermaid()
