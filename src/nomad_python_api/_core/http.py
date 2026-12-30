# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""HTTP plumbing shared by every operation.

- Settings: ``ConnectionLimits``, ``NetworkTimeouts``, ``RetryPolicy`` (frozen, validated).
- ``normalize_endpoint``: ``"prod"`` or a complete HTTPS ``.../api/v1`` URL, nothing else.
- ``NomadTransport``: a connection pool several clients can share.
- ``Operation``: what one call is (method, path, status, scopes, retry safety).
- ``RequestPipeline``: sends an ``Operation`` with the credential's token, scope checks, retries for
  replay-safe calls only, per-phase and overall timeouts, and response-size limits.
- ``Reply``: what came back (status, headers, raw body, and the decoded value).
"""

from __future__ import annotations

import json
import ssl
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import closing
from dataclasses import dataclass, fields
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from http import HTTPStatus
from os import PathLike
from random import uniform
from sys import float_info
from threading import TIMEOUT_MAX
from time import monotonic, sleep
from types import TracebackType
from typing import IO, TYPE_CHECKING, Any
from urllib.parse import quote, urlsplit

import httpx

from .._scopes import Scope
from ..errors import (
    HttpResponseError,
    InvalidResponseError,
    PoolTimeoutError,
    ScopeNotAllowedError,
    TransportError,
)
from ..types import UploadFiles

if TYPE_CHECKING:
    from ..auth import Credential

CENTRAL = 'https://nomad-lab.eu/prod/v1/api/v1'
MAX_RESPONSE_BYTES = 256 * 1024  # default cap on a JSON reply
_CHUNK = 64 * 1024


# Settings -------------------------------------------------------------------------------------


def _check_seconds(name: str, value: float, *, allow_zero: bool = False) -> None:
    if (
        type(value) not in (int, float)
        or not (0 <= value <= float_info.max)
        or (value == 0 and not allow_zero)
    ):
        raise ValueError(
            f'{name} must be a finite {"nonnegative" if allow_zero else "positive"} number of seconds.'
        )


_ERROR_STATUSES = range(400, 600)  # the 4xx and 5xx statuses a retry policy may name


@dataclass(frozen=True, kw_only=True)
class ConnectionLimits:
    """Size of the connection pool and how long idle connections are kept."""

    max_connections: int = 10
    max_keepalive_connections: int = 5
    keepalive_expiry: float = 5.0

    def __post_init__(self) -> None:
        if type(self.max_connections) is not int or self.max_connections < 1:
            raise ValueError('max_connections must be a positive integer.')
        if (
            type(self.max_keepalive_connections) is not int
            or self.max_keepalive_connections < 0
        ):
            raise ValueError('max_keepalive_connections must be a nonnegative integer.')
        _check_seconds('keepalive_expiry', self.keepalive_expiry, allow_zero=True)

    def to_httpx(self) -> httpx.Limits:
        return httpx.Limits(
            max_connections=self.max_connections,
            max_keepalive_connections=min(
                self.max_keepalive_connections, self.max_connections
            ),
            keepalive_expiry=self.keepalive_expiry,
        )


@dataclass(frozen=True, kw_only=True)
class NetworkTimeouts:
    """Timeouts in seconds for each network phase of a request."""

    connect: float = 5.0
    pool: float = 10.0
    read: float = 10.0
    write: float = 10.0

    def __post_init__(self) -> None:
        for setting in fields(self):
            value = getattr(self, setting.name)
            _check_seconds(setting.name, value)
            if value > TIMEOUT_MAX:
                raise ValueError(
                    f'{setting.name} must not exceed the runtime timeout limit ({TIMEOUT_MAX:g} s).'
                )


@dataclass(frozen=True, kw_only=True)
class RetryPolicy:
    """Bounded retries for replay-safe operations; writes are never retried.

    ``max_attempts`` includes the first request. ``Retry-After`` is honoured up to
    ``retry_after_limit`` seconds; otherwise the delay is exponential with jitter.
    """

    max_attempts: int = 2
    backoff_factor: float = 0.25
    max_backoff: float = 2.0
    jitter: float = 0.1
    retry_after_limit: float = 10.0
    status_codes: frozenset[int] = frozenset({408, 429, 500, 502, 503, 504})

    def __post_init__(self) -> None:
        if type(self.max_attempts) is not int or self.max_attempts < 1:
            raise ValueError('max_attempts must be a positive integer.')
        for name in ('backoff_factor', 'max_backoff', 'jitter', 'retry_after_limit'):
            _check_seconds(name, getattr(self, name), allow_zero=True)
        if self.backoff_factor > self.max_backoff:
            raise ValueError('backoff_factor must not exceed max_backoff.')
        if any(
            type(code) is not int or code not in _ERROR_STATUSES
            for code in self.status_codes
        ):
            raise ValueError(
                'status_codes must contain HTTP error status integers from 400 to 599.'
            )

    def delay(self, attempt: int, retry_after: str | None) -> float:
        """Seconds to wait before attempt ``attempt + 1``."""
        if retry_after:
            seconds: float | None
            try:
                seconds = float(retry_after)
            except ValueError:
                try:
                    then = parsedate_to_datetime(retry_after)
                    then = then if then.tzinfo else then.replace(tzinfo=UTC)
                    seconds = (then - datetime.now(UTC)).total_seconds()
                except (TypeError, ValueError, OverflowError):
                    seconds = None
            if seconds is not None:
                return min(max(0.0, seconds), self.retry_after_limit)
        base = min(self.backoff_factor * 2.0 ** (attempt - 1), self.max_backoff)
        return min(self.max_backoff, base + uniform(0.0, self.jitter))


def normalize_endpoint(endpoint: str) -> str:
    """A deployment's API base URL: ``"prod"`` (NOMAD Central) or a complete ``https://.../api/v1`` URL."""
    if endpoint == 'prod':
        return CENTRAL
    message = "Use 'prod' or a complete HTTPS NOMAD API base URL."
    if any(c in '?#\\' or c.isspace() or not c.isprintable() for c in endpoint):
        raise ValueError(message)
    try:
        parsed, url = urlsplit(endpoint), httpx.URL(endpoint)
        port = parsed.port
    except (ValueError, httpx.InvalidURL):
        raise ValueError(message) from None
    path = parsed.path.rstrip('/')
    if (
        parsed.scheme != 'https'
        or not parsed.hostname
        or '@' in parsed.netloc
        or port == 0
        or not path.endswith('/api/v1')
        or {'.', '..'} & set(path.split('/'))
        or '%' in path
    ):
        raise ValueError(message)
    return str(url).rstrip('/')


def _tls(ca_bundle: str | PathLike[str] | None) -> bool | ssl.SSLContext:
    return (
        True if ca_bundle is None else ssl.create_default_context(cafile=str(ca_bundle))
    )


def _require(value: Any, kind: type, name: str) -> None:
    if value is not None and not isinstance(value, kind):
        raise TypeError(f'{name} must be a {kind.__name__} instance.')


# Shared connection pool -----------------------------------------------------------------------


class NomadTransport:
    """A connection pool that several ``NomadClient`` objects can share; the caller closes it."""

    def __init__(
        self,
        *,
        pool_limits: ConnectionLimits | None = None,
        ca_bundle: str | PathLike[str] | None = None,
    ) -> None:
        _require(pool_limits, ConnectionLimits, 'pool_limits')
        self.ca_bundle = ca_bundle  # also trusted for the clients' identity services
        self._http = httpx.HTTPTransport(
            limits=(pool_limits or ConnectionLimits()).to_httpx(),
            verify=_tls(ca_bundle),
            trust_env=False,
        )
        self.is_closed = False

    def close(self) -> None:
        """Close the pool once the clients using it are done."""
        if not self.is_closed:
            self.is_closed = True
            self._http.close()

    def __enter__(self) -> NomadTransport:
        if self.is_closed:
            raise RuntimeError('The NOMAD transport is closed.')
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()


class _Borrowed(httpx.BaseTransport):
    """A client's view of a shared ``NomadTransport``: refuses to send once the pool is closed."""

    def __init__(self, transport: NomadTransport) -> None:
        self._transport = transport

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        if self._transport.is_closed:
            raise RuntimeError('The NOMAD transport is closed.')
        return self._transport._http.handle_request(request)


# Operations -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class OperationInfo:
    """Name, description, and required scopes of an operation."""

    name: str
    description: str
    required_scopes: frozenset[Scope]


@dataclass(frozen=True)
class Operation:
    """One NOMAD call: method, path template, expected status, and retry safety.

    ``retryable=None`` means GET is replay-safe and every other method is not; read-only POSTs
    opt in with ``True``. ``file_path_parameters`` keep ``/`` literal between encoded segments.
    """

    info: OperationInfo
    method: str
    path: str
    success_status: int = 200
    retryable: bool | None = None
    file_path_parameters: frozenset[str] = frozenset()

    @property
    def can_retry(self) -> bool:
        return self.method == 'GET' if self.retryable is None else self.retryable


def check_token(token: str | None) -> str | None:
    """A bearer token (PAT or JWT) as given, or ``None``; rejects values that are not one token."""
    if token is None:
        return None
    if not (
        isinstance(token, str)
        and token
        and token.isascii()
        and token.isprintable()
        and ' ' not in token
    ):
        raise ValueError(
            "credential must be a token without whitespace or the 'Bearer' prefix."
        )
    return token


# Deadlines ------------------------------------------------------------------------------------


class _Deadline:
    """The overall time budget of one call, checked between chunks and before waits."""

    def __init__(self, operation: str, seconds: float | None) -> None:
        if seconds is not None and (
            type(seconds) not in (int, float) or not 0 < seconds < float('inf')
        ):
            raise ValueError(
                'overall_timeout must be a finite positive number of seconds.'
            )
        self._operation = operation
        self._end = None if seconds is None else monotonic() + seconds

    def check(self) -> None:
        if self._end is not None and monotonic() > self._end:
            raise TransportError(f'{self._operation} exceeded its overall time limit.')

    def wait(self, seconds: float) -> None:
        self.check()
        if self._end is not None and monotonic() + seconds > self._end:
            raise TransportError(f'{self._operation} exceeded its overall time limit.')
        sleep(seconds)

    def reader(self, file: IO[bytes]) -> IO[bytes]:
        """``file`` with each ``read`` checking the deadline (multipart uploads)."""
        deadline = self

        class Reader:
            def read(self, size: int = -1) -> bytes:
                deadline.check()
                return file.read(size)

            def __getattr__(self, name: str) -> Any:
                return getattr(file, name)

        return Reader()  # ty: ignore[invalid-explicit-return]

    def chunks(self, chunks: Iterable[bytes]) -> Iterator[bytes]:
        for chunk in chunks:
            self.check()
            yield chunk


# The pipeline ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class Reply:
    """A successful reply: status, headers, the raw body (empty when streamed), and its value.

    ``value`` is the decoded JSON for ``send_detailed`` (``None`` for 204) and the byte count for
    ``stream_detailed``.
    """

    status_code: int
    headers: httpx.Headers
    content: bytes
    value: Any


class RequestPipeline:
    """Send operations to one deployment with one credential and the client's network rules.

    By default the pipeline owns an ``httpx.Client``. A shared ``transport`` (``NomadTransport``)
    or a caller-owned ``http_client`` can replace it; a borrowed client keeps its own transport,
    trust, pool, and timeouts.
    """

    def __init__(  # noqa: PLR0913 (keyword-only settings, the same as NomadClient's)
        self,
        *,
        endpoint: str,
        credential: Credential | None = None,
        enforced_scopes: Iterable[Scope] | None = None,
        ca_bundle: str | PathLike[str] | None = None,
        pool_limits: ConnectionLimits | None = None,
        timeouts: NetworkTimeouts | None = None,
        retry_policy: RetryPolicy | None = None,
        transport: NomadTransport | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.endpoint = normalize_endpoint(endpoint)
        self._credential = credential
        scopes = None if enforced_scopes is None else tuple(enforced_scopes)
        if scopes is not None and any(not isinstance(scope, Scope) for scope in scopes):
            raise TypeError('enforced_scopes must contain Scope members.')
        self.enforced_scopes = None if scopes is None else frozenset(scopes)
        _require(retry_policy, RetryPolicy, 'retry_policy')
        _require(timeouts, NetworkTimeouts, 'timeouts')
        _require(pool_limits, ConnectionLimits, 'pool_limits')
        _require(transport, NomadTransport, 'transport')
        self._retry = retry_policy or RetryPolicy()
        self._transport = transport
        self._closed = False
        self._owns_http = http_client is None
        if http_client is not None:
            if not isinstance(http_client, httpx.Client):
                raise TypeError('http_client must be a synchronous httpx.Client.')
            if any(
                option is not None
                for option in (transport, ca_bundle, pool_limits, timeouts)
            ):
                raise ValueError(
                    'http_client supplies transport, CA trust, pool limits, and timeouts.'
                )
            if http_client.is_closed:
                raise ValueError('http_client is closed.')
            self._http = http_client
            return
        if transport is not None:
            if ca_bundle is not None or pool_limits is not None:
                raise ValueError('Configure CA trust and pool limits on transport.')
            if transport.is_closed:
                raise ValueError('transport is closed.')
        t = timeouts or NetworkTimeouts()
        network: dict[str, Any] = (
            {'transport': _Borrowed(transport)}
            if transport is not None
            else {
                'verify': _tls(ca_bundle),
                'limits': (pool_limits or ConnectionLimits()).to_httpx(),
            }
        )
        self._http = httpx.Client(
            timeout=httpx.Timeout(
                connect=t.connect, pool=t.pool, read=t.read, write=t.write
            ),
            follow_redirects=False,
            trust_env=False,
            **network,
        )

    @property
    def is_closed(self) -> bool:
        return self._closed or self._http.is_closed

    def close(self) -> None:
        """Close the pipeline; a caller-owned ``http_client`` or ``transport`` stays open."""
        if not self._closed:
            self._closed = True
            if self._owns_http:
                self._http.close()

    def check(self, operation: Operation) -> None:
        """Fail before any HTTP request if the client is closed or the scope policy forbids it."""
        if self.is_closed:
            raise RuntimeError('The NOMAD client is closed.')
        if self._transport is not None and self._transport.is_closed:
            raise RuntimeError('The NOMAD transport is closed.')
        info = operation.info
        if self.enforced_scopes is not None:
            outside = info.required_scopes - self.enforced_scopes
            if outside:
                raise ScopeNotAllowedError(info.name, outside)

    def send(self, operation: Operation, **options: Any) -> Any:
        """Send ``operation`` and return its JSON reply (``None`` for 204); see ``send_detailed``."""
        return self.send_detailed(operation, **options).value

    def send_detailed(  # noqa: PLR0913 (one keyword per part of a request)
        self,
        operation: Operation,
        *,
        path_parameters: Mapping[str, str] | None = None,
        query: httpx.QueryParams | None = None,
        headers: Mapping[str, str] | None = None,
        json_body: object = None,
        files: UploadFiles | None = None,
        form: Mapping[str, str] | None = None,
        content: Iterable[bytes] | None = None,
        content_type: str | None = None,
        overall_timeout: float | None = None,
        max_response_bytes: int = MAX_RESPONSE_BYTES,
    ) -> Reply:
        """Send ``operation`` and return the reply, its JSON decoded (``None`` for 204).

        The body is ``json_body``, multipart ``files`` (with ``form`` fields), or a ``content`` byte
        stream (labelled ``content_type``); uploads are streamed, not loaded. ``max_response_bytes`` caps the reply.
        ``headers`` are extra request headers; they cannot replace the package's own.
        """
        if sum(value is not None for value in (json_body, files, content)) > 1:
            raise ValueError(
                'Send JSON, multipart files, or a content stream, not several.'
            )
        if type(max_response_bytes) is not int or max_response_bytes < 1:
            raise ValueError('max_response_bytes must be a positive integer.')
        deadline = _Deadline(operation.info.name, overall_timeout)
        body: dict[str, Any] = {'json': json_body}
        if files is not None:
            body = {"files": [(field, (name, deadline.reader(file), kind)) for field, (name, file, kind) in files],
                    "data": dict(form or {})}  # fmt: skip
        elif content is not None:
            body = {'content': deadline.chunks(content)}

        def read(response: httpx.Response, name: str) -> bytes:
            data = bytearray()
            for chunk in response.iter_bytes(chunk_size=_CHUNK):
                deadline.check()
                if len(data) + len(chunk) > max_response_bytes:
                    raise InvalidResponseError(
                        f'{name} response exceeded the size limit.'
                    )
                data.extend(chunk)
            return bytes(data)

        status, reply_headers, raw = self._call(operation, path_parameters, query, body, read, deadline,
                                                "application/json", replayable=lambda: True,
                                                content_type=content_type, headers=headers)  # fmt: skip
        if raw is None:
            return Reply(status, reply_headers, b'', None)
        try:
            return Reply(status, reply_headers, raw, json.loads(raw))
        except (ValueError, RecursionError):
            pass
        raise InvalidResponseError(f'{operation.info.name} returned invalid JSON.')

    def stream(self, operation: Operation, **options: Any) -> int:
        """Stream the reply body to ``sink`` and return the byte count; see ``stream_detailed``."""
        count: int = self.stream_detailed(operation, **options).value
        return count

    def stream_detailed(  # noqa: PLR0913 (one keyword per part of a request)
        self,
        operation: Operation,
        *,
        sink: Callable[[bytes], object],
        path_parameters: Mapping[str, str] | None = None,
        query: httpx.QueryParams | None = None,
        headers: Mapping[str, str] | None = None,
        json_body: object = None,
        max_bytes: int | None = None,
        overall_timeout: float | None = None,
    ) -> Reply:
        """Stream the reply body to ``sink`` in chunks; the reply's ``value`` is the byte count.

        Memory stays bounded by the chunk size. Once bytes reached ``sink`` the call is no
        longer replayed, so a retry never duplicates data.
        """
        if max_bytes is not None and (type(max_bytes) is not int or max_bytes < 0):
            raise ValueError('max_bytes must be a nonnegative integer.')
        deadline = _Deadline(operation.info.name, overall_timeout)
        delivered = 0

        def consume(response: httpx.Response, name: str) -> int:
            nonlocal delivered
            total = 0
            for chunk in response.iter_bytes(chunk_size=_CHUNK):
                deadline.check()
                total += len(chunk)
                if max_bytes is not None and total > max_bytes:
                    raise InvalidResponseError(
                        f'{name} download exceeded the {max_bytes}-byte limit.'
                    )
                sink(chunk)
                delivered += len(chunk)
            return total

        status, reply_headers, total = self._call(operation, path_parameters, query, {"json": json_body}, consume,
                                                  deadline, "application/octet-stream",
                                                  replayable=lambda: delivered == 0, headers=headers)  # fmt: skip
        return Reply(status, reply_headers, b'', total or 0)

    def _call(  # noqa: PLR0913, PLR0917 (the private send loop takes every part of a call)
        self,
        operation: Operation,
        path_parameters: Mapping[str, str] | None,
        query: httpx.QueryParams | None,
        body: dict[str, Any],
        consume: Callable[[httpx.Response, str], Any],
        deadline: _Deadline,
        accept: str,
        *,
        replayable: Callable[[], bool],
        content_type: str | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> tuple[int, httpx.Headers, Any]:
        """Send with retries; returns the status, the reply headers, and ``consume``'s result (``None`` for 204)."""
        self.check(operation)
        info = operation.info
        token = (
            check_token(self._credential.access_token()) if self._credential else None
        )  # asked for on every call, so a credential can renew its token
        path = operation.path
        if path_parameters:
            safe = operation.file_path_parameters
            path = path.format(
                **{
                    k: quote(v, safe='/' if k in safe else '')
                    for k, v in path_parameters.items()
                }
            )
        headers = {
            **(headers or {}),
            **(
                {'Authorization': f'Bearer {token}'} if token else {}
            ),  # no header for anonymous access
            'Accept': accept,
            'Accept-Encoding': 'identity',
            **({'Content-Type': content_type} if content_type else {}),
        }
        attempts = self._retry.max_attempts if operation.can_retry else 1
        failure: TransportError | None = None
        for attempt in range(1, attempts + 1):
            deadline.check()
            try:
                with closing(
                    self._request(operation, path, query, body, headers)
                ) as response:
                    status = response.status_code
                    if status == operation.success_status:
                        if status == HTTPStatus.NO_CONTENT:
                            return status, response.headers, None
                        if (
                            response.headers.get('Content-Encoding', 'identity').lower()
                            != 'identity'
                        ):
                            raise InvalidResponseError(
                                f'{info.name} returned an unsupported content encoding.'
                            )
                        return status, response.headers, consume(response, info.name)
                    if not (
                        attempt < attempts
                        and status in self._retry.status_codes
                        and replayable()
                    ):
                        raise HttpResponseError.for_status(info.name, status)
                    delay = self._retry.delay(
                        attempt, response.headers.get('Retry-After')
                    )
            except httpx.TransportError as error:
                if self._owns_http and isinstance(error, httpx.PoolTimeout):
                    failure = PoolTimeoutError(
                        f'{info.name} timed out waiting for a connection before sending.'
                    )
                    break
                failure = TransportError(
                    f'{info.name} could not reach NOMAD or exceeded a network timeout.'
                )
                if attempt >= attempts or not replayable():
                    break
                delay = self._retry.delay(attempt, None)
            deadline.wait(delay)
        assert failure is not None
        raise failure from None  # the httpx error may carry URLs or payload details

    def _request(
        self, operation: Operation, path: str, query: httpx.QueryParams | None, body: dict[str, Any],
        headers: dict[str, str],
    ) -> httpx.Response:  # fmt: skip
        url = httpx.URL(self.endpoint + path)
        headers = {'Host': url.netloc.decode('ascii'), **headers}
        if self._owns_http:
            request = self._http.build_request(
                operation.method, url, params=query, headers=headers, **body
            )
            return self._http.send(
                request, stream=True, auth=None, follow_redirects=False
            )
        # A borrowed client: send without merging its own defaults, and treat failures in its
        # hooks as unknown outcomes, since the request may have reached NOMAD.
        request = httpx.Request(
            operation.method, url, params=query, headers=headers, **body
        )
        try:
            return self._http.send(
                request, stream=True, auth=None, follow_redirects=False
            )
        except httpx.HTTPStatusError as error:
            if _same_request(error, request):
                return error.response
        except httpx.TransportError as error:
            if _same_request(error, request):
                raise  # failed before a reply: handled like the pipeline's own failures
        except Exception:
            pass
        raise TransportError(
            f'{operation.info.name} failed in the borrowed HTTP client. The request may have reached NOMAD.'
        )


def _same_request(
    error: httpx.HTTPStatusError | httpx.TransportError, request: httpx.Request
) -> bool:
    try:
        if isinstance(error, httpx.HTTPStatusError):
            return error.request is request and error.response.request is request
        return error.request is request
    except RuntimeError:  # a hook raised an error without a request attached
        return False
