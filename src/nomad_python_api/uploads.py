"""``client.uploads``: NOMAD's ``/uploads`` routes (uploads are shown as projects in the GUI).

Records are NOMAD's own models, inherited; operations come from the generated route manifest.
The SDK adds processing checks and polling, safe multipart uploads, and atomic bundle downloads.
"""

from __future__ import annotations

import mimetypes
import time
from collections.abc import Callable, Mapping, Sequence
from contextlib import ExitStack
from datetime import datetime
from os import PathLike
from pathlib import Path
from typing import Any

import httpx
from pydantic import Field

from ._core.http import Operation, OperationInfo, RequestPipeline
from ._core.values import (
    EntryLike, PagedList, UploadLike, check_archive, json_extension, query_extension, resource_id, write_file,
)
from ._scopes import Scope
from .exceptions import HttpResponseError, ProcessingTimeoutError, UploadNotFoundError, UploadRequestError
from .rest import Pagination, call, empty_if_none, operation, parsed, record

_NOMAD = "nomad.app.v1.routers.uploads.models"
_OPS = {name: operation(f"uploads.{key}", f"uploads.{name}", text, extra) for name, key, text, extra in (
    ("list", "get_uploads", "List your uploads.", frozenset()),
    ("get", "get_upload", "Get one upload.", frozenset()),
    ("create", "post_upload", "Create an upload, optionally with files.", frozenset()),
    # publish_directly publishes without a separate call: ask for the publish scope too.
    ("create_published", "post_upload", "Create an upload that publishes after processing.",
     frozenset({Scope.UPLOADS_PUBLISH})),
    ("edit", "post_upload_edit", "Edit upload and entry metadata.", frozenset()),
    ("process", "post_upload_action_process", "Process an upload.", frozenset()),
    ("stop_processing", "stop_upload_processing", "Stop processing an upload.", frozenset()),
    ("publish", "post_upload_action_publish", "Publish an upload.", frozenset()),
    ("lift_embargo", "post_upload_action_lift_embargo", "Lift an upload's embargo.", frozenset()),
    ("delete", "delete_upload", "Delete an unpublished upload.", frozenset()),
    ("list_entries", "get_upload_entries", "List an upload's entries.", frozenset()),
    ("get_entry", "get_upload_entry", "Get one entry of an upload.", frozenset()),
    ("download_bundle", "get_upload_bundle", "Export an upload as a bundle zip.", frozenset()),
    ("import_bundle", "post_upload_bundle", "Import an upload bundle (administrators).", frozenset()),
)}
_LIST_FILTERS = {"roles", "include_all", "upload_id", "doi", "upload_name", "is_processing",
                 "is_published", "process_status", "is_owned"}
_PAGING = {"page_size", "order_by", "order", "page_after_value", "page", "page_offset"}
_EDIT_FIELDS = {"metadata", "query", "owner", "entries", "entries_key", "verify_only"}
_WRITE_ERRORS = {400: UploadRequestError, 409: UploadRequestError, 422: UploadRequestError}

# NOMAD's ProcessStatus groups (nomad/models/common.py).
PROCESSING_STATUSES = frozenset({"PENDING", "RUNNING", "WAITING_FOR_RESULT"})


# ═══ records ══════════════════════════════════════════════════════════════════
class ProcessingState:
    """Status checks over the processing fields NOMAD reports for uploads and entries (``ProcData``)."""

    process_running: bool
    process_status: str | None

    @property
    def is_processing(self) -> bool:
        """Return whether a process is pending or running."""
        return self.process_running or self.process_status in PROCESSING_STATUSES

    @property
    def succeeded(self) -> bool:
        return not self.is_processing and self.process_status == "SUCCESS"

    @property
    def failed(self) -> bool:
        return not self.is_processing and self.process_status == "FAILURE"


_ROLES = ("coauthors", "coauthor_groups", "reviewers", "reviewer_groups", "writers", "writer_groups",
          "viewers", "viewer_groups", "published_to")


class Upload(record(f"{_NOMAD}:UploadProcData"), ProcessingState):              # type: ignore[misc]
    """One upload as returned by ``GET /uploads/{upload_id}`` (NOMAD's ``UploadProcData``)."""

    # Narrowed: frozen tuples, and defaults where NOMAD always sends a value.
    process_running: bool = False
    errors: tuple[Any, ...] = ()
    warnings: tuple[Any, ...] = ()
    coauthors: tuple[str, ...] = ()
    coauthor_groups: tuple[str, ...] = ()
    reviewers: tuple[str, ...] = ()
    reviewer_groups: tuple[str, ...] = ()
    writers: tuple[str, ...] = ()
    writer_groups: tuple[str, ...] = ()
    viewers: tuple[str, ...] = ()
    viewer_groups: tuple[str, ...] = ()
    published_to: tuple[str, ...] = ()
    with_embargo: bool = False
    embargo_length: int = 0
    license: str | None = None
    doi: Any = None
    entries: int | None = None
    upload_files_server_path: str | None = Field(default=None, exclude=True, repr=False)  # server-internal
    _lists = empty_if_none("errors", "warnings", *_ROLES)


class UploadEntry(record(f"{_NOMAD}:EntryProcData"), ProcessingState):          # type: ignore[misc]
    """One entry as seen from its upload (NOMAD's ``EntryProcData``)."""

    process_running: bool = False
    errors: tuple[Any, ...] = ()
    warnings: tuple[Any, ...] = ()
    entry_create_time: datetime | None = None
    parser_name: str | None = None
    entry_metadata: dict[str, Any] | None = None
    _lists = empty_if_none("errors", "warnings")


class UploadPage(record(f"{_NOMAD}:UploadProcDataQueryResponse")):              # type: ignore[misc]
    """One page of ``GET /uploads`` (NOMAD's ``UploadProcDataQueryResponse``)."""

    query: Any = None
    pagination: Pagination
    data: tuple[Upload, ...] = ()
    _lists = empty_if_none("data")

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value  # type: ignore[no-any-return]


class UploadEntryPage(record(f"{_NOMAD}:EntryProcDataQueryResponse")):          # type: ignore[misc]
    """One page of ``GET /uploads/{upload_id}/entries`` (NOMAD's ``EntryProcDataQueryResponse``)."""

    pagination: Pagination
    data: tuple[UploadEntry, ...] = ()
    upload: Upload | None = None
    _lists = empty_if_none("data")

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value  # type: ignore[no-any-return]


# ═══ helpers shared with raw files and entries ════════════════════════════════
def upload_id(target: object) -> str:
    """Return the validated upload ID of any accepted form (see ``_core.values``)."""
    return resource_id(target, "upload_id")


def _embargo(months: object) -> int | None:
    if months is not None and (type(months) is not int or not 0 <= months <= 36):
        raise ValueError("embargo_length must be a whole number of months from 0 to 36.")
    return months


def send_upload_write(pipeline: RequestPipeline, op: Operation, path: Mapping[str, str] | None, *,
                      query: httpx.QueryParams | None = None, body: dict[str, object] | None = None,
                      files: list[Any] | None = None, overall_timeout: float | None = None,
                      not_found: type[HttpResponseError] = UploadNotFoundError) -> Upload:
    """Send a write that answers with an upload snapshot; never retry it."""
    errors = {**_WRITE_ERRORS, **({404: not_found} if path is not None else {})}
    data = call(pipeline, op, path=path, query=query, json_body=body, errors=errors, files=files,
                overall_timeout=overall_timeout)
    return parsed(Upload, data.get("data") if isinstance(data, dict) else None, op)  # type: ignore[no-any-return]


def multipart_files(stack: ExitStack, files: Sequence[str | PathLike[str]], *, extracted: bool) -> list[Any]:
    """Open local files as multipart parts; check archives that NOMAD will extract."""
    parts = []
    for path in map(Path, files):
        if not path.is_file():
            raise ValueError(f"{path} is not a regular file.")
        if extracted:
            check_archive(path)
        kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        parts.append(("file", (path.name, stack.enter_context(path.open("rb")), kind)))
    return parts


# ═══ operations ═══════════════════════════════════════════════════════════════
class UploadPoller:
    """Wait for an upload's processing to finish, with a bounded wait."""

    def __init__(self, refresh: Callable[[], Upload], snapshot: Upload) -> None:
        self._refresh = refresh
        self.snapshot = snapshot

    def done(self) -> bool:
        return not self.snapshot.is_processing

    def result(self, *, timeout: float = 600, interval: float = 2.0, max_interval: float = 15.0) -> Upload:
        """Poll until processing ends and return the final upload.

        Raises ``ProcessingTimeoutError`` after ``timeout`` seconds; processing
        itself continues on NOMAD.
        """
        if not 0 < timeout < float("inf") or not 0 < interval <= max_interval:
            raise ValueError("Use a finite positive timeout and 0 < interval <= max_interval.")
        end = time.monotonic() + timeout
        while self.snapshot.is_processing:
            remaining = end - time.monotonic()
            if remaining <= 0:
                raise ProcessingTimeoutError(self.snapshot.upload_id, self.snapshot)
            time.sleep(min(interval, remaining))
            interval = min(interval * 1.5, max_interval)
            self.snapshot = self._refresh()
        return self.snapshot


class UploadOperations:
    """Typed calls that mirror NOMAD's ``/uploads`` REST operations one to one."""

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> OperationInfo:
        return _OPS[name].info

    def list(self, *, limit: int | None = None, extra_query: Mapping[str, object] | None = None,
             **filters: object) -> PagedList[Upload]:
        """Return a lazy listing of ``GET /uploads`` (filters use the REST names)."""
        unknown = set(filters) - _LIST_FILTERS - _PAGING
        if unknown:
            raise ValueError(f"Unknown upload listing options: {', '.join(sorted(unknown))}.")
        extra = query_extension(extra_query, _LIST_FILTERS | _PAGING)
        return PagedList(lambda q: self._read("list", UploadPage, None, q), filters,
                         operation="uploads.list", limit=limit, extra_query=extra)

    def get(self, upload: UploadLike) -> Upload:
        return self._read("get", Upload, {"upload_id": upload_id(upload)})  # type: ignore[no-any-return]

    def create(self, *, files: Sequence[str | PathLike[str]] = (), upload_name: str | None = None,
               embargo_length: int | None = None, publish_directly: bool = False,
               overall_timeout: float | None = None, extra_query: Mapping[str, object] | None = None) -> Upload:
        """``POST /uploads``: create an upload and stream the given files into it."""
        query = {"upload_name": upload_name, "embargo_length": _embargo(embargo_length),
                 "publish_directly": True if publish_directly else None}
        params = httpx.QueryParams({k: v for k, v in query.items() if v is not None}).merge(
            query_extension(extra_query, set(query) | {"local_path", "example_upload_id"}))
        with ExitStack() as stack:
            parts = multipart_files(stack, files, extracted=True)   # NOMAD extracts zip/tar on create
            return self._write("create_published" if publish_directly else "create", None, query=params,
                               files=parts or None, overall_timeout=overall_timeout)

    def edit(self, upload: UploadLike, *, metadata: Mapping[str, object] | None = None,
             verify_only: bool = False, query: Mapping[str, object] | None = None, owner: str | None = None,
             entries: Sequence[str] | None = None, entries_key: str | None = None,
             extra_json: Mapping[str, object] | None = None) -> Upload:
        """``POST /uploads/{upload_id}/edit`` with a ``MetadataEditRequest`` body."""
        body = json_extension(extra_json, _EDIT_FIELDS)
        fields = {"metadata": metadata, "query": query, "owner": owner,
                  "entries": list(entries) if entries is not None else None, "entries_key": entries_key}
        body.update({k: dict(v) if isinstance(v, Mapping) else v for k, v in fields.items() if v is not None})
        body["verify_only"] = bool(verify_only)
        return self._write("edit", upload, body=body)

    def begin_process(self, upload: UploadLike) -> UploadPoller:
        return self._begin("process", upload)

    def stop_processing(self, upload: UploadLike) -> Upload:
        return self._write("stop_processing", upload)

    def begin_publish(self, upload: UploadLike, *, embargo_length: int | None = None) -> UploadPoller:
        months = _embargo(embargo_length)
        return self._begin("publish", upload, httpx.QueryParams({"embargo_length": months} if months is not None else {}))

    def lift_embargo(self, upload: UploadLike) -> Upload:
        return self._write("lift_embargo", upload)

    def delete(self, upload: UploadLike) -> Upload:
        """``DELETE /uploads/{upload_id}``; NOMAD allows this only for unpublished, idle uploads."""
        return self._write("delete", upload)

    def wait(self, upload: UploadLike) -> UploadPoller:
        """Return a poller for the upload's current processing."""
        return UploadPoller(lambda: self.get(upload), self.get(upload))

    def list_entries(self, upload: UploadLike, *, limit: int | None = None,
                     **paging: object) -> PagedList[UploadEntry]:
        unknown = set(paging) - _PAGING
        if unknown:
            raise ValueError(f"Unknown entry listing options: {', '.join(sorted(unknown))}.")
        path = {"upload_id": upload_id(upload)}
        return PagedList(lambda q: self._read("list_entries", UploadEntryPage, path, q), paging,
                         operation="uploads.list_entries", limit=limit)

    def get_entry(self, upload: UploadLike, entry_id: EntryLike) -> UploadEntry:
        path = {"upload_id": upload_id(upload), "entry_id": resource_id(entry_id, "entry_id")}
        return self._read("get_entry", UploadEntry, path)  # type: ignore[no-any-return]

    def download_bundle(self, upload: UploadLike, *, destination: str | PathLike[str],
                        include_raw_files: bool | None = None, include_archive_files: bool | None = None,
                        include_datasets: bool | None = None, include_schemas: bool | None = None,
                        replace_existing: bool = False, max_bytes: int | None = None,
                        overall_timeout: float | None = None) -> Path:
        """``GET /uploads/{upload_id}/bundle``: export the upload as a bundle zip for another deployment."""
        options = {"include_raw_files": include_raw_files, "include_archive_files": include_archive_files,
                   "include_datasets": include_datasets, "include_schemas": include_schemas}
        query = httpx.QueryParams({k: v for k, v in options.items() if v is not None})
        path = {"upload_id": upload_id(upload)}

        def stream(write: Callable[[bytes], object]) -> int:
            return call(self._pipeline, _OPS["download_bundle"], path=path, query=query, sink=write,  # type: ignore[no-any-return]
                        errors={404: UploadNotFoundError, 400: UploadRequestError},
                        max_bytes=max_bytes, overall_timeout=overall_timeout)

        saved, _ = write_file(destination, stream, replace_existing=replace_existing)
        return saved

    def import_bundle(self, *, file: str | PathLike[str], embargo_length: int | None = None,
                      overall_timeout: float | None = None) -> Upload:
        """``POST /uploads/bundle``: import a bundle zip as a new upload.

        NOMAD restricts this route to administrators and Oasis administrators, and
        lets non-administrators change only ``embargo_length``; the SDK sends nothing else.
        """
        months = _embargo(embargo_length)
        query = httpx.QueryParams({"embargo_length": months} if months is not None else {})
        with ExitStack() as stack:
            parts = multipart_files(stack, [file], extracted=True)
            return self._write("import_bundle", None, query=query, files=parts, overall_timeout=overall_timeout)

    def _begin(self, name: str, upload: UploadLike, query: httpx.QueryParams | None = None) -> UploadPoller:
        return UploadPoller(lambda: self.get(upload), self._write(name, upload, query=query))

    def _read(self, name: str, model: Any, path: Mapping[str, str] | None,
              query: httpx.QueryParams | None = None) -> Any:
        op = _OPS[name]
        data = call(self._pipeline, op, path=path, query=query, errors={404: UploadNotFoundError} if path else None)
        if model is Upload or model is UploadEntry:          # single records arrive in a ``data`` envelope
            data = data.get("data") if isinstance(data, dict) else None
        return parsed(model, data, op)

    def _write(self, name: str, upload: UploadLike | None, *, query: httpx.QueryParams | None = None,
               body: dict[str, object] | None = None, files: list[Any] | None = None,
               overall_timeout: float | None = None) -> Upload:
        path = None if upload is None else {"upload_id": upload_id(upload)}
        return send_upload_write(self._pipeline, _OPS[name], path, query=query, body=body, files=files,
                                 overall_timeout=overall_timeout)


__all__ = ["ProcessingState", "Upload", "UploadEntry", "UploadEntryPage", "UploadOperations", "UploadPage",
           "UploadPoller", "send_upload_write", "multipart_files", "upload_id"]
