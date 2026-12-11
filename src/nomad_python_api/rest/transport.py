"""Send the generated client's requests through the SDK's request pipeline.

``PipelineTransport`` is an httpx transport. The generated functions build a request; this
transport finds NOMAD's route for it, and the pipeline sends it with the client's credential,
scope policy, retry rules (reads only), timeouts, and response-size limits. Failures raise the
SDK's typed errors, so a generated call never returns an error model.
"""

from __future__ import annotations

import dataclasses
import json
import re
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from functools import cache
from typing import Any

import httpx

from .._core.http import Operation, RequestPipeline
from ..exceptions import ScopeNotAllowedError
from . import overrides
from .routes import operation, routes

# Options of the current ``client.rest`` call: sink, files, content, limits; the transport
# writes "delivered" (streamed byte count) and "sent" (a reply arrived) back into it.
_CALL: ContextVar[dict[str, Any] | None] = ContextVar("nomad_rest_call", default=None)


@contextmanager
def call_options(**options: Any) -> Iterator[dict[str, Any]]:
    """Options for the generated calls made inside the block (one ``client.rest`` call)."""
    token = _CALL.set(options)
    try:
        yield options
    finally:
        _CALL.reset(token)


@cache
def _patterns() -> dict[str, list[tuple[re.Pattern[str], str]]]:
    """Per method, a path regex per route; routes with fewer parameters are tried first."""
    table: dict[str, list[tuple[int, re.Pattern[str], str]]] = {}
    for key, route in routes().items():
        files = set(route.get("file_path_params", ())) | overrides.FILE_PATH_PARAMS.get(key, frozenset())
        parts = re.split(r"(\{\w+\})", route["path"])
        regex = "".join(
            (f"(?P<{p[1:-1]}>.+)" if p[1:-1] in files else f"(?P<{p[1:-1]}>[^/]+)") if p.startswith("{")
            else re.escape(p) for p in parts)
        table.setdefault(route["method"], []).append((len(parts), re.compile(regex + "/?"), key))
    return {method: [(rx, key) for _, rx, key in sorted(items, key=lambda i: i[0])] for method, items in table.items()}


def match(method: str, path: str) -> tuple[str, str]:
    """``(route key, path to send)`` for a generated request's method and encoded path.

    The generated client percent-encodes every path parameter; file-path parameters get their
    ``/`` back, as NOMAD's ``{name:path}`` routes and the SDK's own operations send them.
    """
    for regex, key in _patterns().get(method, ()):
        found = regex.fullmatch(path)
        if found:
            files = set(routes()[key].get("file_path_params", ())) | overrides.FILE_PATH_PARAMS.get(key, frozenset())
            values = {name: value.replace("%2F", "/").replace("%2f", "/") if name in files else value
                      for name, value in found.groupdict().items()}
            return key, routes()[key]["path"].format(**values)
    raise ValueError(f"No NOMAD route matches {method} {path}.")


class PipelineTransport(httpx.BaseTransport):
    """httpx transport that sends each request as its NOMAD route's pipeline ``Operation``."""

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline
        self._prefix = httpx.URL(pipeline.endpoint).raw_path.decode("ascii").rstrip("/")

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        options = _CALL.get()
        if options is None:                 # a generated function called directly
            options = {}
        raw = request.url.raw_path.decode("ascii").split("?", 1)[0]
        key, path = match(request.method, raw[len(self._prefix):] if raw.startswith(self._prefix) else raw)
        op = operation(key)
        if not op.info.required_scopes and self._pipeline.enforced_scopes is not None:
            raise ScopeNotAllowedError(key, frozenset())          # NOMAD declares no scope: fail closed
        op = dataclasses.replace(op, path=path, file_path_parameters=frozenset())   # already encoded
        query = httpx.QueryParams(request.url.query.decode("ascii")) or None
        timeout = options.get("overall_timeout")
        if routes()[key]["binary"]:
            return self._stream(op, request, query, options, timeout)
        send = self._body(request, options)
        limit = options.get("max_response_bytes") or overrides.response_limit(key, op.method, routes()[key]["path"])
        data = self._pipeline.send(op, query=query, overall_timeout=timeout, max_response_bytes=limit, **send)
        options["sent"] = True
        if data is None:
            return httpx.Response(op.success_status, request=request)
        return httpx.Response(op.success_status, json=data, request=request)

    def _stream(self, op: Operation, request: httpx.Request, query: httpx.QueryParams | None,
                options: dict[str, Any], timeout: float | None) -> httpx.Response:
        sink, buffer = options.get("sink"), bytearray()
        body = self._body(request, options).get("json_body")
        options["delivered"] = self._pipeline.stream(
            op, sink=sink or buffer.extend, query=query, json_body=body, overall_timeout=timeout,
            max_bytes=options.get("max_response_bytes") or (None if sink else overrides.DEFAULT_LIST_LIMIT))
        options["sent"] = True
        return httpx.Response(op.success_status, content=bytes(buffer), request=request)

    @staticmethod
    def _body(request: httpx.Request, options: dict[str, Any]) -> dict[str, Any]:
        if options.get("files") is not None:
            return {"files": options["files"]}
        if options.get("content") is not None:
            return {"content": options["content"]}
        data = request.read()
        if not data:
            return {}
        kind = request.headers.get("Content-Type", "")
        if kind.startswith("application/json"):
            return {"json_body": json.loads(data)}                # replayable for retry-safe POSTs
        return {"content": [data], "content_type": kind}


class PipelineHTTPClient:
    """The part of ``httpx.Client`` the generated functions use (``request``), sent through the pipeline.

    It owns no connections: the pipeline's HTTP session does the I/O.
    """

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._transport = PipelineTransport(pipeline)
        self._base = pipeline.endpoint.rstrip("/")

    def request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        return self._transport.handle_request(httpx.Request(method.upper(), self._base + url, **kwargs))

    def close(self) -> None:
        """Nothing to close; the NOMAD client owns the connections."""

    def __enter__(self) -> PipelineHTTPClient:
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()


__all__ = ["PipelineHTTPClient", "PipelineTransport", "call_options", "match"]
