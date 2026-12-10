"""``client.rest``: one callable per NOMAD route, built from the generated manifest.

``client.rest.datasets.get_dataset("DS1")`` sends ``GET /datasets/DS1`` through the client's
request pipeline (credential, scope checks, retries for reads only, limits, timeouts) and returns
NOMAD's ``DatasetResponse`` model. Names are NOMAD's router module and function names.
"""

from __future__ import annotations

import enum
import json
from collections.abc import Callable, Iterator, Mapping
from datetime import date, datetime
from functools import cache
from pathlib import Path
from typing import Any

import httpx
from pydantic import BaseModel, TypeAdapter, ValidationError

from .._core.http import Operation, OperationInfo
from .._core.http import RequestPipeline, UploadFiles
from .._scopes import Scope
from ..exceptions import (
    DataWriteOutcomeUnknownError, HttpResponseError, InvalidResponseError, PoolTimeoutError,
    ScopeNotAllowedError, TransportError,
)
from . import overrides
from .models import parse, python_type

_MANIFEST = Path(__file__).with_name("_generated") / "manifest.json"
_CALL_OPTIONS = {"body", "files", "content", "sink", "validate", "max_response_bytes", "overall_timeout"}


@cache
def manifest() -> dict[str, Any]:
    """The generated route manifest (read once; no NOMAD import)."""
    data: dict[str, Any] = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    return data


@cache
def routes() -> dict[str, dict[str, Any]]:
    """Every route by ``"<group>.<name>"``."""
    return {f"{r['group']}.{r['name']}": r for r in manifest()["routes"]}


@cache
def operation(key: str, name: str | None = None, description: str | None = None,
              extra_scopes: frozenset[Scope] = frozenset()) -> Operation:
    """The pipeline ``Operation`` for a route: method, path, status and scopes from NOMAD.

    ``name`` and ``description`` label it for the SDK feature that uses it (``"datasets.get"``);
    ``extra_scopes`` are scopes the SDK asks for beyond NOMAD's declaration.
    """
    route = routes()[key]
    scopes = frozenset(Scope(s) for s in route["scopes"] or ()) | extra_scopes
    files = frozenset(route.get("file_path_params", ())) | overrides.FILE_PATH_PARAMS.get(key, frozenset())
    info = OperationInfo(name or key, description or route["summary"], scopes)
    return Operation(info, route["method"], route["path"],
                     success_status=route["status"], retryable=True if key in overrides.RETRY_SAFE else None,
                     file_path_parameters=files)


def _query_value(value: object) -> str:
    if isinstance(value, enum.Enum):
        value = value.value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return str(value)


def _json(value: object) -> object:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", by_alias=True, exclude_unset=True)
    return value


class RestOperation:
    """One NOMAD route as a callable; see ``describe()`` for its parameters."""

    def __init__(self, pipeline: RequestPipeline, key: str) -> None:
        self._pipeline, self.key = pipeline, key
        self.route = routes()[key]

    def __repr__(self) -> str:
        return f"<{self.key}: {self.route['method']} {self.route['path']}>"

    def describe(self) -> str:
        r = self.route
        names = lambda ps: ", ".join(p["name"] + ("" if p.get("required") else "?") for p in ps)  # noqa: E731
        body = r["body"] or {}
        lines = [f"{self.key}: {r['method']} {r['path']}", f"  {r['summary']}",
                 f"  scopes: {', '.join(r['scopes'] or ['(none)'])}" + ("; login required" if r["login"] else "")]
        if r["path_params"]:
            lines.append(f"  path: {names(r['path_params'])}")
        if r["query_params"]:
            lines.append(f"  query: {names(r['query_params'])}")
        if body:
            lines.append(f"  body: {body['kind']}" + (f" ({names(body['fields'])})" if "fields" in body else ""))
        lines.append(f"  returns: {r['response']['kind']}")
        return "\n".join(lines)

    def __call__(self, *args: object, **kwargs: Any) -> Any:
        r, options = self.route, {k: kwargs.pop(k) for k in list(kwargs) if k in _CALL_OPTIONS}
        path_names = [p["name"] for p in r["path_params"]]
        if len(args) > len(path_names):
            raise TypeError(f"{self.key} takes {len(path_names)} positional path parameters.")
        path = dict(zip(path_names, args))
        for name in path_names[len(args):]:
            if name not in kwargs:
                raise TypeError(f"{self.key} needs the path parameter {name!r}.")
            path[name] = kwargs.pop(name)
        body = r["body"] or {}
        fields = {p["name"]: p for p in r["query_params"]}
        form_fields = {p["name"]: p for p in body.get("fields", ()) if body.get("kind") == "json-fields"}
        unknown = set(kwargs) - set(fields) - set(form_fields)
        if unknown:
            allowed = sorted({*fields, *form_fields, *_CALL_OPTIONS})
            raise TypeError(f"{self.key} got unknown arguments {sorted(unknown)}; allowed: {allowed}.")
        query = httpx.QueryParams([
            (fields[k].get("alias", k), _query_value(item))
            for k, v in kwargs.items() if k in fields and v is not None
            for item in (v if isinstance(v, (list, tuple, set, frozenset)) else [v])])
        send: dict[str, Any] = {}
        if body.get("kind") == "json":
            if options.get("body") is not None:
                send["json_body"] = self._request_body(body["type"], options["body"], options.get("validate", True))
        elif body.get("kind") == "json-fields":
            send["json_body"] = {k: _json(v) for k, v in kwargs.items() if k in form_fields and v is not None}
        elif body.get("kind") == "multipart":         # files only; NOMAD's form-only routes are sign-in
            if options.get("files") is not None:
                send["files"] = list(options["files"])
            elif options.get("content") is not None:
                send["content"] = options["content"]
        elif any(options.get(k) is not None for k in ("body", "files", "content")):
            raise TypeError(f"{self.key} takes no request body.")
        return self._send(path, query, send, options)

    def _request_body(self, tree: object, value: object, validate: bool) -> object:
        if isinstance(value, BaseModel) or not validate:
            return _json(value)
        try:
            return _json(parse(tree, value))
        except ValidationError as error:
            raise ValueError(f"{self.key}: the request body does not match NOMAD's model "
                             f"({error.error_count()} problems; pass validate=False to send it as is).") from None

    def _send(self, path: dict[str, Any], query: httpx.QueryParams, send: dict[str, Any],
              options: dict[str, Any]) -> Any:
        op, r = operation(self.key), self.route
        if not op.info.required_scopes and self._pipeline.enforced_scopes is not None:
            raise ScopeNotAllowedError(self.key, frozenset())
        path_values = {k: str(v) for k, v in path.items()}
        timeout = options.get("overall_timeout")
        write = op.method != "GET"
        try:
            if r["response"]["kind"] == "binary":
                sink: Callable[[bytes], object] | None = options.get("sink")
                if sink is None:
                    raise TypeError(f"{self.key} streams binary data: pass sink=<callable taking bytes>.")
                return self._pipeline.stream(op, sink=sink, path_parameters=path_values, query=query or None,
                                             json_body=send.get("json_body"), overall_timeout=timeout,
                                             max_bytes=options.get("max_response_bytes"))
            limit = options.get("max_response_bytes") or overrides.response_limit(self.key, op.method, op.path)
            data = self._pipeline.send(op, path_parameters=path_values, query=query or None,
                                       overall_timeout=timeout, max_response_bytes=limit, **send)
        except PoolTimeoutError:
            raise
        except (TransportError, InvalidResponseError):
            if write:
                raise DataWriteOutcomeUnknownError(self.key) from None
            raise
        if r["response"]["kind"] != "model" or data is None:
            return data
        try:
            return parse(r["response"]["type"], data)
        except ValidationError:
            if write:
                raise DataWriteOutcomeUnknownError(self.key, op.success_status) from None
            raise InvalidResponseError(f"{self.key} returned a response that does not match NOMAD's model.") from None


class RestGroup:
    """The routes of one NOMAD router (``client.rest.datasets``)."""

    def __init__(self, pipeline: RequestPipeline, name: str) -> None:
        self._pipeline, self.name = pipeline, name
        self._names = sorted(r["name"] for r in manifest()["routes"] if r["group"] == name)

    def __getattr__(self, name: str) -> RestOperation:
        if name.startswith("_") or name not in self._names:
            raise AttributeError(f"NOMAD's {self.name!r} routes have no {name!r}; available: {self._names}.")
        operation = RestOperation(self._pipeline, f"{self.name}.{name}")
        setattr(self, name, operation)
        return operation

    def __dir__(self) -> list[str]:
        return [*super().__dir__(), *self._names]

    def __iter__(self) -> Iterator[RestOperation]:
        return (getattr(self, n) for n in self._names)

    def __repr__(self) -> str:
        return f"<client.rest.{self.name}: {', '.join(self._names)}>"


class RestClient:
    """Every NOMAD REST route, grouped by NOMAD's router modules (``client.rest.<group>.<name>``)."""

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline
        self.nomad_version: str = manifest()["nomad"]

    @staticmethod
    def group_names() -> list[str]:
        """NOMAD's router groups (``client.rest.<group>``)."""
        return sorted({r["group"] for r in manifest()["routes"]})

    def __getattr__(self, name: str) -> RestGroup:
        if name.startswith("_") or name not in self.group_names():
            raise AttributeError(f"NOMAD has no {name!r} routes; groups: {self.group_names()}.")
        group = RestGroup(self._pipeline, name)
        setattr(self, name, group)
        return group

    def __dir__(self) -> list[str]:
        return [*super().__dir__(), *self.group_names()]

    def __iter__(self) -> Iterator[RestOperation]:
        return (getattr(getattr(self, r["group"]), r["name"]) for r in manifest()["routes"])

    def find(self, text: str) -> list[RestOperation]:
        """Routes whose key, path or summary contains ``text`` (case-insensitive)."""
        text = text.lower()
        return [op for op in self if text in f"{op.key} {op.route['path']} {op.route['summary']}".lower()]

    def model(self, key: str) -> Any:
        """The (tolerant) NOMAD model a route returns, e.g. ``model("datasets.get_dataset")``."""
        response = routes()[key]["response"]
        return python_type(response["type"]) if response["kind"] == "model" else None




def call(pipeline: RequestPipeline, operation: Operation, *, path: Mapping[str, str] | None = None,
         query: httpx.QueryParams | None = None, json_body: dict[str, Any] | None = None,
         errors: Mapping[int, Callable[[str, int], Exception]] | None = None,
         unknown: Callable[..., Exception] = DataWriteOutcomeUnknownError, **send: Any) -> Any:
    """Send ``operation`` and return its JSON, translating failures the way every feature does.

    ``errors`` maps HTTP statuses to typed exceptions (built as ``cls(operation_name, status)``).
    With ``sink=``, the reply is streamed to it and the byte count is returned.
    For writes, a lost connection, an unreadable reply, a 5xx, or an unexpected 2xx raise
    ``unknown`` (``DataWriteOutcomeUnknownError``): the change may or may not have happened.
    """
    write = operation.method != "GET" and not operation.can_retry
    failure: Exception
    try:
        if "sink" in send:                  # binary reply streamed to the caller's sink
            return pipeline.stream(operation, path_parameters=path, query=query, json_body=json_body, **send)
        return pipeline.send(operation, path_parameters=path, query=query, json_body=json_body, **send)
    except PoolTimeoutError:
        raise
    except (TransportError, InvalidResponseError):
        if not write:
            raise
        failure = unknown(operation.info.name)
    except HttpResponseError as error:
        status, typed = error.status_code, (errors or {}).get(error.status_code)
        if typed is not None:
            failure = typed(error.operation, status)
        elif write and (status >= 500 or 200 <= status < 300):
            failure = unknown(operation.info.name, status)
        else:
            raise
    raise failure                           # outside the handler: the typed error chains nothing


def parsed(model: Any, data: object, operation: Operation,
           unknown: Callable[..., Exception] = DataWriteOutcomeUnknownError) -> Any:
    """``model.model_validate(data)``; a mismatch is an invalid reply, or an unknown outcome for writes."""
    try:
        return model.model_validate(data) if hasattr(model, "model_validate") else TypeAdapter(model).validate_python(data)
    except ValidationError:
        pass                    # raised below, outside the handler: no chained error carries the reply
    if operation.method != "GET" and not operation.can_retry:
        raise unknown(operation.info.name, operation.success_status)
    raise InvalidResponseError(f"{operation.info.name} returned an invalid response.")


__all__ = ["RestClient", "RestGroup", "RestOperation", "UploadFiles", "call", "manifest", "operation", "parsed", "routes"]
