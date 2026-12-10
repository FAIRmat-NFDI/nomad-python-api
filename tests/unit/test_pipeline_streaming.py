import io
from email.parser import BytesParser
from email.policy import default

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, Scope
from nomad_python_api._core import http as _pipeline
from nomad_python_api._core.http import Operation, OperationInfo
from nomad_python_api.exceptions import (
    AuthorizationError,
    HttpResponseError,
    InvalidResponseError,
    ScopeNotAllowedError,
    TransportError,
)
from nomad_python_api.identity import BearerTokenCredential

CENTRAL = "https://nomad-lab.eu/prod/v1/api/v1"
DOWNLOAD = Operation(
    OperationInfo("test.download", "Download raw bytes.", frozenset({Scope.UPLOADS_READ})),
    "GET", "/uploads/{upload_id}/raw/{path}",
)
UPLOAD = Operation(
    OperationInfo("test.upload", "Upload raw bytes.", frozenset({Scope.UPLOADS_WRITE})),
    "PUT", "/uploads/{upload_id}/raw/{path}",
)


@pytest.fixture
def pipeline(nomad_http):
    client = NomadClient(credential=BearerTokenCredential("token-value"))
    yield client._pipeline
    client.close()


class _Chunks(httpx.SyncByteStream):
    def __init__(self, *chunks, fail_after=None):
        self._chunks, self._fail_after = chunks, fail_after

    def __iter__(self):
        for index, chunk in enumerate(self._chunks):
            if self._fail_after is not None and index == self._fail_after:
                raise httpx.ReadTimeout("slow")
            yield chunk


def test_stream_writes_chunks_and_returns_size(pipeline, nomad_http):
    nomad_http.respond = lambda request: httpx.Response(200, stream=_Chunks(b"abc", b"def"))
    received = []
    size = pipeline.stream(DOWNLOAD, sink=received.append,
                           path_parameters={"upload_id": "UP1", "path": "relax/OUT CAR"})
    assert size == 6 and b"".join(received) == b"abcdef"
    request = nomad_http.requests[0]
    assert str(request.url) == CENTRAL + "/uploads/UP1/raw/relax%2FOUT%20CAR"
    assert request.headers["Authorization"] == "Bearer token-value"
    assert request.headers["Accept-Encoding"] == "identity"
    assert request.headers["Accept"] == "application/octet-stream"


@pytest.mark.parametrize("status, error", [(404, HttpResponseError), (403, AuthorizationError)])
def test_stream_maps_status_errors(pipeline, nomad_http, status, error):
    nomad_http.respond = lambda request: httpx.Response(status, text="secret detail")
    with pytest.raises(error) as caught:
        pipeline.stream(DOWNLOAD, sink=lambda chunk: None, path_parameters={"upload_id": "U", "path": "x"})
    assert "secret detail" not in str(caught.value)


def test_stream_enforces_byte_limit(pipeline, nomad_http):
    nomad_http.respond = lambda request: httpx.Response(200, stream=_Chunks(b"1234", b"5678"))
    with pytest.raises(InvalidResponseError, match="6-byte limit"):
        pipeline.stream(DOWNLOAD, sink=lambda chunk: None, max_bytes=6,
                        path_parameters={"upload_id": "U", "path": "x"})


def _clock(fast_calls):
    calls = {"n": 0}

    def monotonic():
        calls["n"] += 1
        return 0.0 if calls["n"] <= fast_calls else 99.0
    return monotonic


def test_stream_enforces_overall_deadline(pipeline, nomad_http, monkeypatch):
    monkeypatch.setattr(_pipeline, "monotonic", _clock(3))   # start, pre-send check, first chunk
    big = b"x" * (70 * 1024)                                   # larger than one 64 KiB read chunk
    nomad_http.respond = lambda request: httpx.Response(200, stream=_Chunks(big, big))
    with pytest.raises(TransportError, match="overall time limit") as caught:
        pipeline.stream(DOWNLOAD, sink=lambda chunk: None, overall_timeout=10,
                        path_parameters={"upload_id": "U", "path": "x"})
    assert caught.value.__context__ is None


def test_stream_rejects_encoded_bodies(pipeline, nomad_http):
    nomad_http.respond = lambda request: httpx.Response(200, headers={"Content-Encoding": "gzip"}, content=b"x")
    with pytest.raises(InvalidResponseError, match="content encoding"):
        pipeline.stream(DOWNLOAD, sink=lambda chunk: None, path_parameters={"upload_id": "U", "path": "x"})


def test_stream_transport_failure_is_redacted(pipeline, nomad_http):
    first = b"a" * (70 * 1024)  # force one 64 KiB chunk into the caller's sink before failure
    nomad_http.respond = lambda request: httpx.Response(200, stream=_Chunks(first, b"b", fail_after=1))
    with pytest.raises(TransportError) as caught:
        pipeline.stream(DOWNLOAD, sink=lambda chunk: None, path_parameters={"upload_id": "U", "path": "x"})
    assert caught.value.__context__ is None and "slow" not in str(caught.value)
    assert len(nomad_http.requests) == 1  # bytes reached the sink, so replay would duplicate data


def test_stream_checks_scopes_before_any_request(nomad_http):
    client = NomadClient(credential=BearerTokenCredential("t"), enforced_scopes=set())
    with pytest.raises(ScopeNotAllowedError):
        client._pipeline.stream(DOWNLOAD, sink=lambda chunk: None, path_parameters={"upload_id": "U", "path": "x"})
    assert not nomad_http.requests


@pytest.mark.parametrize("options", [{"max_bytes": -1}, {"max_bytes": 1.5}, {"overall_timeout": 0},
                                     {"overall_timeout": float("inf")}])
def test_stream_validates_limits(pipeline, options):
    with pytest.raises(ValueError):
        pipeline.stream(DOWNLOAD, sink=lambda chunk: None, path_parameters={"upload_id": "U", "path": "x"},
                        **options)


def _multipart(request):
    request.read()
    message = BytesParser(policy=default).parsebytes(
        b"Content-Type: " + request.headers["Content-Type"].encode() + b"\r\n\r\n" + request.content
    )
    return [(part.get_param("name", header="content-disposition"), part.get_filename(), part.get_content())
            for part in message.iter_parts()]


def test_send_uploads_multipart_files(pipeline, nomad_http):
    nomad_http.respond = lambda request: httpx.Response(200, json={"upload_id": "UP1"})
    result = pipeline.send(UPLOAD, path_parameters={"upload_id": "UP1", "path": "relax"},
                           files=[("file", ("INCAR", io.BytesIO(b"ENCUT = 520\n"), "text/plain")),
                                  ("file", ("KPOINTS", io.BytesIO(b"8 8 8\n"), "text/plain"))])
    assert result == {"upload_id": "UP1"}
    parts = _multipart(nomad_http.requests[0])
    assert [(name, filename) for name, filename, _ in parts] == [("file", "INCAR"), ("file", "KPOINTS")]
    assert parts[0][2] in ("ENCUT = 520\n", b"ENCUT = 520\n")
    assert nomad_http.requests[0].headers["Accept"] == "application/json"


def test_send_streams_content(pipeline, nomad_http):
    def respond(request):
        request.read()
        assert request.content == b"part1part2"
        return httpx.Response(200, json={"ok": True})

    nomad_http.respond = respond
    assert pipeline.send(UPLOAD, path_parameters={"upload_id": "U", "path": "f"},
                         content=iter([b"part1", b"part2"])) == {"ok": True}


def test_upload_deadline_stops_reading(pipeline, nomad_http, monkeypatch):
    monkeypatch.setattr(_pipeline, "monotonic", _clock(2))   # start, pre-send check
    nomad_http.respond = lambda request: (request.read(), httpx.Response(200, json={}))[1]
    with pytest.raises(TransportError, match="overall time limit"):
        pipeline.send(UPLOAD, path_parameters={"upload_id": "U", "path": "f"}, overall_timeout=5,
                      content=iter([b"a", b"b"]))


def test_json_deadline_stops_a_progressing_response(pipeline, nomad_http, monkeypatch):
    monkeypatch.setattr(_pipeline, "monotonic", _clock(2))
    nomad_http.respond = lambda request: httpx.Response(
        200,
        stream=_Chunks(b'{"part":', b'"value"}'),
        request=request,
    )
    with pytest.raises(TransportError, match="overall time limit"):
        pipeline.send(UPLOAD, path_parameters={"upload_id": "U", "path": "f"}, overall_timeout=5)


def test_send_rejects_several_bodies(pipeline):
    with pytest.raises(ValueError, match="not several"):
        pipeline.send(UPLOAD, path_parameters={"upload_id": "U", "path": "f"},
                      json_body={}, content=iter([b"x"]))
