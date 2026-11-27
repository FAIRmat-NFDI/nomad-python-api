"""REST-aligned operations for NOMAD uploads (``/uploads``)."""

from __future__ import annotations

import mimetypes
import re
import time
from collections.abc import Callable, Mapping, Sequence
from contextlib import ExitStack
from os import PathLike
from pathlib import Path

import httpx
from pydantic import BaseModel, ValidationError

from .._core._files import write_file
from .._core._lists import PagedList
from .._core._operation import Operation, OperationInfo
from .._core._paths import check_archive
from .._core._pipeline import RequestPipeline
from .._scopes import Scope
from ..exceptions import (
    DataWriteOutcomeUnknownError, HttpResponseError, InvalidResponseError, PoolTimeoutError,
    ProcessingTimeoutError, TransportError, UploadNotFoundError, UploadRequestError,
)
from ..identity._directory_support import json_extension, query_extension
from ._models import Upload, UploadEntry, UploadEntryPage, UploadPage

_ID = re.compile(r"[A-Za-z0-9_-]+")
_BASE, _ONE = "/uploads", "/uploads/{upload_id}"
_R, _W = frozenset({Scope.UPLOADS_READ}), frozenset({Scope.UPLOADS_WRITE})
_PROC, _PUB = frozenset({Scope.UPLOADS_PROCESS}), frozenset({Scope.UPLOADS_PUBLISH})
_EXPORT, _IMPORT = frozenset({Scope.UPLOADS_EXPORT}), frozenset({Scope.UPLOADS_IMPORT})


def _op(name: str, text: str, scopes: frozenset[Scope], method: str, path: str) -> Operation:
    return Operation(OperationInfo(f"uploads.{name}", text, scopes), method, path)


_OPS = {op.info.name.split(".", 1)[1]: op for op in (
    _op("list", "List your uploads.", _R, "GET", _BASE),
    _op("get", "Get one upload.", _R, "GET", _ONE),
    _op("create", "Create an upload, optionally with files.", _W, "POST", _BASE),
    _op("create_published", "Create an upload that publishes after processing.", _W | _PUB, "POST", _BASE),
    _op("edit", "Edit upload and entry metadata.", _W, "POST", _ONE + "/edit"),
    _op("process", "Process an upload.", _PROC, "POST", _ONE + "/action/process"),
    _op("stop_processing", "Stop processing an upload.", _PROC, "POST", _ONE + "/action/stop-processing"),
    _op("publish", "Publish an upload.", _PUB, "POST", _ONE + "/action/publish"),
    _op("lift_embargo", "Lift an upload's embargo.", _PUB, "POST", _ONE + "/action/lift-embargo"),
    _op("delete", "Delete an unpublished upload.", _W, "DELETE", _ONE),
    _op("list_entries", "List an upload's entries.", _R, "GET", _ONE + "/entries"),
    _op("get_entry", "Get one entry of an upload.", _R, "GET", _ONE + "/entries/{entry_id}"),
    _op("download_bundle", "Export an upload as a bundle zip.", _EXPORT, "GET", _ONE + "/bundle"),
    _op("import_bundle", "Import an upload bundle (administrators).", _IMPORT, "POST", _BASE + "/bundle"),
)}
_LIST_FILTERS = {"roles", "include_all", "upload_id", "doi", "upload_name", "is_processing",
                 "is_published", "process_status", "is_owned"}
_PAGING = {"page_size", "order_by", "order", "page_after_value", "page", "page_offset"}
_EDIT_FIELDS = {"metadata", "query", "owner", "entries", "entries_key", "verify_only"}


def upload_id(target: object) -> str:
    """Return the upload ID of an ``Upload`` or a validated ID string."""
    value = target.upload_id if isinstance(target, Upload) else target
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError("Supply an Upload or a valid upload ID.")
    return value


def _embargo(months: object) -> int | None:
    if months is not None and (type(months) is not int or not 0 <= months <= 36):
        raise ValueError("embargo_length must be a whole number of months from 0 to 36.")
    return months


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
        return PagedList(lambda q: self._page(_OPS["list"], q, UploadPage), filters,
                         operation="uploads.list", limit=limit, extra_query=extra)

    def get(self, upload: Upload | str) -> Upload:
        return self._read(_OPS["get"], {"upload_id": upload_id(upload)})

    def create(
        self, *, files: Sequence[str | PathLike[str]] = (), upload_name: str | None = None,
        embargo_length: int | None = None, publish_directly: bool = False,
        overall_timeout: float | None = None, extra_query: Mapping[str, object] | None = None,
    ) -> Upload:
        """``POST /uploads``: create an upload and stream the given files into it."""
        query = {"upload_name": upload_name, "embargo_length": _embargo(embargo_length),
                 "publish_directly": True if publish_directly else None}
        params = httpx.QueryParams({k: v for k, v in query.items() if v is not None}).merge(
            query_extension(extra_query, set(query) | {"local_path", "example_upload_id"}))
        operation = _OPS["create_published" if publish_directly else "create"]
        with ExitStack() as stack:
            parts = multipart_files(stack, files, extracted=True)   # NOMAD extracts zip/tar on create
            return self._write(operation, None, query=params, files=parts or None,
                               overall_timeout=overall_timeout)

    def edit(
        self, upload: Upload | str, *, metadata: Mapping[str, object] | None = None,
        verify_only: bool = False, query: Mapping[str, object] | None = None, owner: str | None = None,
        entries: Sequence[str] | None = None, entries_key: str | None = None,
        extra_json: Mapping[str, object] | None = None,
    ) -> Upload:
        """``POST /uploads/{upload_id}/edit`` with a ``MetadataEditRequest`` body."""
        body = json_extension(extra_json, _EDIT_FIELDS)
        fields = {"metadata": metadata, "query": query, "owner": owner,
                  "entries": list(entries) if entries is not None else None, "entries_key": entries_key}
        body.update({k: dict(v) if isinstance(v, Mapping) else v for k, v in fields.items() if v is not None})
        body["verify_only"] = bool(verify_only)
        return self._write(_OPS["edit"], upload, body=body)

    def begin_process(self, upload: Upload | str) -> UploadPoller:
        return self._begin(_OPS["process"], upload)

    def stop_processing(self, upload: Upload | str) -> Upload:
        return self._write(_OPS["stop_processing"], upload)

    def begin_publish(self, upload: Upload | str, *, embargo_length: int | None = None) -> UploadPoller:
        months = _embargo(embargo_length)
        query = httpx.QueryParams({"embargo_length": months} if months is not None else {})
        return self._begin(_OPS["publish"], upload, query=query)

    def lift_embargo(self, upload: Upload | str) -> Upload:
        return self._write(_OPS["lift_embargo"], upload)

    def delete(self, upload: Upload | str) -> Upload:
        """``DELETE /uploads/{upload_id}``; NOMAD allows this only for unpublished, idle uploads."""
        return self._write(_OPS["delete"], upload)

    def wait(self, upload: Upload | str) -> UploadPoller:
        """Return a poller for the upload's current processing."""
        return UploadPoller(lambda: self.get(upload), self.get(upload))

    def list_entries(self, upload: Upload | str, *, limit: int | None = None,
                     **paging: object) -> PagedList[UploadEntry]:
        unknown = set(paging) - _PAGING
        if unknown:
            raise ValueError(f"Unknown entry listing options: {', '.join(sorted(unknown))}.")
        path = {"upload_id": upload_id(upload)}
        return PagedList(lambda q: self._page(_OPS["list_entries"], q, UploadEntryPage, path), paging,
                         operation="uploads.list_entries", limit=limit)

    def get_entry(self, upload: Upload | str, entry_id: str) -> UploadEntry:
        if not isinstance(entry_id, str) or not _ID.fullmatch(entry_id):
            raise ValueError("Supply a valid entry ID.")
        data = self._send_read(_OPS["get_entry"], {"upload_id": upload_id(upload), "entry_id": entry_id})
        return _parse(UploadEntry, data.get("data") if isinstance(data, dict) else None, "uploads.get_entry")

    def download_bundle(
        self, upload: Upload | str, *, destination: str | PathLike[str], include_raw_files: bool | None = None,
        include_archive_files: bool | None = None, include_datasets: bool | None = None,
        include_schemas: bool | None = None, replace_existing: bool = False, max_bytes: int | None = None,
        overall_timeout: float | None = None,
    ) -> Path:
        """``GET /uploads/{upload_id}/bundle``: export the upload as a bundle zip for another deployment."""
        options = {"include_raw_files": include_raw_files, "include_archive_files": include_archive_files,
                   "include_datasets": include_datasets, "include_schemas": include_schemas}
        query = httpx.QueryParams({k: v for k, v in options.items() if v is not None})
        path = {"upload_id": upload_id(upload)}

        def stream(write: Callable[[bytes], object]) -> int:
            try:
                return self._pipeline.stream(_OPS["download_bundle"], sink=write, path_parameters=path,
                                             query=query, max_bytes=max_bytes, overall_timeout=overall_timeout)
            except HttpResponseError as error:
                if error.status_code == 404:
                    failure: Exception = UploadNotFoundError(error.operation, 404)
                elif error.status_code == 400:
                    failure = UploadRequestError(error.operation, 400)
                else:
                    raise
            raise failure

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
            return self._write(_OPS["import_bundle"], None, query=query, files=parts,
                               overall_timeout=overall_timeout)

    def _begin(self, operation: Operation, upload: Upload | str,
               query: httpx.QueryParams | None = None) -> UploadPoller:
        return UploadPoller(lambda: self.get(upload), self._write(operation, upload, query=query))

    def _page(self, operation: Operation, query: httpx.QueryParams, model: type[BaseModel],
              path: Mapping[str, str] | None = None) -> BaseModel:
        return _parse(model, self._send_read(operation, path, query), operation.info.name)

    def _read(self, operation: Operation, path: Mapping[str, str]) -> Upload:
        data = self._send_read(operation, path)
        return _parse(Upload, data.get("data") if isinstance(data, dict) else None, operation.info.name)

    def _send_read(self, operation: Operation, path: Mapping[str, str] | None,
                   query: httpx.QueryParams | None = None) -> object:
        try:
            return self._pipeline.send(operation, path_parameters=path, query=query)
        except HttpResponseError as error:
            if error.status_code != 404 or path is None:
                raise
            failure = UploadNotFoundError(error.operation, 404)
        raise failure

    def _write(self, operation: Operation, upload: Upload | str | None, *,
               query: httpx.QueryParams | None = None, body: dict[str, object] | None = None,
               files: list | None = None, overall_timeout: float | None = None) -> Upload:
        path = None if upload is None else {"upload_id": upload_id(upload)}
        return send_upload_write(self._pipeline, operation, path, query=query, body=body, files=files,
                                 overall_timeout=overall_timeout)


def send_upload_write(
    pipeline: RequestPipeline, operation: Operation, path: Mapping[str, str] | None, *,
    query: httpx.QueryParams | None = None, body: dict[str, object] | None = None,
    files: list | None = None, overall_timeout: float | None = None,
    not_found: type[HttpResponseError] = UploadNotFoundError,
) -> Upload:
    """Send a write that answers with an upload snapshot; never retry it."""
    failure: Exception
    try:
        data = pipeline.send(operation, path_parameters=path, query=query, json_body=body,
                             files=files, overall_timeout=overall_timeout)
    except PoolTimeoutError:
        raise
    except (TransportError, InvalidResponseError):
        failure = DataWriteOutcomeUnknownError(operation.info.name)
    except HttpResponseError as error:
        status = error.status_code
        if status == 404 and path is not None:
            failure = not_found(error.operation, status)
        elif status in (400, 409, 422):
            failure = UploadRequestError(error.operation, status)
        elif status >= 500 or 200 <= status < 300:
            failure = DataWriteOutcomeUnknownError(operation.info.name, status)
        else:
            raise
    else:
        try:
            return Upload.model_validate(data.get("data") if isinstance(data, dict) else None)
        except ValidationError:
            failure = DataWriteOutcomeUnknownError(operation.info.name, operation.success_status)
    raise failure


def multipart_files(stack: ExitStack, files: Sequence[str | PathLike[str]], *,
                    extracted: bool) -> list:
    """Open local files as multipart parts; check archives that NOMAD will extract."""
    parts = []
    for path in map(_regular_file, files):
        if extracted:
            check_archive(path)
        kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        parts.append(("file", (path.name, stack.enter_context(path.open("rb")), kind)))
    return parts


def _regular_file(value: str | PathLike[str]) -> Path:
    path = Path(value)
    if not path.is_file():
        raise ValueError(f"{path} is not a regular file.")
    return path


def _parse(model: type[BaseModel], data: object, operation: str):
    try:
        return model.model_validate(data)
    except ValidationError:
        pass
    raise InvalidResponseError(f"{operation} returned an invalid response.")
