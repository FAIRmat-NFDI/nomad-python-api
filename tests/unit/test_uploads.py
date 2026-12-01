import json
from email.parser import BytesParser
from email.policy import default
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, Scope
from nomad_python_api.exceptions import (
    AuthorizationError, DataWriteOutcomeUnknownError, InvalidResponseError, ProcessingTimeoutError,
    ScopeNotAllowedError, UploadNotFoundError, UploadRequestError,
)
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.uploads import Upload
from nomad_python_api.uploads import _operations as upload_ops

API = "https://nomad-lab.eu/prod/v1/api/v1"


def upload_data(status="SUCCESS", running=False, **fields):
    return {"upload_id": "UP1", "upload_name": "Si study", "main_author": "alice-id",
            "coauthors": ["bob-id"], "writers": ["alice-id", "bob-id"], "viewers": ["alice-id", "bob-id"],
            "published": False, "with_embargo": False, "embargo_length": 0, "license": "CC BY 4.0",
            "entries": 2, "process_running": running, "process_status": status,
            "current_process": "process_upload", "errors": [], "warnings": [],
            "upload_files_server_path": "/nomad/fs/staging/U/UP1", **fields}


def snapshot(**fields):
    return httpx.Response(200, json={"upload_id": "UP1", "data": upload_data(**fields)})


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as c:
        yield c


def route(nomad_http, table):
    def respond(request):
        key = (request.method, request.url.path.split("/api/v1", 1)[1])
        handler = table[key]
        return handler(request) if callable(handler) else handler
    nomad_http.respond = respond


def test_get_parses_upload_and_ignores_server_paths(client, nomad_http):
    route(nomad_http, {("GET", "/uploads/UP1"): snapshot()})
    up = client.uploads.get("UP1")
    assert isinstance(up, Upload) and up.upload_name == "Si study" and up.coauthors == ("bob-id",)
    assert up.succeeded and not up.is_processing and not up.failed
    assert "upload_files_server_path" not in up.model_dump()


def test_get_maps_404_and_invalid_payloads(client, nomad_http):
    route(nomad_http, {("GET", "/uploads/UP1"): httpx.Response(404, json={"detail": "x"})})
    with pytest.raises(UploadNotFoundError):
        client.uploads.get("UP1")
    route(nomad_http, {("GET", "/uploads/UP1"): httpx.Response(200, json={"data": {"oops": 1}})})
    with pytest.raises(InvalidResponseError):
        client.uploads.get("UP1")
    with pytest.raises(ValueError):
        client.uploads.get("../etc")


def test_list_pages_with_rest_filters(client, nomad_http):
    pages = {None: (["UP1", "UP2"], "UP2"), "UP2": (["UP3"], None)}

    def respond(request):
        cursor = request.url.params.get("page_after_value")
        ids, nxt = pages[cursor]
        return httpx.Response(200, json={
            "query": {}, "pagination": {"total": 3, "page_size": 2, "next_page_after_value": nxt},
            "data": [upload_data(upload_id=i) for i in ids]})

    route(nomad_http, {("GET", "/uploads"): respond})
    listing = client.uploads.list(is_published=False, roles=["main_author", "coauthor"], page_size=2)
    assert not nomad_http.requests                                     # lazy
    assert [u.upload_id for u in listing] == ["UP1", "UP2", "UP3"]
    params = parse_qs(urlsplit(str(nomad_http.requests[0].url)).query)
    assert params["is_published"] == ["false"] and params["roles"] == ["main_author", "coauthor"]
    assert [u.upload_id for u in client.uploads.list(limit=1)] == ["UP1"]
    with pytest.raises(ValueError, match="Unknown upload listing options: local_path"):
        client.uploads.list(local_path="/srv")


def _parts(request):
    request.read()
    message = BytesParser(policy=default).parsebytes(
        b"Content-Type: " + request.headers["Content-Type"].encode() + b"\r\n\r\n" + request.content)
    return [part.get_filename() for part in message.iter_parts()]


def test_create_streams_files_with_rest_query(client, nomad_http, tmp_path):
    (tmp_path / "INCAR").write_text("ENCUT = 520\n")
    (tmp_path / "vasprun.xml").write_text("<modeling/>")
    seen = {}

    def respond(request):
        seen["files"] = _parts(request)
        seen["query"] = dict(request.url.params)
        return snapshot(status="PENDING", running=True)

    route(nomad_http, {("POST", "/uploads"): respond})
    up = client.uploads.create(files=[tmp_path / "INCAR", tmp_path / "vasprun.xml"],
                               upload_name="Si study", embargo_length=6)
    assert up.is_processing
    assert seen == {"files": ["INCAR", "vasprun.xml"],
                    "query": {"upload_name": "Si study", "embargo_length": "6"}}


def test_create_requests_the_documented_json_write_response(client, nomad_http):
    def respond(request):
        if request.headers.get("Accept") != "application/json":
            return httpx.Response(200, text="UP1")
        return snapshot(status="PENDING", running=True)

    route(nomad_http, {("POST", "/uploads"): respond})
    assert client.uploads.create(upload_name="contract").upload_id == "UP1"


def test_create_validates_inputs(client, tmp_path):
    with pytest.raises(ValueError, match="0 to 36"):
        client.uploads.create(embargo_length=40)
    with pytest.raises(ValueError, match="not a regular file"):
        client.uploads.create(files=[tmp_path])
    with pytest.raises(ValueError, match="custom fields"):
        client.uploads.create(extra_query={"local_path": "/srv/data"})


def test_publish_directly_requires_publish_scope_locally(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t"), enforced_scopes={Scope.UPLOADS_WRITE}) as c:
        with pytest.raises(ScopeNotAllowedError, match="uploads:publish"):
            c.uploads.create(publish_directly=True)
        assert not nomad_http.requests


def test_edit_sends_metadata_edit_request(client, nomad_http):
    bodies = []
    route(nomad_http, {("POST", "/uploads/UP1/edit"):
                       lambda r: (bodies.append(json.loads(r.read())), snapshot())[1]})
    client.uploads.edit("UP1", metadata={"upload_name": "Si", "coauthors": {"add": ["bob-id"]}},
                        verify_only=True)
    assert bodies == [{"metadata": {"upload_name": "Si", "coauthors": {"add": ["bob-id"]}},
                       "verify_only": True}]
    with pytest.raises(ValueError):
        client.uploads.edit("UP1", extra_json={"metadata": {}})


def test_process_poller_waits_until_done(client, nomad_http, monkeypatch):
    states = iter([("RUNNING", True), ("SUCCESS", False)])
    route(nomad_http, {
        ("POST", "/uploads/UP1/action/process"): snapshot(status="PENDING", running=True),
        ("GET", "/uploads/UP1"): lambda r: snapshot(**dict(zip(("status", "running"), next(states)))),
    })
    sleeps = []
    monkeypatch.setattr(upload_ops.time, "sleep", sleeps.append)
    poller = client.uploads.begin_process("UP1")
    assert not poller.done()
    final = poller.result(timeout=60, interval=1)
    assert final.succeeded and sleeps == [1, 1.5]


def test_poller_timeout_keeps_last_snapshot(client, nomad_http, monkeypatch):
    route(nomad_http, {("POST", "/uploads/UP1/action/process"): snapshot(status="RUNNING", running=True),
                       ("GET", "/uploads/UP1"): snapshot(status="RUNNING", running=True)})
    clock = iter([0.0, 0.0, 5.0, 11.0])
    monkeypatch.setattr(upload_ops.time, "monotonic", lambda: next(clock))
    monkeypatch.setattr(upload_ops.time, "sleep", lambda s: None)
    with pytest.raises(ProcessingTimeoutError) as caught:
        client.uploads.begin_process("UP1").result(timeout=10, interval=1)
    assert caught.value.upload_id == "UP1" and caught.value.last.is_processing
    assert isinstance(caught.value, TimeoutError)


def test_publish_sends_embargo_and_needs_publish_scope(client, nomad_http, monkeypatch):
    route(nomad_http, {("POST", "/uploads/UP1/action/publish"): snapshot(published=True, with_embargo=True,
                                                                         embargo_length=6)})
    result = client.uploads.begin_publish("UP1", embargo_length=6).result(timeout=5)
    assert result.published and nomad_http.requests[0].url.params["embargo_length"] == "6"
    assert client.uploads.get_operation_info("publish").required_scopes == {Scope.UPLOADS_PUBLISH}


@pytest.mark.parametrize("response, error", [
    (httpx.Response(400, json={"detail": "published"}), UploadRequestError),
    (httpx.Response(404), UploadNotFoundError),
    (httpx.Response(503), DataWriteOutcomeUnknownError),
    (httpx.Response(403), AuthorizationError),
    (httpx.Response(200, json={"data": {"nope": True}}), DataWriteOutcomeUnknownError),
])
def test_delete_maps_write_outcomes(client, nomad_http, response, error):
    route(nomad_http, {("DELETE", "/uploads/UP1"): response})
    with pytest.raises(error):
        client.uploads.delete("UP1")
    assert len(nomad_http.requests) == 1


def test_transport_failure_on_write_is_outcome_unknown(client, nomad_http):
    def fail(request):
        raise httpx.ReadTimeout("slow")

    route(nomad_http, {("DELETE", "/uploads/UP1"): fail})
    with pytest.raises(DataWriteOutcomeUnknownError) as caught:
        client.uploads.delete("UP1")
    assert caught.value.__context__ is None
    assert len(nomad_http.requests) == 1


def test_upload_entries_listing_and_lookup(client, nomad_http):
    entry = {"entry_id": "E1", "upload_id": "UP1", "mainfile": "relax/vasprun.xml",
             "parser_name": "parsers/vasp", "entry_create_time": "2026-11-27T09:00:00Z",
             "process_running": False, "process_status": "SUCCESS", "errors": [], "warnings": []}
    route(nomad_http, {
        ("GET", "/uploads/UP1/entries"): httpx.Response(200, json={
            "pagination": {"total": 1}, "processing_successful": 1, "processing_failed": 0,
            "upload": upload_data(), "data": [entry]}),
        ("GET", "/uploads/UP1/entries/E1"): httpx.Response(200, json={"entry_id": "E1", "data": entry}),
    })
    page = next(client.uploads.list_entries("UP1").pages())
    assert page.processing_successful == 1 and page.data[0].mainfile == "relax/vasprun.xml"
    assert client.uploads.get_entry("UP1", "E1").parser_name == "parsers/vasp"
    with pytest.raises(ValueError):
        client.uploads.list_entries("UP1", roles=["x"])
