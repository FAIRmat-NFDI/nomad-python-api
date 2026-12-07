import json
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import closing
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from os import PathLike
from random import uniform
from time import monotonic, sleep
from typing import IO, Protocol
from urllib.parse import quote

import httpx
from httpx import Client as _HTTPClient

from .._network import ConnectionLimits, NetworkTimeouts, RetryPolicy
from .._scopes import Scope
from ..exceptions import (
    AuthorizationError,
    ClientAuthenticationError,
    HttpResponseError,
    InvalidResponseError,
    PoolTimeoutError,
    RateLimitError,
    ScopeNotAllowedError,
    ScopeNotGrantedError,
    TransportError,
)
from ._endpoint import normalize_endpoint
from ._operation import Operation
from ._transport import NomadTransport, _BorrowedTransport, _httpx_limits, _tls

_MAX_RESPONSE_BYTES = 256 * 1024
_CHUNK = 64 * 1024
_HTTP_ERRORS = {401: ClientAuthenticationError, 403: AuthorizationError, 429: RateLimitError}
UploadFiles = Sequence[tuple[str, tuple[str, IO[bytes], str]]]


class _Deadline:
    """Fail a streamed transfer once its overall time budget is spent."""

    def __init__(self, operation: str, seconds: float | None) -> None:
        if seconds is not None and (type(seconds) not in (int, float) or not 0 < seconds < float("inf")):
            raise ValueError("overall_timeout must be a finite positive number of seconds.")
        self._operation = operation
        self._end = None if seconds is None else monotonic() + seconds

    def check(self) -> None:
        if self._end is not None and monotonic() > self._end:
            raise TransportError(f"{self._operation} exceeded its overall time limit.")

    def wait(self, seconds: float) -> None:
        self.check()
        if self._end is not None and monotonic() + seconds > self._end:
            raise TransportError(f"{self._operation} exceeded its overall time limit.")
        sleep(seconds)


class _DeadlineReader:
    """Wrap an upload file object so each read checks the overall deadline."""

    def __init__(self, file: IO[bytes], deadline: _Deadline) -> None:
        self._file = file
        self._deadline = deadline

    def read(self, size: int = -1) -> bytes:
        self._deadline.check()
        return self._file.read(size)

    def __getattr__(self, name: str) -> object:
        return getattr(self._file, name)


def _deadline_chunks(chunks: Iterable[bytes], deadline: _Deadline) -> Iterator[bytes]:
    for chunk in chunks:
        deadline.check()
        yield chunk


def _status_error(operation: str, status_code: int) -> HttpResponseError:
    return _HTTP_ERRORS.get(status_code, HttpResponseError)(operation, status_code)


def _confirmed_status(error: httpx.HTTPStatusError, request: httpx.Request) -> int | None:
    try:
        if error.request is request and error.response.request is request:
            return error.response.status_code
    except RuntimeError:
        # A hook can raise a status error without a request on its response.
        pass
    return None


class _Credential(Protocol):
    @property
    def granted_scopes(self) -> frozenset[str] | None: ...

    def _get_token(self, *, endpoint: str, scopes: frozenset[Scope]) -> str: ...


class RequestPipeline:
    """Apply shared scope, credential, and transport rules to an operation."""

    def __init__(
        self,
        *,
        endpoint: str,
        credential: _Credential,
        enforced_scopes: Iterable[Scope] | None,
        ca_bundle: str | PathLike[str] | None,
        pool_limits: ConnectionLimits | None,
        timeouts: NetworkTimeouts | None,
        retry_policy: RetryPolicy | None,
        transport: NomadTransport | None,
        http_client: _HTTPClient | None,
    ) -> None:
        self._endpoint = normalize_endpoint(endpoint)
        self._credential = credential
        scopes = None if enforced_scopes is None else tuple(enforced_scopes)
        if scopes is not None and any(not isinstance(scope, Scope) for scope in scopes):
            raise TypeError("enforced_scopes must contain Scope members.")
        self.enforced_scopes = None if scopes is None else frozenset(scopes)
        self._closed = False
        self._transport = transport
        if retry_policy is not None and not isinstance(retry_policy, RetryPolicy):
            raise TypeError("retry_policy must be a RetryPolicy instance.")
        self._retry = RetryPolicy() if retry_policy is None else retry_policy
        self._owns_http = http_client is None
        if http_client is not None:
            if not isinstance(http_client, _HTTPClient):
                raise TypeError("http_client must be a synchronous httpx.Client.")
            if any(option is not None for option in (transport, ca_bundle, pool_limits, timeouts)):
                raise ValueError("http_client supplies transport, CA trust, pool limits, and timeouts.")
            if http_client.is_closed:
                raise ValueError("http_client is closed.")
            self._http = http_client
            return

        if timeouts is not None and not isinstance(timeouts, NetworkTimeouts):
            raise TypeError("timeouts must be a NetworkTimeouts instance.")
        if transport is not None:
            if not isinstance(transport, NomadTransport):
                raise TypeError("transport must be a NomadTransport instance.")
            if ca_bundle is not None or pool_limits is not None:
                raise ValueError("Configure CA trust and pool limits on transport.")
            if transport.is_closed:
                raise ValueError("transport is closed.")
        timeouts = NetworkTimeouts() if timeouts is None else timeouts
        network = (
            {"transport": _BorrowedTransport(transport)}
            if transport is not None
            else {"verify": _tls(ca_bundle), "limits": _httpx_limits(pool_limits)}
        )
        self._http = httpx.Client(
            timeout=httpx.Timeout(
                connect=timeouts.connect, pool=timeouts.pool, read=timeouts.read, write=timeouts.write,
            ),
            follow_redirects=False,
            trust_env=False,
            **network,
        )

    @property
    def endpoint(self) -> str:
        return self._endpoint

    @property
    def is_closed(self) -> bool:
        return self._closed or self._http.is_closed

    def check_operation(self, operation: Operation) -> None:
        """Check client state, the enforced policy, and known token grants before an operation."""
        if self.is_closed:
            raise RuntimeError("The NOMAD client is closed.")
        if self._transport is not None and self._transport.is_closed:
            raise RuntimeError("The NOMAD transport is closed.")
        info = operation.info
        if self.enforced_scopes is not None:
            missing = info.required_scopes - self.enforced_scopes
            if missing:
                raise ScopeNotAllowedError(info.name, missing)
        granted = self._credential.granted_scopes
        if granted is not None:
            missing = frozenset(scope for scope in info.required_scopes if scope.value not in granted)
            if missing:
                raise ScopeNotGrantedError(info.name, missing)

    def send(
        self,
        operation: Operation,
        *,
        path_parameters: Mapping[str, str] | None = None,
        query: httpx.QueryParams | None = None,
        json_body: dict[str, object] | None = None,
        files: UploadFiles | None = None,
        content: Iterable[bytes] | None = None,
        overall_timeout: float | None = None,
        max_response_bytes: int = _MAX_RESPONSE_BYTES,
    ) -> object:
        """Send an operation and return its bounded JSON response.

        ``files`` (multipart) or ``content`` (a byte stream) upload request data
        without loading it into memory. ``overall_timeout`` bounds the whole
        exchange in addition to the per-phase network timeouts.
        ``max_response_bytes`` caps the JSON reply (256 KiB unless raised, e.g.
        for archive data).
        """
        if sum(value is not None for value in (json_body, files, content)) > 1:
            raise ValueError("Send JSON, multipart files, or a content stream, not several.")
        if type(max_response_bytes) is not int or max_response_bytes < 1:
            raise ValueError("max_response_bytes must be a positive integer.")
        deadline = _Deadline(operation.info.name, overall_timeout)
        body: dict[str, object] = {"json": json_body}
        if files is not None:
            body = {"files": [(field, (name, _DeadlineReader(file, deadline), kind))
                              for field, (name, file, kind) in files]}
        elif content is not None:
            body = {"content": _deadline_chunks(content, deadline)}
        def read(response: httpx.Response, name: str) -> bytes:
            return self._read_bounded(response, name, max_response_bytes, deadline)

        content_bytes = self._call(
            operation, path_parameters, query, body, read, deadline,
            accept="application/json", replayable=lambda: True,
        )
        if content_bytes is None:
            return None
        try:
            return json.loads(content_bytes)
        except (ValueError, RecursionError):
            pass
        raise InvalidResponseError(f"{operation.info.name} returned invalid JSON.")

    def stream(
        self,
        operation: Operation,
        *,
        sink: Callable[[bytes], None],
        path_parameters: Mapping[str, str] | None = None,
        query: httpx.QueryParams | None = None,
        json_body: dict[str, object] | None = None,
        max_bytes: int | None = None,
        overall_timeout: float | None = None,
    ) -> int:
        """Stream a response body to ``sink`` in chunks and return the byte count.

        Memory stays bounded by the chunk size. ``max_bytes`` caps the body and
        ``overall_timeout`` caps the transfer duration. The read timeout still
        bounds inactivity between chunks.
        """
        if max_bytes is not None and (type(max_bytes) is not int or max_bytes < 0):
            raise ValueError("max_bytes must be a nonnegative integer.")
        deadline = _Deadline(operation.info.name, overall_timeout)
        delivered = 0

        def consume(response: httpx.Response, name: str) -> int:
            nonlocal delivered
            total = 0
            for chunk in response.iter_bytes(chunk_size=_CHUNK):
                deadline.check()
                total += len(chunk)
                if max_bytes is not None and total > max_bytes:
                    raise InvalidResponseError(f"{name} download exceeded the {max_bytes}-byte limit.")
                sink(chunk)
                delivered += len(chunk)
            return total

        return self._call(
            operation, path_parameters, query, {"json": json_body}, consume, deadline,
            accept="application/octet-stream", replayable=lambda: delivered == 0,
        ) or 0

    def _read_bounded(
        self,
        response: httpx.Response,
        name: str,
        limit: int = _MAX_RESPONSE_BYTES,
        deadline: _Deadline | None = None,
    ) -> bytes:
        content = bytearray()
        for chunk in response.iter_bytes(chunk_size=_CHUNK):
            if deadline is not None:
                deadline.check()
            if len(content) + len(chunk) > limit:
                raise InvalidResponseError(f"{name} response exceeded the size limit.")
            content.extend(chunk)
        return bytes(content)

    def _call(
        self,
        operation: Operation,
        path_parameters: Mapping[str, str] | None,
        query: httpx.QueryParams | None,
        body: dict[str, object],
        consume: Callable[[httpx.Response, str], object],
        deadline: _Deadline,
        *,
        accept: str,
        replayable: Callable[[], bool],
    ) -> object:
        self.check_operation(operation)
        info = operation.info
        token = self._credential._get_token(endpoint=self._endpoint, scopes=info.required_scopes)
        path = operation.path
        if path_parameters:
            path = path.format(**{
                key: quote(value, safe="/" if key in operation.file_path_parameters else "")
                for key, value in path_parameters.items()
            })
        attempts = self._retry.max_attempts if operation.can_retry else 1
        failure: TransportError | None = None
        for attempt in range(1, attempts + 1):
            deadline.check()
            try:
                with closing(self._send_request(operation, token, path, query, body, accept)) as response:
                    status = response.status_code
                    if status != operation.success_status:
                        if attempt < attempts and status in self._retry.status_codes and replayable():
                            delay = self._retry_delay(attempt, response.headers.get("Retry-After"))
                        else:
                            raise _status_error(info.name, status)
                    else:
                        if operation.success_status == 204:
                            return None
                        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                            raise InvalidResponseError(f"{info.name} returned an unsupported content encoding.")
                        return consume(response, info.name)
            except httpx.TransportError as error:
                failure = TransportError(
                    f"{info.name} could not reach NOMAD or exceeded a network timeout."
                )
                if self._owns_http and isinstance(error, httpx.PoolTimeout):
                    failure = PoolTimeoutError(
                        f"{info.name} timed out waiting for a connection before sending the request."
                    )
                if isinstance(failure, PoolTimeoutError) or attempt >= attempts or not replayable():
                    break
                delay = self._retry_delay(attempt, None)
            deadline.wait(delay)
        if failure is not None:
            raise failure from None
        raise AssertionError("retry loop ended without a result")

    def _retry_delay(self, attempt: int, retry_after: str | None) -> float:
        delay: float | None = None
        if retry_after:
            try:
                delay = max(0.0, float(retry_after))
            except ValueError:
                try:
                    then = parsedate_to_datetime(retry_after)
                    if then.tzinfo is None:
                        then = then.replace(tzinfo=timezone.utc)
                    delay = max(0.0, (then - datetime.now(timezone.utc)).total_seconds())
                except (TypeError, ValueError, OverflowError):
                    delay = None
        if delay is not None:
            return min(delay, self._retry.retry_after_limit)
        base = min(self._retry.backoff_factor * (2 ** (attempt - 1)), self._retry.max_backoff)
        return min(self._retry.max_backoff, base + uniform(0.0, self._retry.jitter))

    def _send_request(
        self,
        operation: Operation,
        token: str,
        path: str,
        query: httpx.QueryParams | None,
        body: dict[str, object],
        accept: str,
    ) -> httpx.Response:
        url = httpx.URL(self._endpoint + path)
        request = None
        status_code = None
        try:
            # Borrow the HTTP session without merging service-specific request defaults.
            build_request = self._http.build_request if self._owns_http else httpx.Request
            request = build_request(
                operation.method,
                url,
                params=query,
                **body,
                headers={
                    "Host": url.netloc.decode("ascii"),
                    **({"Authorization": f"Bearer {token}"} if token else {}),   # none for AnonymousCredential
                    "Accept": accept,
                    "Accept-Encoding": "identity",
                },
            )
            return self._http.send(request, stream=True, auth=None, follow_redirects=False)
        except Exception as error:
            if self._owns_http:
                raise
            if request is not None and isinstance(error, httpx.HTTPStatusError):
                status_code = _confirmed_status(error, request)
                if status_code is not None:
                    return error.response
            if isinstance(error, httpx.TransportError):
                try:
                    retryable_transport_failure = error.request is request
                except RuntimeError:
                    retryable_transport_failure = False
                if retryable_transport_failure:
                    # Safe reads use the pipeline's normal bounded retry policy.
                    # A response-hook failure has no trustworthy pre-response
                    # classification and remains an uncertain outcome below.
                    raise
        # A borrowed hook can fail even after NOMAD accepted the request.
        raise TransportError(
            f"{operation.info.name} failed in the borrowed HTTP client. "
            "The request may have reached NOMAD."
        )

    def close(self) -> None:
        """Close the SDK session while leaving caller-owned resources open."""
        if not self._closed:
            self._closed = True
            if self._owns_http:
                self._http.close()
