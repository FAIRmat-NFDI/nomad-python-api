"""REST-aligned operations for NOMAD entries (``/entries``)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from os import PathLike
from pathlib import Path
from typing import Any

import re
from enum import Enum

import httpx
from pydantic import BaseModel, ConfigDict, ValidationError

from .._core._files import write_file
from .._core._ids import EntryLike, resource_id
from .._core._typed import archive_required, metadata_required, order_value, query_value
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

_OWNERS = {"public", "visible", "shared", "user", "staging", "all", "admin"}
_SYSTEM_PATH = re.compile(r"(?:run/-?\d+/system|results/material/topology)/-?\d+")
_STRUCTURE_LIMIT = 64 * 1024 * 1024
_R, _W = frozenset({Scope.ENTRIES_READ}), frozenset({Scope.ENTRIES_WRITE})
_ONE = "/entries/{entry_id}"
ARCHIVE_RESPONSE_LIMIT = 32 * 1024 * 1024


def _op(name: str, text: str, scopes: frozenset[Scope], method: str, path: str) -> Operation:
    safe_post = name in {
        "query", "get_archive", "query_archives", "query_raw_files", "download_archives",
        "download_raw_query",
    }
    return Operation(OperationInfo(f"entries.{name}", text, scopes), method, path,
                     retryable=True if safe_post else None,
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


_SPECIAL = {op.info.name.split(".", 1)[1]: op for op in (
    Operation(OperationInfo("entries.get_system", "Build a structure file from a system in an entry.",
                            frozenset({Scope.SYSTEMS_READ})), "GET", "/systems/{entry_id}"),
    Operation(OperationInfo("entries.get_suggestions", "Suggest values of search quantities for an input.",
                            frozenset({Scope.SUGGESTIONS_READ})), "POST", "/suggestions", retryable=True),
    Operation(OperationInfo("entries.search_quantities", "List the searchable quantities of an app.",
                            frozenset({Scope.APPS_READ})), "POST", "/apps/search-quantities", retryable=True),
)}
_OPS.update(_SPECIAL)


class StructureFormat(str, Enum):
    """File formats of ``GET /systems`` (NOMAD's ``FormatEnum``)."""

    CIF = "cif"
    XYZ = "xyz"     # extended XYZ: lattice vectors and periodic boundaries in the comment line
    PDB = "pdb"


class WrapMode(str, Enum):
    """How ``GET /systems`` places atoms (NOMAD's ``WrapModeEnum``)."""

    ORIGINAL = "original"
    WRAP = "wrap"        # positions inside the cell
    UNWRAP = "unwrap"    # the structure not split by cell boundaries


class SearchQuantityInfo(BaseModel):
    """A searchable quantity of an app (NOMAD's ``SearchQuantity``)."""

    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)

    quantity: str
    description: str | None = None
    dtype: str | None = None
    unit: str | None = None
    shape: Any = None
    aliases: tuple[str, ...] | None = None
    aggregatable: bool = False
    dynamic: bool = False
    repeats: bool = False
    nested: bool = False


def system_path(path: Any) -> str:
    """``run/0/system/-1`` from a section path, an ``A`` path, or text with ``/`` or ``.``."""
    text = getattr(path, "path", path)
    if not isinstance(text, str):
        raise TypeError("Pass the system's path, such as 'run/0/system/-1' or A.run[0].system[-1].")
    text = re.sub(r"\[(-?\d+)\]", r"/\1", text).replace(".", "/").strip("/")
    if not _SYSTEM_PATH.fullmatch(text):
        raise ValueError(f"{text!r} is not a system: NOMAD builds structure files from run/<i>/system/<j> and "
                         "results/material/topology/<i>.")
    return text


def entry_id(target: object) -> str:
    """Return the validated entry ID of any accepted form (see ``_core._ids``)."""
    return resource_id(target, "entry_id")


def _owner(value: str | None) -> str | None:
    if value is not None and value not in _OWNERS:
        raise ValueError(f"owner must be one of {', '.join(sorted(_OWNERS))}.")
    return value


def _search_body(owner: str | None, query: Any, **parts: Any) -> dict[str, Any]:
    body = {"owner": _owner(owner), "query": query_value(query), **parts}
    return {key: value for key, value in body.items() if value is not None}


def _required(required: Any) -> Mapping[str, Any] | str:
    return archive_required(required)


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
    def query(self, *, owner: str | None = None, query: Any = None,
              pagination: Mapping[str, Any] | None = None, required: Any = None,
              aggregations: Mapping[str, Any] | None = None) -> EntryQueryPage:
        """``POST /entries/query``: one page of matching entries' metadata."""
        body = _search_body(owner, query, pagination=_dict(pagination), required=metadata_required(required),
                            aggregations=_dict(aggregations))
        return self._read(_OPS["query"], EntryQueryPage, body=body)

    def iter_query(self, *, owner: str | None = None, query: Any = None,
                   required: Any = None, page_size: int | None = None,
                   order_by: Any = None, order: str | None = None,
                   limit: int | None = None) -> BodyPagedList[dict[str, Any]]:
        """Lazily iterate all matching entries' metadata, page by page."""
        pagination = {k: v for k, v in {"page_size": page_size, "order_by": order_value(order_by),
                                        "order": order}.items()
                      if v is not None}
        body = _search_body(owner, query, required=metadata_required(required), pagination=pagination or None)
        return BodyPagedList(lambda b: self._read(_OPS["query"], EntryQueryPage, body=b), body,
                             operation="entries.query", limit=limit)

    def get(self, entry: EntryLike, *, include: Sequence[str] | None = None,
            exclude: Sequence[str] | None = None) -> EntryMetadataResult:
        """``GET /entries/{entry_id}``: one entry's metadata."""
        query = _query(include=list(include) if include else None, exclude=list(exclude) if exclude else None)
        return self._read(_OPS["get"], EntryMetadataResult, path={"entry_id": entry_id(entry)}, query=query)

    def edit(self, *, metadata: Mapping[str, Any], owner: str | None = None,
             query: Any = None, entries: Sequence[EntryLike] | None = None,
             entries_key: str | None = None, verify_only: bool = False,
             extra_json: Mapping[str, Any] | None = None) -> EntryEditResult:
        """``POST /entries/edit``: change entry-level user metadata (comment, references, datasets…)."""
        if query is None and entries is None:
            raise ValueError("Select entries with query= or entries=.")
        if query is not None and entries is not None:
            raise ValueError("Choose query= or entries=, not both.")
        body = json_extension(extra_json, {"metadata", "owner", "query", "entries", "entries_key", "verify_only"})
        actions = dict(metadata)
        if entries is not None:
            if entries_key not in (None, "entry_id"):
                raise ValueError("entries= contains entry IDs; entries_key must be 'entry_id' when supplied.")
            selected = [entry_id(entry) for entry in entries]
            if not selected:
                raise ValueError("entries must contain at least one entry.")
            # NOMAD validates that every edit request has a query (or an upload ID),
            # even when its optional per-entry action mapping is present. Select IDs
            # through the query and apply the common action set as metadata.
            body.update(_search_body(
                "visible" if owner is None else owner,
                {"entry_id": {"any": selected}},
                metadata=actions,
            ))
        else:
            body.update(_search_body(owner, query, metadata=actions, entries_key=entries_key))
        body["verify_only"] = bool(verify_only)
        return self._write(_OPS["edit"], body)

    # ── archives ────────────────────────────────────────────────────────────
    def get_archive(self, entry: EntryLike, *, required: Any,
                    max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> EntryArchive:
        """``POST /entries/{entry_id}/archive/query``: the ``required`` part of one archive.

        ``required`` has no default: NOMAD's default is the whole archive, which can be
        large. Pass ``"*"`` deliberately to request everything.
        """
        data = self._read(_OPS["get_archive"], None, path={"entry_id": entry_id(entry)},
                          body={"required": _required(required)}, max_response_bytes=max_response_bytes)
        return _parse(EntryArchive, data.get("data") if isinstance(data, dict) else None, "entries.get_archive")

    def query_archives(self, *, required: Any, owner: str | None = None,
                       query: Any = None, pagination: Mapping[str, Any] | None = None,
                       max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> EntryArchivePage:
        """``POST /entries/archive/query``: one page of the matching entries' archive parts."""
        body = _search_body(owner, query, required=_required(required), pagination=_dict(pagination))
        return self._read(_OPS["query_archives"], EntryArchivePage, body=body, max_response_bytes=max_response_bytes)

    def iter_archives(self, *, required: Any, owner: str | None = None,
                      query: Any = None, page_size: int | None = None,
                      limit: int | None = None,
                      max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> BodyPagedList[EntryArchive]:
        """Lazily iterate the matching entries' archive parts, one page per request."""
        body = _search_body(owner, query, required=_required(required),
                            pagination={"page_size": page_size} if page_size is not None else None)
        return BodyPagedList(lambda b: self._read(_OPS["query_archives"], EntryArchivePage, body=b,
                                                  max_response_bytes=max_response_bytes),
                             body, operation="entries.query_archives", limit=limit)

    def download_archive(self, entry: EntryLike, *, destination: str | PathLike[str], replace_existing: bool = False,
                         max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``GET /entries/{entry_id}/archive/download``: the full archive as a JSON file."""
        return self._to_file("download_archive", {"entry_id": entry_id(entry)}, None, None, destination,
                             replace_existing, max_bytes, overall_timeout)

    def download_archives(self, *, destination: str | PathLike[str], owner: str | None = None,
                          query: Any = None, required: Any = None,
                          files: Mapping[str, Any] | None = None, replace_existing: bool = False,
                          max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``POST /entries/archive/download/query``: matching entries' archives as one zip (not paged)."""
        body = _search_body(owner, query, required=_required(required) if required is not None else None,
                            files=_dict(files))
        return self._to_file("download_archives", None, None, body, destination, replace_existing, max_bytes,
                             overall_timeout)

    # ── raw files of entries ────────────────────────────────────────────────
    def get_raw_files(self, entry: EntryLike) -> EntryRawFiles:
        """``GET /entries/{entry_id}/rawdir``: the mainfile and auxiliary files of one entry."""
        data = self._read(_OPS["get_raw_files"], None, path={"entry_id": entry_id(entry)})
        return _parse(EntryRawFiles, data.get("data") if isinstance(data, dict) else None, "entries.get_raw_files")

    def iter_raw_files(self, *, owner: str | None = None, query: Any = None,
                       page_size: int | None = None, limit: int | None = None) -> BodyPagedList[EntryRawFiles]:
        """Lazily iterate the raw-file lists of matching entries (``POST /entries/rawdir/query``)."""
        body = _search_body(owner, query, pagination={"page_size": page_size} if page_size is not None else None)
        return BodyPagedList(lambda b: self._read(_OPS["query_raw_files"], EntryRawFilesPage, body=b),
                             body, operation="entries.query_raw_files", limit=limit)

    def download_raw(self, entry: EntryLike, *, destination: str | PathLike[str], compress: bool | None = None,
                     glob_pattern: str | None = None, re_pattern: str | None = None,
                     include_files: Sequence[str] | None = None, replace_existing: bool = False,
                     max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``GET /entries/{entry_id}/raw``: one entry's raw files as a zip."""
        query = _query(compress=compress, glob_pattern=glob_pattern, re_pattern=re_pattern,
                       include_files=list(include_files) if include_files is not None else None)
        return self._to_file("download_raw", {"entry_id": entry_id(entry)}, query, None, destination,
                             replace_existing, max_bytes, overall_timeout)

    def download_raw_file(self, entry: EntryLike, path: str | Sequence[str], *, destination: str | PathLike[str],
                          offset: int | None = None, length: int | None = None, decompress: bool | None = None,
                          replace_existing: bool = False, max_bytes: int | None = None,
                          overall_timeout: float | None = None) -> Path:
        """``GET /entries/{entry_id}/raw/{path}``: one raw file of an entry (path relative to the mainfile's folder)."""
        params = {"entry_id": entry_id(entry), "path": upload_path(path)}
        return self._to_file("download_raw_file", params, _range_query(offset, length, decompress), None,
                             destination, replace_existing, max_bytes, overall_timeout)

    def download_raw_query(self, *, destination: str | PathLike[str], owner: str | None = None,
                           query: Any = None, files: Mapping[str, Any] | None = None,
                           replace_existing: bool = False, max_bytes: int | None = None,
                           overall_timeout: float | None = None) -> Path:
        """``POST /entries/raw/query``: matching entries' raw files as one zip."""
        body = _search_body(owner, query, files=_dict(files))
        return self._to_file("download_raw_query", None, None, body, destination, replace_existing, max_bytes,
                             overall_timeout)

    # ── shared request handling ─────────────────────────────────────────────
    # ── structures, suggestions, search quantities ──────────────────────────
    def _system_query(self, path: Any, format: StructureFormat | str, wrap_mode: WrapMode | str) -> httpx.QueryParams:
        return httpx.QueryParams({"path": system_path(path), "format": StructureFormat(format).value,
                                  "wrap_mode": WrapMode(wrap_mode).value})

    def get_system(self, entry: EntryLike, *, path: Any, format: StructureFormat | str = StructureFormat.CIF,
                   wrap_mode: WrapMode | str = WrapMode.ORIGINAL, max_bytes: int = _STRUCTURE_LIMIT,
                   overall_timeout: float | None = None) -> bytes:
        """``GET /systems/{entry_id}``: a structure file built from a system of the entry, in memory.

        ``path`` points to ``run/<i>/system/<j>`` or ``results/material/topology/<i>``
        (negative indices allowed); lengths in the file are in ångström.
        """
        chunks: list[bytes] = []
        self._stream_system(entry, self._system_query(path, format, wrap_mode), chunks.append, max_bytes,
                            overall_timeout)
        return b"".join(chunks)

    def download_system(self, entry: EntryLike, *, path: Any, destination: str | PathLike[str],
                        format: StructureFormat | str = StructureFormat.CIF,
                        wrap_mode: WrapMode | str = WrapMode.ORIGINAL, replace_existing: bool = False,
                        max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``GET /systems/{entry_id}`` written to ``destination``; returns the file's path."""
        query = self._system_query(path, format, wrap_mode)
        saved, _ = write_file(destination, lambda write: self._stream_system(entry, query, write, max_bytes,
                                                                             overall_timeout),
                              replace_existing=replace_existing)
        return saved

    def _stream_system(self, entry: EntryLike, query: httpx.QueryParams, sink: Callable[[bytes], object],
                       max_bytes: int | None, overall_timeout: float | None) -> int:
        try:
            return self._pipeline.stream(_OPS["get_system"], sink=sink, path_parameters={"entry_id": entry_id(entry)},
                                         query=query, max_bytes=max_bytes, overall_timeout=overall_timeout)
        except HttpResponseError as error:
            if error.status_code != 404:
                raise
            failure = EntryNotFoundError(error.operation, 404)
        raise failure

    def get_suggestions(self, *, quantities: Sequence[Any], input: str, size: int = 5) -> dict[str, list[str]]:
        """``POST /suggestions``: values of search quantities that complete ``input``, best first."""
        names = [getattr(q, "path", q) for q in quantities]
        if not names or not all(isinstance(n, str) and n for n in names):
            raise ValueError("Name the quantities, such as quantities=[F.results.material.elements].")
        body = {"quantities": [{"name": name, "size": size} for name in names], "input": input}
        data = self._pipeline.send(_OPS["get_suggestions"], json_body=body)
        if not isinstance(data, dict):
            raise InvalidResponseError("entries.get_suggestions returned an invalid response.")
        return {name: [s.get("value") for s in items if isinstance(s, dict) and s.get("value") is not None]
                for name, items in data.items() if isinstance(items, list)}

    def search_quantities(self, *, app_path: str = "entries", input: str | None = None,
                          dtype: str | Sequence[str] | None = None, aggregatable: bool | None = None,
                          page_size: int = 100) -> list[SearchQuantityInfo]:
        """``POST /apps/search-quantities``: the quantities an app can search, including those plugins add."""
        query = {k: v for k, v in (("input", input), ("dtype", dtype), ("aggregatable", aggregatable)) if v is not None}
        body = {"app_path": app_path, "query": query, "pagination": {"page_size": page_size}}
        data = self._pipeline.send(_OPS["search_quantities"], json_body=body, max_response_bytes=_STRUCTURE_LIMIT)
        if not isinstance(data, list):
            raise InvalidResponseError("entries.search_quantities returned an invalid response.")
        try:
            return [SearchQuantityInfo.model_validate(item) for item in data]
        except ValidationError:
            raise InvalidResponseError("entries.search_quantities returned an invalid response.") from None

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
