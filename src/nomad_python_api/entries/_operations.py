"""REST-aligned operations for NOMAD entries (``/entries``)."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from os import PathLike
from pathlib import Path
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError

from .._core._files import write_file
from .._core._lists import BodyPagedList
from .._core._operation import Operation, OperationInfo
from .._core._paths import upload_path
from .._core._pipeline import RequestPipeline
from .._scopes import Scope
from ..exceptions import (
    DataWriteOutcomeUnknownError, EntryNotFoundError, EntryRequestError, HttpResponseError,
    InvalidResponseError, PoolTimeoutError, TransportError,
)
from ..identity._directory_support import json_extension
from ..raw._operations import _query, _range_query
from ._models import (
    EntryArchive, EntryArchivePage, EntryEditResult, EntryMetadataResult, EntryQueryPage, EntryRawFiles,
    EntryRawFilesPage,
)

_ID = re.compile(r"[A-Za-z0-9_-]+")
_OWNERS = {"public", "visible", "shared", "user", "staging", "all", "admin"}
_R, _W = frozenset({Scope.ENTRIES_READ}), frozenset({Scope.ENTRIES_WRITE})
_ONE = "/entries/{entry_id}"
ARCHIVE_RESPONSE_LIMIT = 32 * 1024 * 1024


def _op(name: str, text: str, scopes: frozenset[Scope], method: str, path: str) -> Operation:
    return Operation(OperationInfo(f"entries.{name}", text, scopes), method, path,
                     file_path_parameters=frozenset({"path"}) if "{path}" in path else frozenset())


_OPS = {op.info.name.split(".", 1)[1]: op for op in (
    _op("query", "Search entries and return their metadata.", _R, "POST", "/entries/query"),
    _op("get", "Get one entry's metadata.", _R, "GET", _ONE),
    _op("edit", "Edit the user metadata of entries.", _W, "POST", "/entries/edit"),
    _op("get_archive", "Get the required part of one entry's archive.", _R, "POST", _ONE + "/archive/query"),
    _op("query_archives", "Search entries and return the required part of their archives.", _R, "POST",
        "/entries/archive/query"),
    _op("download_archive", "Download one entry's full archive as JSON.", _R, "GET", _ONE + "/archive/download"),
    _op("download_archives", "Search entries and download their archives as zip.", _R, "POST",
        "/entries/archive/download/query"),
    _op("get_raw_files", "List one entry's raw files.", _R, "GET", _ONE + "/rawdir"),
    _op("query_raw_files", "Search entries and list their raw files.", _R, "POST", "/entries/rawdir/query"),
    _op("download_raw", "Download one entry's raw files as zip.", _R, "GET", _ONE + "/raw"),
    _op("download_raw_file", "Download one raw file of an entry.", _R, "GET", _ONE + "/raw/{path}"),
    _op("download_raw_query", "Search entries and download their raw files as zip.", _R, "POST",
        "/entries/raw/query"),
)}


def entry_id(target: object) -> str:
    """Return a validated entry ID from a string or an object with ``entry_id``."""
    value = getattr(target, "entry_id", target)
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError("Supply a valid entry ID.")
    return value


def _owner(value: str | None) -> str | None:
    if value is not None and value not in _OWNERS:
        raise ValueError(f"owner must be one of {', '.join(sorted(_OWNERS))}.")
    return value


def _search_body(owner: str | None, query: Mapping[str, Any] | None, **parts: Any) -> dict[str, Any]:
    body = {"owner": _owner(owner), "query": dict(query) if query is not None else None, **parts}
    return {key: value for key, value in body.items() if value is not None}


def _required(required: Mapping[str, Any] | str) -> Mapping[str, Any] | str:
    if not isinstance(required, (Mapping, str)) or (isinstance(required, str) and required != "*"):
        raise ValueError("required must select archive sections, e.g. {'results': '*'}, or be '*' for all.")
    return dict(required) if isinstance(required, Mapping) else required


class EntryOperations:
    """Typed calls that mirror NOMAD's ``/entries`` REST operations one to one.

    ``owner`` follows NOMAD: when omitted, NOMAD searches **public** data only.
    Pass ``owner="visible"`` to include your own unpublished entries.
    """

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> OperationInfo:
        return _OPS[name].info

    # ── metadata ────────────────────────────────────────────────────────────
    def query(self, *, owner: str | None = None, query: Mapping[str, Any] | None = None,
              pagination: Mapping[str, Any] | None = None, required: Mapping[str, Any] | None = None,
              aggregations: Mapping[str, Any] | None = None) -> EntryQueryPage:
        """``POST /entries/query``: one page of matching entries' metadata."""
        body = _search_body(owner, query, pagination=_dict(pagination), required=_dict(required),
                            aggregations=_dict(aggregations))
        return self._read(_OPS["query"], EntryQueryPage, body=body)

    def iter_query(self, *, owner: str | None = None, query: Mapping[str, Any] | None = None,
                   required: Mapping[str, Any] | None = None, page_size: int | None = None,
                   order_by: str | None = None, order: str | None = None,
                   limit: int | None = None) -> BodyPagedList[dict[str, Any]]:
        """Lazily iterate all matching entries' metadata, page by page."""
        pagination = {k: v for k, v in {"page_size": page_size, "order_by": order_by, "order": order}.items()
                      if v is not None}
        body = _search_body(owner, query, required=_dict(required), pagination=pagination or None)
        return BodyPagedList(lambda b: self._read(_OPS["query"], EntryQueryPage, body=b), body,
                             operation="entries.query", limit=limit)

    def get(self, entry: str, *, include: Sequence[str] | None = None,
            exclude: Sequence[str] | None = None) -> EntryMetadataResult:
        """``GET /entries/{entry_id}``: one entry's metadata."""
        query = _query(include=list(include) if include else None, exclude=list(exclude) if exclude else None)
        return self._read(_OPS["get"], EntryMetadataResult, path={"entry_id": entry_id(entry)}, query=query)

    def edit(self, *, metadata: Mapping[str, Any], owner: str | None = None,
             query: Mapping[str, Any] | None = None, entries: Sequence[str] | None = None,
             entries_key: str | None = None, verify_only: bool = False,
             extra_json: Mapping[str, Any] | None = None) -> EntryEditResult:
        """``POST /entries/edit``: change entry-level user metadata (comment, references, datasets…)."""
        if query is None and entries is None:
            raise ValueError("Select entries with query= or entries=.")
        body = json_extension(extra_json, {"metadata", "owner", "query", "entries", "entries_key", "verify_only"})
        body.update(_search_body(owner, query, metadata=dict(metadata),
                                 entries=list(entries) if entries is not None else None,
                                 entries_key=entries_key))
        body["verify_only"] = bool(verify_only)
        return self._write(_OPS["edit"], body)

    # ── archives ────────────────────────────────────────────────────────────
    def get_archive(self, entry: str, *, required: Mapping[str, Any] | str,
                    max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> EntryArchive:
        """``POST /entries/{entry_id}/archive/query``: the ``required`` part of one archive.

        ``required`` has no default: NOMAD's default is the whole archive, which can be
        large. Pass ``"*"`` deliberately to request everything.
        """
        data = self._read(_OPS["get_archive"], None, path={"entry_id": entry_id(entry)},
                          body={"required": _required(required)}, max_response_bytes=max_response_bytes)
        return _parse(EntryArchive, data.get("data") if isinstance(data, dict) else None, "entries.get_archive")

    def query_archives(self, *, required: Mapping[str, Any] | str, owner: str | None = None,
                       query: Mapping[str, Any] | None = None, pagination: Mapping[str, Any] | None = None,
                       max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> EntryArchivePage:
        """``POST /entries/archive/query``: one page of the matching entries' archive parts."""
        body = _search_body(owner, query, required=_required(required), pagination=_dict(pagination))
        return self._read(_OPS["query_archives"], EntryArchivePage, body=body, max_response_bytes=max_response_bytes)

    def iter_archives(self, *, required: Mapping[str, Any] | str, owner: str | None = None,
                      query: Mapping[str, Any] | None = None, page_size: int | None = None,
                      limit: int | None = None,
                      max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> BodyPagedList[EntryArchive]:
        """Lazily iterate the matching entries' archive parts, one page per request."""
        body = _search_body(owner, query, required=_required(required),
                            pagination={"page_size": page_size} if page_size is not None else None)
        return BodyPagedList(lambda b: self._read(_OPS["query_archives"], EntryArchivePage, body=b,
                                                  max_response_bytes=max_response_bytes),
                             body, operation="entries.query_archives", limit=limit)

    def download_archive(self, entry: str, *, destination: str | PathLike[str], replace_existing: bool = False,
                         max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``GET /entries/{entry_id}/archive/download``: the full archive as a JSON file."""
        return self._to_file("download_archive", {"entry_id": entry_id(entry)}, None, None, destination,
                             replace_existing, max_bytes, overall_timeout)

    def download_archives(self, *, destination: str | PathLike[str], owner: str | None = None,
                          query: Mapping[str, Any] | None = None, required: Mapping[str, Any] | str | None = None,
                          files: Mapping[str, Any] | None = None, replace_existing: bool = False,
                          max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``POST /entries/archive/download/query``: matching entries' archives as one zip (not paged)."""
        body = _search_body(owner, query, required=_required(required) if required is not None else None,
                            files=_dict(files))
        return self._to_file("download_archives", None, None, body, destination, replace_existing, max_bytes,
                             overall_timeout)

    # ── raw files of entries ────────────────────────────────────────────────
    def get_raw_files(self, entry: str) -> EntryRawFiles:
        """``GET /entries/{entry_id}/rawdir``: the mainfile and auxiliary files of one entry."""
        data = self._read(_OPS["get_raw_files"], None, path={"entry_id": entry_id(entry)})
        return _parse(EntryRawFiles, data.get("data") if isinstance(data, dict) else None, "entries.get_raw_files")

    def iter_raw_files(self, *, owner: str | None = None, query: Mapping[str, Any] | None = None,
                       page_size: int | None = None, limit: int | None = None) -> BodyPagedList[EntryRawFiles]:
        """Lazily iterate the raw-file lists of matching entries (``POST /entries/rawdir/query``)."""
        body = _search_body(owner, query, pagination={"page_size": page_size} if page_size is not None else None)
        return BodyPagedList(lambda b: self._read(_OPS["query_raw_files"], EntryRawFilesPage, body=b),
                             body, operation="entries.query_raw_files", limit=limit)

    def download_raw(self, entry: str, *, destination: str | PathLike[str], compress: bool | None = None,
                     glob_pattern: str | None = None, re_pattern: str | None = None,
                     include_files: Sequence[str] | None = None, replace_existing: bool = False,
                     max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``GET /entries/{entry_id}/raw``: one entry's raw files as a zip."""
        query = _query(compress=compress, glob_pattern=glob_pattern, re_pattern=re_pattern,
                       include_files=list(include_files) if include_files is not None else None)
        return self._to_file("download_raw", {"entry_id": entry_id(entry)}, query, None, destination,
                             replace_existing, max_bytes, overall_timeout)

    def download_raw_file(self, entry: str, path: str | Sequence[str], *, destination: str | PathLike[str],
                          offset: int | None = None, length: int | None = None, decompress: bool | None = None,
                          replace_existing: bool = False, max_bytes: int | None = None,
                          overall_timeout: float | None = None) -> Path:
        """``GET /entries/{entry_id}/raw/{path}``: one raw file of an entry (path relative to the mainfile's folder)."""
        params = {"entry_id": entry_id(entry), "path": upload_path(path)}
        return self._to_file("download_raw_file", params, _range_query(offset, length, decompress), None,
                             destination, replace_existing, max_bytes, overall_timeout)

    def download_raw_query(self, *, destination: str | PathLike[str], owner: str | None = None,
                           query: Mapping[str, Any] | None = None, files: Mapping[str, Any] | None = None,
                           replace_existing: bool = False, max_bytes: int | None = None,
                           overall_timeout: float | None = None) -> Path:
        """``POST /entries/raw/query``: matching entries' raw files as one zip."""
        body = _search_body(owner, query, files=_dict(files))
        return self._to_file("download_raw_query", None, None, body, destination, replace_existing, max_bytes,
                             overall_timeout)

    # ── shared request handling ─────────────────────────────────────────────
    def _read(self, operation: Operation, model: type[BaseModel] | None, *, path: Mapping[str, str] | None = None,
              query: httpx.QueryParams | None = None, body: dict[str, Any] | None = None,
              max_response_bytes: int | None = None) -> Any:
        options = {"max_response_bytes": max_response_bytes} if max_response_bytes is not None else {}
        failure: Exception
        try:
            data = self._pipeline.send(operation, path_parameters=path, query=query, json_body=body, **options)
        except HttpResponseError as error:
            if error.status_code == 404 and path is not None:
                failure = EntryNotFoundError(error.operation, 404)
            elif error.status_code in (400, 422):
                failure = EntryRequestError(error.operation, error.status_code)
            else:
                raise
        else:
            return data if model is None else _parse(model, data, operation.info.name)
        raise failure

    def _write(self, operation: Operation, body: dict[str, Any]) -> EntryEditResult:
        failure: Exception
        try:
            data = self._pipeline.send(operation, json_body=body)
        except PoolTimeoutError:
            raise
        except (TransportError, InvalidResponseError):
            failure = DataWriteOutcomeUnknownError(operation.info.name)
        except HttpResponseError as error:
            if error.status_code in (400, 404, 422):
                failure = EntryRequestError(error.operation, error.status_code)
            elif error.status_code >= 500:
                failure = DataWriteOutcomeUnknownError(operation.info.name, error.status_code)
            else:
                raise
        else:
            try:
                return EntryEditResult.model_validate(data)
            except ValidationError:
                failure = DataWriteOutcomeUnknownError(operation.info.name, operation.success_status)
        raise failure

    def _to_file(self, name: str, path: Mapping[str, str] | None, query: httpx.QueryParams | None,
                 body: dict[str, Any] | None, destination: str | PathLike[str], replace_existing: bool,
                 max_bytes: int | None, overall_timeout: float | None) -> Path:
        def stream(write: Callable[[bytes], object]) -> int:
            try:
                return self._pipeline.stream(_OPS[name], sink=write, path_parameters=path, query=query,
                                             json_body=body, max_bytes=max_bytes, overall_timeout=overall_timeout)
            except HttpResponseError as error:
                if error.status_code != 404 or path is None:
                    raise
                failure = EntryNotFoundError(error.operation, 404)
            raise failure

        saved, _ = write_file(destination, stream, replace_existing=replace_existing)
        return saved


def _dict(value: Mapping[str, Any] | None) -> dict[str, Any] | None:
    return dict(value) if value is not None else None


def _parse(model: type[BaseModel], data: object, operation: str) -> Any:
    try:
        return model.model_validate(data)
    except ValidationError:
        pass
    raise InvalidResponseError(f"{operation} returned an invalid response.")
