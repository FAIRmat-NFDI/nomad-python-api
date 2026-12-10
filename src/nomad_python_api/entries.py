"""``client.entries``: NOMAD's ``/entries`` routes, plus ``/systems``, ``/suggestions``, and app quantities.

Records are NOMAD's own response models, inherited; operations come from the generated route
manifest. Metadata and archive content stay plain JSON dictionaries here, exactly as NOMAD returns
them: NOMAD has no Pydantic model for them, and typed views belong to the data objects.

Echoed request fields (``owner``, ``query``, ``required``, ``aggregations``) are read as plain
values: NOMAD's query models can reject quantities from plugins that are not installed here.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from enum import Enum
from os import PathLike
from pathlib import Path
from typing import Any

import httpx

from ._core.http import OperationInfo, RequestPipeline
from ._core.values import (
    BodyPagedList, EntryLike, archive_required, json_extension, metadata_required, order_value, query_value,
    resource_id, upload_path, write_file,
)
from .exceptions import EntryNotFoundError, EntryRequestError, InvalidResponseError
from .raw import _query, _range_query
from .rest import Pagination, call, empty_if_none, operation, parsed, record

_ENTRIES = "nomad.app.v1.routers.entries"
_MODELS = "nomad.app.v1.models.models"
_OPS = {name: operation(key, f"entries.{name}", text) for name, key, text in (
    ("query", "entries.post_entries_metadata_query", "Search entries and return their metadata."),
    ("get", "entries.get_entry_metadata", "Get one entry's metadata."),
    ("edit", "entries.post_entries_edit", "Edit the user metadata of entries."),
    ("get_archive", "entries.post_entry_archive_query", "Get the required part of one entry's archive."),
    ("query_archives", "entries.post_entries_archive_query",
     "Search entries and return the required part of their archives."),
    ("download_archive", "entries.get_entry_archive_download", "Download one entry's full archive as JSON."),
    ("download_archives", "entries.post_entries_archive_download_query",
     "Search entries and download their archives as zip."),
    ("get_raw_files", "entries.get_entry_rawdir", "List one entry's raw files."),
    ("query_raw_files", "entries.post_entries_rawdir_query", "Search entries and list their raw files."),
    ("download_raw", "entries.get_entry_raw", "Download one entry's raw files as zip."),
    ("download_raw_file", "entries.get_entry_raw_file", "Download one raw file of an entry."),
    ("download_raw_query", "entries.post_entries_raw_query", "Search entries and download their raw files as zip."),
    ("get_system", "systems.get_entry_raw_file", "Build a structure file from a system in an entry."),
    ("get_suggestions", "suggestions.get_suggestions", "Suggest values of search quantities for an input."),
    ("search_quantities", "apps.get_entry_point_search_quantities", "List the searchable quantities of an app."),
)}
_OWNERS = {"public", "visible", "shared", "user", "staging", "all", "admin"}
_SYSTEM_PATH = re.compile(r"(?:run/-?\d+/system|results/material/topology)/-?\d+")
_STRUCTURE_LIMIT = 64 * 1024 * 1024
ARCHIVE_RESPONSE_LIMIT = 32 * 1024 * 1024


# ═══ records ══════════════════════════════════════════════════════════════════
class _Paged:
    pagination: Any

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value if self.pagination else None  # type: ignore[no-any-return]


class EntryQueryPage(record(f"{_MODELS}:MetadataResponse"), _Paged):            # type: ignore[misc]
    """One page of ``POST /entries/query`` (NOMAD's ``MetadataResponse``)."""

    owner: str | None = None
    query: Any = None
    required: Any = None
    aggregations: dict[str, Any] | None = None
    pagination: Pagination | None = None
    data: tuple[dict[str, Any], ...] = ()
    _lists = empty_if_none("data")


class EntryMetadataResult(record(f"{_ENTRIES}:EntryMetadataResponse")):         # type: ignore[misc]
    """``GET /entries/{entry_id}`` (NOMAD's ``EntryMetadataResponse``)."""

    entry_id: str
    required: Any = None
    data: dict[str, Any]


class EntryArchive(record(f"{_ENTRIES}:EntryArchive")):                         # type: ignore[misc]
    """One entry's archive, or the requested part of it (NOMAD's ``EntryArchive``)."""

    entry_id: str
    archive: dict[str, Any] = {}
    _empty = empty_if_none("archive")


class EntryArchivePage(record(f"{_ENTRIES}:EntriesArchiveResponse"), _Paged):  # type: ignore[misc]
    """One page of ``POST /entries/archive/query`` (NOMAD's ``EntriesArchiveResponse``)."""

    owner: str | None = None
    query: Any = None
    required: Any = None
    pagination: Pagination | None = None
    data: tuple[EntryArchive, ...] = ()
    _lists = empty_if_none("data")


class EntryRawFile(record(f"{_ENTRIES}:EntryRawDirFile")):                      # type: ignore[misc]
    """One raw file of an entry (NOMAD's ``EntryRawDirFile``)."""

    path: str


class EntryRawFiles(record(f"{_ENTRIES}:EntryRawDir")):                         # type: ignore[misc]
    """An entry's raw files: the mainfile first, then auxiliary files (NOMAD's ``EntryRawDir``)."""

    entry_id: str
    files: tuple[EntryRawFile, ...] = ()
    _lists = empty_if_none("files")


class EntryRawFilesPage(record(f"{_ENTRIES}:EntriesRawDirResponse"), _Paged):  # type: ignore[misc]
    """One page of ``POST /entries/rawdir/query`` (NOMAD's ``EntriesRawDirResponse``)."""

    owner: str | None = None
    query: Any = None
    pagination: Pagination | None = None
    data: tuple[EntryRawFiles, ...] = ()
    _lists = empty_if_none("data")


class EntryEditResult(record(f"{_MODELS}:MetadataEditRequest")):                # type: ignore[misc]
    """The echoed request of ``POST /entries/edit`` (NOMAD's ``MetadataEditRequest``)."""

    owner: str | None = None
    query: Any = None
    metadata: dict[str, Any] | None = None
    entries: dict[str, dict[str, Any]] | None = None


class SearchQuantityInfo(record("nomad.app.v1.routers.apps:SearchQuantity")):  # type: ignore[misc]
    """A searchable quantity of an app (NOMAD's ``SearchQuantity``)."""

    quantity_normalized: str | None = None
    dtype: str | None = None          # NOMAD: ``DataType``; a newer NOMAD may add types
    aliases: tuple[str, ...] | None = None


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


# ═══ helpers ══════════════════════════════════════════════════════════════════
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
    """Return the validated entry ID of any accepted form (see ``_core.values``)."""
    return resource_id(target, "entry_id")


def _search_body(owner: str | None, query: Any, **parts: Any) -> dict[str, Any]:
    if owner is not None and owner not in _OWNERS:
        raise ValueError(f"owner must be one of {', '.join(sorted(_OWNERS))}.")
    body = {"owner": owner, "query": query_value(query), **parts}
    return {key: value for key, value in body.items() if value is not None}


def _dict(value: Mapping[str, Any] | None) -> dict[str, Any] | None:
    return dict(value) if value is not None else None


def _paging(page_size: int | None) -> dict[str, int] | None:
    return {"page_size": page_size} if page_size is not None else None


# ═══ operations ═══════════════════════════════════════════════════════════════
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
    def query(self, *, owner: str | None = None, query: Any = None, pagination: Mapping[str, Any] | None = None,
              required: Any = None, aggregations: Mapping[str, Any] | None = None) -> EntryQueryPage:
        """``POST /entries/query``: one page of matching entries' metadata."""
        body = _search_body(owner, query, pagination=_dict(pagination), required=metadata_required(required),
                            aggregations=_dict(aggregations))
        return self._read("query", EntryQueryPage, body=body)  # type: ignore[no-any-return]

    def iter_query(self, *, owner: str | None = None, query: Any = None, required: Any = None,
                   page_size: int | None = None, order_by: Any = None, order: str | None = None,
                   limit: int | None = None) -> BodyPagedList[dict[str, Any]]:
        """Lazily iterate all matching entries' metadata, page by page."""
        pagination = {k: v for k, v in {"page_size": page_size, "order_by": order_value(order_by),
                                        "order": order}.items() if v is not None}
        body = _search_body(owner, query, required=metadata_required(required), pagination=pagination or None)
        return BodyPagedList(lambda b: self._read("query", EntryQueryPage, body=b), body,
                             operation="entries.query", limit=limit)

    def get(self, entry: EntryLike, *, include: Sequence[str] | None = None,
            exclude: Sequence[str] | None = None) -> EntryMetadataResult:
        """``GET /entries/{entry_id}``: one entry's metadata."""
        query = _query(include=list(include) if include else None, exclude=list(exclude) if exclude else None)
        return self._read("get", EntryMetadataResult, path={"entry_id": entry_id(entry)},  # type: ignore[no-any-return]
                          query=query)

    def edit(self, *, metadata: Mapping[str, Any], owner: str | None = None, query: Any = None,
             entries: Sequence[EntryLike] | None = None, entries_key: str | None = None,
             verify_only: bool = False, extra_json: Mapping[str, Any] | None = None) -> EntryEditResult:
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
            # NOMAD validates that every edit request has a query (or an upload ID), even with its
            # per-entry action mapping. Select IDs through the query and apply the actions as metadata.
            body.update(_search_body("visible" if owner is None else owner, {"entry_id": {"any": selected}},
                                     metadata=actions))
        else:
            body.update(_search_body(owner, query, metadata=actions, entries_key=entries_key))
        body["verify_only"] = bool(verify_only)
        op = _OPS["edit"]
        errors = dict.fromkeys((400, 404, 422), EntryRequestError)
        return parsed(EntryEditResult, call(self._pipeline, op, json_body=body, errors=errors), op)  # type: ignore[no-any-return]

    # ── archives ────────────────────────────────────────────────────────────
    def get_archive(self, entry: EntryLike, *, required: Any,
                    max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> EntryArchive:
        """``POST /entries/{entry_id}/archive/query``: the ``required`` part of one archive.

        ``required`` has no default: NOMAD's default is the whole archive, which can be
        large. Pass ``"*"`` deliberately to request everything.
        """
        data = self._read("get_archive", None, path={"entry_id": entry_id(entry)},
                          body={"required": archive_required(required)}, max_response_bytes=max_response_bytes)
        return parsed(EntryArchive, data.get("data") if isinstance(data, dict) else None,  # type: ignore[no-any-return]
                      _OPS["get_archive"])

    def query_archives(self, *, required: Any, owner: str | None = None, query: Any = None,
                       pagination: Mapping[str, Any] | None = None,
                       max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> EntryArchivePage:
        """``POST /entries/archive/query``: one page of the matching entries' archive parts."""
        body = _search_body(owner, query, required=archive_required(required), pagination=_dict(pagination))
        return self._read("query_archives", EntryArchivePage, body=body,  # type: ignore[no-any-return]
                          max_response_bytes=max_response_bytes)

    def iter_archives(self, *, required: Any, owner: str | None = None, query: Any = None,
                      page_size: int | None = None, limit: int | None = None,
                      max_response_bytes: int = ARCHIVE_RESPONSE_LIMIT) -> BodyPagedList[EntryArchive]:
        """Lazily iterate the matching entries' archive parts, one page per request."""
        body = _search_body(owner, query, required=archive_required(required), pagination=_paging(page_size))
        return BodyPagedList(lambda b: self._read("query_archives", EntryArchivePage, body=b,
                                                  max_response_bytes=max_response_bytes),
                             body, operation="entries.query_archives", limit=limit)

    def download_archive(self, entry: EntryLike, *, destination: str | PathLike[str], replace_existing: bool = False,
                         max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``GET /entries/{entry_id}/archive/download``: the full archive as a JSON file."""
        return self._to_file("download_archive", {"entry_id": entry_id(entry)}, None, None, destination,
                             replace_existing, max_bytes, overall_timeout)

    def download_archives(self, *, destination: str | PathLike[str], owner: str | None = None, query: Any = None,
                          required: Any = None, files: Mapping[str, Any] | None = None,
                          replace_existing: bool = False, max_bytes: int | None = None,
                          overall_timeout: float | None = None) -> Path:
        """``POST /entries/archive/download/query``: matching entries' archives as one zip (not paged)."""
        body = _search_body(owner, query, required=archive_required(required) if required is not None else None,
                            files=_dict(files))
        return self._to_file("download_archives", None, None, body, destination, replace_existing, max_bytes,
                             overall_timeout)

    # ── raw files of entries ────────────────────────────────────────────────
    def get_raw_files(self, entry: EntryLike) -> EntryRawFiles:
        """``GET /entries/{entry_id}/rawdir``: the mainfile and auxiliary files of one entry."""
        data = self._read("get_raw_files", None, path={"entry_id": entry_id(entry)})
        return parsed(EntryRawFiles, data.get("data") if isinstance(data, dict) else None,  # type: ignore[no-any-return]
                      _OPS["get_raw_files"])

    def iter_raw_files(self, *, owner: str | None = None, query: Any = None, page_size: int | None = None,
                       limit: int | None = None) -> BodyPagedList[EntryRawFiles]:
        """Lazily iterate the raw-file lists of matching entries (``POST /entries/rawdir/query``)."""
        body = _search_body(owner, query, pagination=_paging(page_size))
        return BodyPagedList(lambda b: self._read("query_raw_files", EntryRawFilesPage, body=b),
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

    def download_raw_query(self, *, destination: str | PathLike[str], owner: str | None = None, query: Any = None,
                           files: Mapping[str, Any] | None = None, replace_existing: bool = False,
                           max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``POST /entries/raw/query``: matching entries' raw files as one zip."""
        body = _search_body(owner, query, files=_dict(files))
        return self._to_file("download_raw_query", None, None, body, destination, replace_existing, max_bytes,
                             overall_timeout)

    # ── structures, suggestions, search quantities ──────────────────────────
    def get_system(self, entry: EntryLike, *, path: Any, format: StructureFormat | str = StructureFormat.CIF,
                   wrap_mode: WrapMode | str = WrapMode.ORIGINAL, max_bytes: int = _STRUCTURE_LIMIT,
                   overall_timeout: float | None = None) -> bytes:
        """``GET /systems/{entry_id}``: a structure file built from a system of the entry, in memory.

        ``path`` points to ``run/<i>/system/<j>`` or ``results/material/topology/<i>``
        (negative indices allowed); lengths in the file are in ångström.
        """
        chunks: list[bytes] = []
        self._stream("get_system", {"entry_id": entry_id(entry)}, self._system_query(path, format, wrap_mode),
                     None, chunks.append, max_bytes, overall_timeout)
        return b"".join(chunks)

    def download_system(self, entry: EntryLike, *, path: Any, destination: str | PathLike[str],
                        format: StructureFormat | str = StructureFormat.CIF,
                        wrap_mode: WrapMode | str = WrapMode.ORIGINAL, replace_existing: bool = False,
                        max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``GET /systems/{entry_id}`` written to ``destination``; returns the file's path."""
        return self._to_file("get_system", {"entry_id": entry_id(entry)}, self._system_query(path, format, wrap_mode),
                             None, destination, replace_existing, max_bytes, overall_timeout)

    def get_suggestions(self, *, quantities: Sequence[Any], input: str, size: int = 5) -> dict[str, list[str]]:
        """``POST /suggestions``: values of search quantities that complete ``input``, best first."""
        names = [getattr(q, "path", q) for q in quantities]
        if not names or not all(isinstance(n, str) and n for n in names):
            raise ValueError("Name the quantities, such as quantities=[F.results.material.elements].")
        body = {"quantities": [{"name": name, "size": size} for name in names], "input": input}
        data = call(self._pipeline, _OPS["get_suggestions"], json_body=body)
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
        op = _OPS["search_quantities"]
        return parsed(list[SearchQuantityInfo], call(self._pipeline, op, json_body=body,  # type: ignore[no-any-return]
                                                     max_response_bytes=_STRUCTURE_LIMIT), op)

    # ── shared request handling ─────────────────────────────────────────────
    @staticmethod
    def _system_query(path: Any, format: StructureFormat | str, wrap_mode: WrapMode | str) -> httpx.QueryParams:
        return httpx.QueryParams({"path": system_path(path), "format": StructureFormat(format).value,
                                  "wrap_mode": WrapMode(wrap_mode).value})

    def _read(self, name: str, model: Any, *, path: Mapping[str, str] | None = None,
              query: httpx.QueryParams | None = None, body: dict[str, Any] | None = None,
              max_response_bytes: int | None = None) -> Any:
        op = _OPS[name]
        errors: dict[int, Any] = {400: EntryRequestError, 422: EntryRequestError}
        if path is not None:
            errors[404] = EntryNotFoundError
        options = {"max_response_bytes": max_response_bytes} if max_response_bytes is not None else {}
        data = call(self._pipeline, op, path=path, query=query, json_body=body, errors=errors, **options)
        return data if model is None else parsed(model, data, op)

    def _stream(self, name: str, path: Mapping[str, str] | None, query: httpx.QueryParams | None,
                body: dict[str, Any] | None, sink: Callable[[bytes], Any], max_bytes: int | None,
                overall_timeout: float | None) -> int:
        return call(self._pipeline, _OPS[name], path=path, query=query, json_body=body, sink=sink,  # type: ignore[no-any-return]
                    errors={404: EntryNotFoundError} if path is not None else None,
                    max_bytes=max_bytes, overall_timeout=overall_timeout)

    def _to_file(self, name: str, path: Mapping[str, str] | None, query: httpx.QueryParams | None,
                 body: dict[str, Any] | None, destination: str | PathLike[str], replace_existing: bool,
                 max_bytes: int | None, overall_timeout: float | None) -> Path:
        saved, _ = write_file(destination, lambda write: self._stream(name, path, query, body, write, max_bytes,
                                                                      overall_timeout),
                              replace_existing=replace_existing)
        return saved


__all__ = [
    "EntryArchive", "EntryArchivePage", "EntryEditResult", "EntryMetadataResult", "EntryOperations",
    "EntryQueryPage", "EntryRawFile", "EntryRawFiles", "EntryRawFilesPage", "SearchQuantityInfo",
    "StructureFormat", "WrapMode",
]
