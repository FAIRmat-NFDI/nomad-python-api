# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The request pipeline: token, scopes, retries, limits, and failures."""

import io
from concurrent.futures import ThreadPoolExecutor
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Thread

import httpx
import pytest
from fixtures import BASE_URL, FakeNomad
from fixtures import fake_pipeline as wired

from nomad_python_api import Scope
from nomad_python_api._core import http as core
from nomad_python_api._core.http import (
    ConnectionLimits,
    NetworkTimeouts,
    NomadTransport,
    Operation,
    OperationInfo,
    RequestPipeline,
    RetryPolicy,
)
from nomad_python_api.auth import TokenCredential
from nomad_python_api.errors import (
    AuthorizationError,
    ClientAuthenticationError,
    HttpResponseError,
    InvalidResponseError,
    PoolTimeoutError,
    RateLimitError,
    ScopeNotAllowedError,
    TransportError,
)

SECRET = 'fake-secret-value'


def op(method: str, path: str, *scopes: Scope, **options: object) -> Operation:
    return Operation(OperationInfo(f"test.{method.lower()}", "A test operation.", frozenset(scopes)), method, path,
                     **options)  # ty: ignore[invalid-argument-type]  # fmt: skip


ME = op('GET', '/users/me', Scope.USERS_READ)
CREATE = op('POST', '/datasets', Scope.DATASETS_WRITE)
DOWNLOAD = op(
    'GET',
    '/uploads/{upload_id}/raw/{path}',
    Scope.UPLOADS_READ,
    file_path_parameters=frozenset({'path'}),
)
UPLOAD = op('PUT', '/uploads/{upload_id}/raw/{path}', Scope.UPLOADS_WRITE)


def raise_(error: Exception) -> httpx.Response:
    raise error


class Chunks(httpx.SyncByteStream):
    """A streamed reply body, optionally failing with a read timeout at chunk ``fail_at``."""

    def __init__(self, *chunks: bytes, fail_at: int | None = None) -> None:
        self.chunks, self.fail_at = chunks, fail_at

    def __iter__(self):
        for index, chunk in enumerate(self.chunks):
            if index == self.fail_at:
                raise httpx.ReadTimeout(SECRET)
            yield chunk


# Sending ---------------------------------------------------------------------------------------


def test_sends_the_token_and_safe_defaults(
    pipeline: RequestPipeline, fake_nomad: FakeNomad
) -> None:
    fake_nomad.route('GET', '/users/me', {'user_id': 'U1'})
    assert pipeline.send(ME) == {'user_id': 'U1'}
    request = fake_nomad.last
    assert str(request.url) == BASE_URL + '/users/me'
    assert request.headers['Authorization'] == 'Bearer test-token'
    assert (request.headers['Accept'], request.headers['Accept-Encoding']) == (
        'application/json',
        'identity',
    )
    owned = RequestPipeline(endpoint=BASE_URL)
    assert (owned._http.follow_redirects, owned._http.trust_env) == (False, False)
    assert owned._http.timeout == httpx.Timeout(connect=5, pool=10, read=10, write=10)
    owned.close()


def test_anonymous_requests_carry_no_authorization(fake_nomad: FakeNomad) -> None:
    fake_nomad.route('GET', '/users/me', {})
    wired(fake_nomad, credential=None).send(ME)
    assert 'Authorization' not in fake_nomad.last.headers


def test_scopes_are_checked_before_any_request(fake_nomad: FakeNomad) -> None:
    with pytest.raises(ScopeNotAllowedError) as caught:
        wired(fake_nomad, enforced_scopes=[Scope.DATASETS_READ]).send(ME)
    assert caught.value.missing_scopes == {Scope.USERS_READ}
    with pytest.raises(TypeError, match='Scope members'):
        wired(fake_nomad, enforced_scopes=['users:read'])
    assert fake_nomad.requests == []


def test_closed_pipelines_and_pools_refuse_to_send(fake_nomad: FakeNomad) -> None:
    pipeline = wired(fake_nomad)
    pipeline.close()
    with pytest.raises(RuntimeError, match='client is closed'):
        pipeline.send(ME)
    with NomadTransport() as pool:
        shared = RequestPipeline(
            endpoint=BASE_URL, credential=TokenCredential('test-token'), transport=pool
        )
    with pytest.raises(RuntimeError, match='transport is closed'):
        shared.send(ME)


# Failures --------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("status", "error"),
    [(302, HttpResponseError), (401, ClientAuthenticationError), (403, AuthorizationError),
     (429, RateLimitError), (500, HttpResponseError)],
)  # fmt: skip
def test_error_statuses_raise_typed_errors_without_the_reply(
    fake_nomad: FakeNomad, status: int, error: type[HttpResponseError]
) -> None:
    fake_nomad.respond = lambda request: httpx.Response(
        status, text=SECRET, headers={'Location': 'https://x.org'}
    )
    with pytest.raises(error) as caught:
        wired(fake_nomad, retry_policy=RetryPolicy(max_attempts=1)).send(ME)
    assert (caught.value.status_code, caught.value.operation) == (status, 'test.get')
    assert SECRET not in str(caught.value) and len(fake_nomad.requests) == 1


@pytest.mark.parametrize('content', [b'not-json', b' ' * (256 * 1024 + 1)])
def test_invalid_or_oversized_json_is_an_invalid_response(
    fake_nomad: FakeNomad, content: bytes
) -> None:
    fake_nomad.respond = lambda request: httpx.Response(200, content=content)
    with pytest.raises(InvalidResponseError):
        wired(fake_nomad).send(ME)


def test_compressed_replies_are_not_read(
    pipeline: RequestPipeline, fake_nomad: FakeNomad
) -> None:
    fake_nomad.respond = lambda request: httpx.Response(
        200, headers={'Content-Encoding': 'gzip'}, content=b'x'
    )
    with pytest.raises(InvalidResponseError, match='content encoding'):
        pipeline.send(ME)


def test_transport_failures_are_redacted_and_reads_retry(
    fake_nomad: FakeNomad, no_sleep: list[float]
) -> None:
    fake_nomad.respond = lambda request: raise_(
        httpx.ReadTimeout(SECRET, request=request)
    )
    with pytest.raises(TransportError, match='network timeout') as caught:
        wired(fake_nomad).send(ME)
    assert caught.value.__context__ is None and SECRET not in str(caught.value)
    assert (
        len(fake_nomad.requests) == 2 and len(no_sleep) == 1
    )  # two attempts by default


def test_writes_are_never_replayed(
    pipeline: RequestPipeline, fake_nomad: FakeNomad
) -> None:
    fake_nomad.respond = lambda request: raise_(
        httpx.ConnectError('down', request=request)
    )
    with pytest.raises(TransportError):
        pipeline.send(CREATE, json_body={'dataset_name': 'Si'})
    fake_nomad.respond = lambda request: httpx.Response(503)
    with pytest.raises(HttpResponseError):
        pipeline.send(CREATE, json_body={'dataset_name': 'Si'})
    assert len(fake_nomad.requests) == 2


def test_reads_retry_statuses_with_bounded_retry_after(
    fake_nomad: FakeNomad, no_sleep: list[float]
) -> None:
    replies = iter(
        [
            httpx.Response(503, headers={'Retry-After': '30'}),
            httpx.Response(200, json={'ok': 1}),
        ]
    )
    fake_nomad.respond = lambda request: next(replies)
    assert wired(fake_nomad, retry_policy=RetryPolicy(retry_after_limit=2)).send(
        ME
    ) == {'ok': 1}
    assert no_sleep == [2]


# Uploads and downloads -------------------------------------------------------------------------


def test_stream_writes_chunks_and_keeps_file_path_slashes(
    pipeline: RequestPipeline, fake_nomad: FakeNomad
) -> None:
    fake_nomad.respond = lambda request: httpx.Response(
        200, stream=Chunks(b'abc', b'def')
    )
    received: list[bytes] = []
    size = pipeline.stream(
        DOWNLOAD,
        sink=received.append,
        path_parameters={'upload_id': 'U 1', 'path': 'a b/c.txt'},
    )
    assert size == 6 and b''.join(received) == b'abcdef'
    assert fake_nomad.last.url.raw_path == b'/api/v1/uploads/U%201/raw/a%20b/c.txt'
    assert fake_nomad.last.headers['Accept'] == 'application/octet-stream'


def test_detailed_replies_carry_the_status_headers_and_body(
    pipeline: RequestPipeline, fake_nomad: FakeNomad
) -> None:
    fake_nomad.respond = lambda request: httpx.Response(
        201, json={'id': 1}, headers={'X-Request-Id': 'r1'}
    )
    reply = pipeline.send_detailed(op('POST', '/datasets', success_status=201))
    assert (
        reply.status_code,
        reply.headers['x-request-id'],
        reply.content,
        reply.value,
    ) == (
        201,
        'r1',
        b'{"id":1}',
        {'id': 1},
    )
    fake_nomad.respond = lambda request: httpx.Response(204)
    reply = pipeline.send_detailed(op('DELETE', '/datasets/DS1', success_status=204))
    assert (reply.status_code, reply.content, reply.value) == (204, b'', None)
    fake_nomad.respond = lambda request: httpx.Response(
        200, stream=Chunks(b'ab'), headers={'Content-Length': '2'}
    )
    reply = pipeline.stream_detailed(
        DOWNLOAD,
        sink=lambda chunk: None,
        path_parameters={'upload_id': 'U', 'path': 'a'},
    )
    assert (
        reply.status_code,
        reply.headers['content-length'],
        reply.content,
        reply.value,
    ) == (200, '2', b'', 2)


def test_stream_limits_and_partial_deliveries(
    pipeline: RequestPipeline, fake_nomad: FakeNomad
) -> None:
    params = {'upload_id': 'U', 'path': 'x'}
    fake_nomad.respond = lambda request: httpx.Response(
        200, stream=Chunks(b'1234', b'5678')
    )
    with pytest.raises(InvalidResponseError, match='6-byte limit'):
        pipeline.stream(
            DOWNLOAD, sink=lambda chunk: None, max_bytes=6, path_parameters=params
        )
    big = b'a' * (
        70 * 1024
    )  # one full 64 KiB chunk reaches the sink before the failure
    fake_nomad.respond = lambda request: httpx.Response(
        200, stream=Chunks(big, b'b', fail_at=1)
    )
    fake_nomad.requests.clear()
    with pytest.raises(TransportError) as caught:
        pipeline.stream(DOWNLOAD, sink=lambda chunk: None, path_parameters=params)
    assert (
        caught.value.__context__ is None and len(fake_nomad.requests) == 1
    )  # no replay after delivery
    for bad in (
        {'max_bytes': -1},
        {'overall_timeout': 0},
        {'overall_timeout': float('inf')},
    ):
        with pytest.raises(ValueError):
            pipeline.stream(
                DOWNLOAD, sink=lambda chunk: None, path_parameters=params, **bad
            )


def test_overall_deadline_stops_a_progressing_transfer(
    pipeline: RequestPipeline, fake_nomad: FakeNomad, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = iter(
        [0.0, 0.0, 0.0] + [99.0] * 10
    )  # start, pre-send check, first chunk; then too late
    monkeypatch.setattr(core, 'monotonic', lambda: next(clock))
    big = b'x' * (70 * 1024)
    fake_nomad.respond = lambda request: httpx.Response(200, stream=Chunks(big, big))
    with pytest.raises(TransportError, match='overall time limit'):
        pipeline.stream(DOWNLOAD, sink=lambda chunk: None, overall_timeout=10,
                        path_parameters={"upload_id": "U", "path": "x"})  # fmt: skip


def test_send_streams_multipart_files_and_content(
    pipeline: RequestPipeline, fake_nomad: FakeNomad
) -> None:
    fake_nomad.route('PUT', '/uploads/{upload_id}/raw/{path}', {'upload_id': 'U'})
    params = {'upload_id': 'U', 'path': 'relax'}
    pipeline.send(UPLOAD, path_parameters=params, files=[
        ("file", ("INCAR", io.BytesIO(b"ENCUT = 520\n"), "text/plain")),
        ("file", ("KPOINTS", io.BytesIO(b"8 8 8\n"), "text/plain")),
    ])  # fmt: skip
    request = fake_nomad.last
    request.read()
    message = BytesParser(policy=default).parsebytes(
        b'Content-Type: '
        + request.headers['Content-Type'].encode()
        + b'\r\n\r\n'
        + request.content
    )
    assert [part.get_filename() for part in message.iter_parts()] == [
        'INCAR',
        'KPOINTS',
    ]
    pipeline.send(
        UPLOAD,
        path_parameters=params,
        content=iter([b'part1', b'part2']),
        content_type='text/plain',
    )
    assert (
        fake_nomad.last.read() == b'part1part2'
        and fake_nomad.last.headers['Content-Type'] == 'text/plain'
    )
    with pytest.raises(ValueError, match='not several'):
        pipeline.send(
            UPLOAD, path_parameters=params, json_body={}, content=iter([b'x'])
        )


# A caller-owned httpx client ------------------------------------------------------------------


def test_borrowed_client_keeps_its_defaults_out_of_nomad_requests() -> None:
    seen: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={})

    with httpx.Client(transport=httpx.MockTransport(respond), auth=("app", "pw"), cookies={"s": "c"},
                      headers={"X-API-Key": "k"}, params={"page_size": 20}) as external:  # fmt: skip
        pipeline = RequestPipeline(
            endpoint=BASE_URL,
            credential=TokenCredential('test-token'),
            http_client=external,
        )
        pipeline.send(ME)
        pipeline.close()
        assert not external.is_closed
    request = seen[0]
    assert (
        str(request.url) == BASE_URL + '/users/me'
        and request.headers['Authorization'] == 'Bearer test-token'
    )
    assert 'X-API-Key' not in request.headers and 'Cookie' not in request.headers


@pytest.mark.parametrize('status', [401, 503])
def test_borrowed_client_hooks_keep_confirmed_statuses(status: int) -> None:
    respond = httpx.MockTransport(lambda request: httpx.Response(status, text=SECRET))
    with httpx.Client(
        transport=respond, event_hooks={'response': [httpx.Response.raise_for_status]}
    ) as external:
        pipeline = RequestPipeline(
            endpoint=BASE_URL,
            credential=TokenCredential('test-token'),
            http_client=external,
            retry_policy=RetryPolicy(max_attempts=1),
        )
        with pytest.raises(HttpResponseError) as caught:
            pipeline.send(ME)
    assert caught.value.status_code == status and caught.value.__context__ is None


def test_borrowed_client_hook_failures_are_unknown_outcomes() -> None:
    def hook(response: httpx.Response) -> None:
        raise RuntimeError(SECRET)

    respond = httpx.MockTransport(lambda request: httpx.Response(200))
    with httpx.Client(transport=respond, event_hooks={'response': [hook]}) as external:
        pipeline = RequestPipeline(
            endpoint=BASE_URL,
            credential=TokenCredential('test-token'),
            http_client=external,
        )
        with pytest.raises(TransportError, match='may have reached NOMAD') as caught:
            pipeline.send(ME)
    assert caught.value.__context__ is None and SECRET not in str(caught.value)


def test_conflicting_network_options_fail_at_construction() -> None:
    with NomadTransport() as pool, httpx.Client() as external:
        with pytest.raises(ValueError, match='http_client supplies'):
            RequestPipeline(endpoint=BASE_URL, http_client=external, transport=pool)
        with pytest.raises(ValueError, match='Configure CA trust and pool limits'):
            RequestPipeline(
                endpoint=BASE_URL, transport=pool, pool_limits=core.ConnectionLimits()
            )
        with pytest.raises(TypeError, match='NetworkTimeouts'):
            RequestPipeline(endpoint=BASE_URL, timeouts={})  # ty: ignore[invalid-argument-type]
    with pytest.raises(ValueError, match='transport is closed'):
        RequestPipeline(endpoint=BASE_URL, transport=pool)
    with pytest.raises(ValueError, match='http_client is closed'):
        RequestPipeline(endpoint=BASE_URL, http_client=external)


def test_a_full_pool_times_out_before_sending(monkeypatch: pytest.MonkeyPatch) -> None:
    """Real httpx pooling against a loopback server: the second call never reaches it."""
    started, release, paths = Event(), Event(), []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            paths.append(self.path)
            started.set()
            release.wait(timeout=10)
            self.send_response(200)
            self.send_header('Content-Length', '2')
            self.end_headers()
            self.wfile.write(b'{}')

        def log_message(self, format: str, *args: object) -> None:
            pass

    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        endpoint = (
            f'http://127.0.0.1:{server.server_port}/api/v1'  # plain HTTP is test-only
        )
        monkeypatch.setattr(core, 'normalize_endpoint', lambda _: endpoint)
        Thread(
            target=server.serve_forever, kwargs={'poll_interval': 0.05}, daemon=True
        ).start()
        pipeline = RequestPipeline(endpoint=endpoint,
                                   pool_limits=ConnectionLimits(max_connections=1),
                                   timeouts=NetworkTimeouts(pool=0.25))  # fmt: skip
        with ThreadPoolExecutor(max_workers=1) as executor:
            first = executor.submit(pipeline.send, ME)
            assert started.wait(timeout=5)
            try:
                with pytest.raises(PoolTimeoutError, match='before sending') as caught:
                    pipeline.send(ME)
                assert isinstance(caught.value, TransportError) and paths == [
                    '/api/v1/users/me'
                ]
            finally:
                release.set()
            assert first.result(timeout=5) == {}
        pipeline.close()
        server.shutdown()
