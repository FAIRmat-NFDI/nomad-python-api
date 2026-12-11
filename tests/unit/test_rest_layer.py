"""The REST layer: the client openapi-python-client generates, the pipeline transport, and ``client.rest``."""

import importlib
import json
import pkgutil
import re
import subprocess
import sys
from pathlib import Path

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, Scope
from nomad_python_api._core.http import Operation
from nomad_python_api.exceptions import (
    DataWriteOutcomeUnknownError, InvalidResponseError, ScopeNotAllowedError, TransportError,
)
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.rest import nomad_model, record
from nomad_python_api.rest.routes import operation, routes, table
from nomad_python_api.rest.transport import match

ROOT = Path(__file__).resolve().parents[2]
DATASET = {"dataset_id": "DS1", "dataset_name": "Si", "dataset_type": "owned"}


# --- the generated files -------------------------------------------------------------------

def test_generated_client_matches_the_installed_nomad():
    pytest.importorskip("openapi_python_client", reason="needs the codegen group: uv sync --group codegen")
    result = subprocess.run([sys.executable, "-I", str(ROOT / "tools/codegen/rest_generate.py"), "--check"],
                            capture_output=True, text=True, timeout=900)
    assert result.returncode == 0, result.stdout + result.stderr


def test_one_generated_function_per_route():
    keys = list(routes())
    assert len(keys) == len(set(keys)) >= 100
    for r in table()["routes"]:
        module = importlib.import_module(f"nomad_python_api.rest.generated.api.{r['group']}.{r['operation_id']}")
        assert callable(module.sync_detailed), r["operation_id"]


def test_every_route_scope_is_an_sdk_scope():
    declared = {s for r in routes().values() for s in r["scopes"] or ()}
    assert declared <= {s.value for s in Scope}
    assert [k for k, r in routes().items() if r["scopes"] is None] == ["auth.get_token"]


def _sdk_operations():
    package = importlib.import_module("nomad_python_api")
    for info in pkgutil.walk_packages(package.__path__, "nomad_python_api."):
        if ".rest" in info.name or ".data" in info.name or info.name.endswith("cli"):
            continue
        module = importlib.import_module(info.name)
        for value in vars(module).values():
            items = value.values() if isinstance(value, dict) else [value]
            yield from (v for v in items if isinstance(v, Operation))


# Scopes the SDK asks for on purpose, beyond NOMAD's route declaration.
_STRICTER = {"uploads.create_published": {Scope.UPLOADS_PUBLISH}}   # publishing needs consent locally


def test_hand_written_operations_use_the_scopes_nomad_declares():
    shape = lambda method, path: (method, re.sub(r"\{\w+\}", "{}", path))     # noqa: E731
    nomad = {shape(r["method"], r["path"]): {Scope(s) for s in r["scopes"] or ()} for r in routes().values()}
    checked = 0
    for op in {id(o): o for o in _sdk_operations()}.values():
        key = shape(op.method, op.path)
        if key in nomad:
            checked += 1
            expected = nomad[key] | _STRICTER.get(op.info.name, set())
            assert set(op.info.required_scopes) == expected, (op.info.name, op.method, op.path)
    assert checked >= 40


def test_policy_names_only_existing_routes():
    from nomad_python_api.rest import overrides
    for key in {*overrides.RETRY_SAFE, *overrides.FILE_PATH_PARAMS, *overrides.RESPONSE_LIMITS}:
        assert key in routes(), key


# --- records inherit NOMAD's models ----------------------------------------------------------

def test_records_inherit_nomad_and_hide_inputs():
    nomad_cls = nomad_model("nomad.app.v1.routers.datasets:DatasetResponse")
    cls = record("nomad.app.v1.routers.datasets:DatasetResponse")
    assert issubclass(cls, nomad_cls) and cls.model_fields.keys() == nomad_cls.model_fields.keys()
    parsed = cls.model_validate({"dataset_id": "DS1", "data": DATASET, "new_field": 1})
    assert isinstance(parsed, nomad_cls) and parsed.data.dataset_name == "Si"
    with pytest.raises(Exception) as error:
        cls.model_validate({"dataset_id": ["secret-token-value"], "data": DATASET})
    assert "secret-token-value" not in str(error.value)


def test_operation_comes_from_the_route_table():
    op = operation("entries.post_entries_metadata_query")
    assert (op.method, op.path, op.can_retry) == ("POST", "/entries/query", True)
    assert op.info.required_scopes == frozenset({Scope.ENTRIES_READ})
    assert operation("uploads.get_upload_raw_path").file_path_parameters == frozenset({"path"})
    assert operation("datasets.post_datasets").can_retry is False


# --- the transport ---------------------------------------------------------------------------

def test_requests_map_to_routes_and_keep_file_path_slashes():
    assert match("GET", "/datasets/DS1") == ("datasets.get_dataset", "/datasets/DS1")
    assert match("GET", "/datasets") == ("datasets.get_datasets", "/datasets")
    assert match("GET", "/uploads/UP1/raw/a%20b%2Fc.txt") == ("uploads.get_upload_raw_path", "/uploads/UP1/raw/a%20b/c.txt")
    assert match("POST", "/uploads/UP1/action/publish")[0] == "uploads.post_upload_action_publish"
    with pytest.raises(ValueError, match="No NOMAD route"):
        match("GET", "/nowhere")


# --- calls --------------------------------------------------------------------------------

@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_get_returns_the_generated_model(nomad_http, client):
    from nomad_python_api.rest.generated.models import DatasetResponse
    nomad_http.respond = lambda r: httpx.Response(200, json={"dataset_id": "DS1", "data": DATASET, "extra": 1})
    result = client.rest.datasets.get_dataset("DS1")
    assert isinstance(result, DatasetResponse) and result.data.dataset_type == "owned"
    request = nomad_http.requests[-1]
    assert (request.method, request.url.path.endswith("/datasets/DS1")) == ("GET", True)
    assert request.headers["Authorization"] == "Bearer t"


def test_query_parameters_lists_and_unknown_names(nomad_http, client):
    nomad_http.respond = lambda r: httpx.Response(200, json={"pagination": {"page_size": 10, "total": 1}, "data": [DATASET]})
    page = client.rest.datasets.get_datasets(user_id=["a", "b"], order="desc", page_size=5)
    assert page.data[0].dataset_id == "DS1"
    params = nomad_http.requests[-1].url.params
    assert params.get_list("user_id") == ["a", "b"] and params["order"] == "desc" and params["page_size"] == "5"
    with pytest.raises(TypeError, match="colour"):
        client.rest.datasets.get_datasets(colour="red")
    with pytest.raises(AttributeError, match="available"):
        client.rest.datasets.get_everything


def test_json_bodies_are_models_or_mappings_sent_as_given(nomad_http, client):
    from nomad_python_api.rest.generated.models import DatasetCreate
    nomad_http.respond = lambda r: httpx.Response(200, json={"dataset_id": "DS1", "data": DATASET})
    client.rest.datasets.post_datasets(body=DatasetCreate(dataset_name="Si"))
    assert json.loads(nomad_http.requests[-1].content)["dataset_name"] == "Si"
    client.rest.datasets.post_datasets(body={"dataset_name": "Si", "plugin_field": 1})
    assert json.loads(nomad_http.requests[-1].content) == {"dataset_name": "Si", "plugin_field": 1}
    with pytest.raises(TypeError, match="no request body"):
        client.rest.datasets.get_dataset("DS1", body={"x": 1})


def test_binary_routes_stream_to_a_sink(nomad_http, client):
    nomad_http.respond = lambda r: httpx.Response(200, content=b"x" * 1000)
    chunks: list[bytes] = []
    assert client.rest.uploads.get_upload_raw_path("UP1", "a b/c.txt", sink=chunks.append) == 1000
    assert nomad_http.requests[-1].url.raw_path.split(b"?")[0].endswith(b"/uploads/UP1/raw/a%20b/c.txt")
    with pytest.raises(TypeError, match="sink"):
        client.rest.uploads.get_upload_raw_path("UP1", "a")
    with pytest.raises(InvalidResponseError):
        client.rest.uploads.get_upload_raw_path("UP1", "a", sink=chunks.append, max_response_bytes=10)


def test_multipart_routes_stream_files(nomad_http, client):
    import io
    nomad_http.respond = lambda r: httpx.Response(200, json={"upload_id": "UP1", "data": {"upload_id": "UP1"}})
    client.rest.uploads.post_upload(files=[("file", ("a.txt", io.BytesIO(b"hello"), "text/plain"))])
    request = nomad_http.requests[-1]
    assert request.headers["Content-Type"].startswith("multipart/form-data") and b"hello" in request.content
    with pytest.raises(TypeError, match="no file upload"):
        client.rest.datasets.get_dataset("DS1", files=[])


def test_writes_with_unknown_outcome_and_bad_replies(nomad_http, client):
    def fail(request):
        raise httpx.ConnectError("down", request=request)
    nomad_http.respond = fail
    with pytest.raises(DataWriteOutcomeUnknownError):
        client.rest.datasets.post_datasets(body={"dataset_name": "Si"})
    assert len(nomad_http.requests) == 1                      # a write is never replayed
    with pytest.raises(TransportError):
        client.rest.datasets.get_dataset("DS1")
    nomad_http.respond = lambda r: httpx.Response(200, json={"data": {"dataset_create_time": "not a date"}})
    with pytest.raises(InvalidResponseError):
        client.rest.datasets.get_dataset("DS1")
    with pytest.raises(DataWriteOutcomeUnknownError):
        client.rest.datasets.post_datasets(body={"dataset_name": "Si"})


def test_error_statuses_raise_typed_errors(nomad_http, client):
    from nomad_python_api.exceptions import HttpResponseError
    nomad_http.respond = lambda r: httpx.Response(404, json={"detail": "nope"})
    with pytest.raises(HttpResponseError) as error:
        client.rest.datasets.get_dataset("DS1")
    assert error.value.status_code == 404


def test_routes_without_scopes_fail_closed_under_enforced_scopes(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t"), enforced_scopes=[Scope.DATASETS_READ]) as c:
        with pytest.raises(ScopeNotAllowedError, match="declares no scope"):
            c.rest.auth.get_token(body={"username": "u", "password": "p"})
        with pytest.raises(ScopeNotAllowedError):
            c.rest.datasets.post_datasets(body={"dataset_name": "Si"})
    assert nomad_http.requests == []


def test_generated_functions_called_directly_use_the_pipeline(nomad_http, client):
    from nomad_python_api.rest.generated.api.datasets import get_dataset
    from nomad_python_api.rest.generated.models import DatasetResponse
    nomad_http.respond = lambda r: httpx.Response(200, json={"dataset_id": "DS1", "data": DATASET})
    reply = get_dataset.sync("DS1", client=client.rest.http_client)
    assert isinstance(reply, DatasetResponse)
    assert nomad_http.requests[-1].headers["Authorization"] == "Bearer t"


def test_discovery(client):
    assert "datasets" in client.rest.group_names() and client.rest.nomad_version == table()["nomad"]
    assert repr(client.rest.groups).startswith("<client.rest.groups")   # NOMAD's /groups router, not a helper
    helpers = {n for n in vars(type(client.rest)) if not n.startswith("_")} | {"nomad_version", "http_client"}
    assert not helpers & set(client.rest.group_names())
    described = client.rest.datasets.get_datasets.describe()
    assert "GET /datasets" in described and "page_size?" in described and "scopes:" in described
    assert any(op.key == "datasets.assign_doi" for op in client.rest.find("doi"))


def test_importing_the_sdk_does_not_import_nomads_server():
    code = ("import sys, nomad_python_api; from nomad_python_api import NomadClient; "
            "print(any(m.startswith('nomad.app') for m in sys.modules))")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=300)
    assert out.stdout.strip() == "False", out.stderr
