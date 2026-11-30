"""REST-aligned operations for an upload's raw files (``/uploads/{upload_id}/raw…``)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from contextlib import ExitStack
from os import PathLike
from pathlib import Path

import httpx
from pydantic import ValidationError

from .._core._files import write_file
from .._core._ids import UploadLike
from .._core._lists import PagedList
from .._core._operation import Operation, OperationInfo
from .._core._paths import upload_path
from .._core._pipeline import RequestPipeline
from .._scopes import Scope
from ..exceptions import HttpResponseError, InvalidResponseError, RawFileNotFoundError
from ..identity._directory_support import query_extension
from ..uploads._models import Upload
from ..uploads._operations import multipart_files, send_upload_write, upload_id
from ._models import RawDirElement, RawDirResponse

_R, _W = frozenset({Scope.UPLOADS_READ}), frozenset({Scope.UPLOADS_WRITE})
_FILE = frozenset({"path"})
_ONE = "/uploads/{upload_id}"
_READ_LIMIT = 16 * 1024 * 1024


def _op(name: str, text: str, scopes: frozenset[Scope], method: str, path: str) -> Operation:
    return Operation(OperationInfo(f"raw.{name}", text, scopes), method, path,
                     file_path_parameters=_FILE if "{path}" in path else frozenset())


_OPS = {op.info.name.split(".", 1)[1]: op for op in (
    _op("get_rawdir", "Describe a raw file or list a folder.", _R, "GET", _ONE + "/rawdir/{path}"),
    _op("download", "Download a raw file, or a folder as zip.", _R, "GET", _ONE + "/raw/{path}"),
    _op("download_upload", "Download a published upload's raw files as zip.", _R, "GET", _ONE + "/raw"),
    _op("upload_files", "Upload files into a folder of the upload.", _W, "PUT", _ONE + "/raw/{path}"),
    _op("delete", "Delete a raw file or folder.", _W, "DELETE", _ONE + "/raw/{path}"),
    _op("create_dir", "Create an empty folder.", _W, "POST", _ONE + "/raw-create-dir/{path}"),
)}


def _query(**values: object) -> httpx.QueryParams:
    return httpx.QueryParams({key: value for key, value in values.items() if value is not None})


class RawOperations:
    """Typed calls that mirror NOMAD's raw-file REST operations one to one."""

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> OperationInfo:
        return _OPS[name].info

    def get_rawdir(self, upload: UploadLike, path: str | Sequence[str] = "", *,
                   include_entry_info: bool = False, page_size: int | None = None,
                   page_after_value: str | None = None) -> RawDirResponse:
        """``GET /uploads/{upload_id}/rawdir/{path}``: one file, or one page of a folder."""
        query = _query(include_entry_info=include_entry_info or None, page_size=page_size,
                       page_after_value=page_after_value)
        return self._rawdir(self._path(upload, path, allow_root=True), query)

    def list_dir(self, upload: UploadLike, path: str | Sequence[str] = "", *,
                 include_entry_info: bool = False, limit: int | None = None,
                 page_size: int | None = None) -> PagedList[RawDirElement]:
        """Lazily iterate a folder's children across all pages."""
        params = self._path(upload, path, allow_root=True)
        options = {"page_size": page_size} if page_size is not None else {}
        extra = _query(include_entry_info=include_entry_info or None)
        return PagedList(lambda q: self._rawdir(params, q), options, operation="raw.get_rawdir",
                         limit=limit, extra_query=extra)

    def read_bytes(self, upload: UploadLike, path: str | Sequence[str], *, offset: int | None = None,
                   length: int | None = None, decompress: bool | None = None,
                   max_bytes: int = _READ_LIMIT, overall_timeout: float | None = None) -> bytes:
        """Return a raw file (or a byte range of it) in memory, capped by ``max_bytes``."""
        chunks: list[bytes] = []
        self._stream("download", self._path(upload, path), _range_query(offset, length, decompress),
                     chunks.append, max_bytes, overall_timeout)
        return b"".join(chunks)

    def download(
        self, upload: UploadLike, path: str | Sequence[str], *, destination: str | PathLike[str],
        replace_existing: bool = False, offset: int | None = None, length: int | None = None,
        decompress: bool | None = None, compress: bool | None = None, glob_pattern: str | None = None,
        re_pattern: str | None = None, include_files: Sequence[str] | None = None,
        max_bytes: int | None = None, overall_timeout: float | None = None,
    ) -> Path:
        """``GET /uploads/{upload_id}/raw/{path}`` streamed to ``destination``.

        A folder needs ``compress=True`` (NOMAD returns a zip). ``offset`` and
        ``length`` select a byte range of a single file.
        """
        if compress and (offset is not None or length is not None):
            raise ValueError("offset and length apply to single files, not compressed folders.")
        query = _range_query(offset, length, decompress).merge(_query(
            compress=compress, glob_pattern=glob_pattern, re_pattern=re_pattern,
            include_files=list(include_files) if include_files is not None else None))
        params = self._path(upload, path)
        return self._to_file("download", params, query, destination, replace_existing, max_bytes,
                             overall_timeout)

    def download_upload(self, upload: UploadLike, *, destination: str | PathLike[str],
                        replace_existing: bool = False, max_bytes: int | None = None,
                        overall_timeout: float | None = None) -> Path:
        """``GET /uploads/{upload_id}/raw``: the stored zip of a published upload."""
        return self._to_file("download_upload", {"upload_id": upload_id(upload)}, None, destination,
                             replace_existing, max_bytes, overall_timeout)

    def upload_files(
        self, upload: UploadLike, *, files: Sequence[str | PathLike[str]],
        path: str | Sequence[str] = "", overwrite_if_exists: bool = True, auto_decompress: bool = True,
        trigger_processing: bool = True, overall_timeout: float | None = None,
        extra_query: Mapping[str, object] | None = None,
    ) -> Upload:
        """``PUT /uploads/{upload_id}/raw/{path}``: stream files into the folder ``path``.

        Zip and tar files are extracted and merged by NOMAD when ``auto_decompress``
        is true, so they are checked locally for unsafe member paths first.
        """
        if not files:
            raise ValueError("Name at least one file to upload.")
        query = _query(overwrite_if_exists=overwrite_if_exists, auto_decompress=auto_decompress,
                       trigger_processing=trigger_processing).merge(query_extension(
            extra_query, {"overwrite_if_exists", "auto_decompress", "trigger_processing", "file_name",
                          "local_path", "wait_for_processing", "include_archive"}))
        with ExitStack() as stack:
            parts = multipart_files(stack, files, extracted=auto_decompress)
            return send_upload_write(self._pipeline, _OPS["upload_files"],
                                     self._path(upload, path, allow_root=True), query=query, files=parts,
                                     overall_timeout=overall_timeout, not_found=RawFileNotFoundError)

    def delete(self, upload: UploadLike, path: str | Sequence[str], *, trigger_processing: bool = True,
               delete_everything: bool = False) -> Upload:
        """``DELETE /uploads/{upload_id}/raw/{path}``; an empty path deletes all files.

        Deleting every file requires ``delete_everything=True``.
        """
        params = self._path(upload, path, allow_root=True)
        if not params["path"] and not delete_everything:
            raise ValueError("Pass delete_everything=True to delete every file in the upload.")
        return send_upload_write(self._pipeline, _OPS["delete"], params,
                                 query=_query(trigger_processing=trigger_processing),
                                 not_found=RawFileNotFoundError)

    def create_dir(self, upload: UploadLike, path: str | Sequence[str]) -> Upload:
        """``POST /uploads/{upload_id}/raw-create-dir/{path}``."""
        return send_upload_write(self._pipeline, _OPS["create_dir"], self._path(upload, path),
                                 not_found=RawFileNotFoundError)

    @staticmethod
    def _path(upload: UploadLike, path: str | Sequence[str], *, allow_root: bool = False) -> dict[str, str]:
        return {"upload_id": upload_id(upload), "path": upload_path(path, allow_root=allow_root)}

    def _rawdir(self, params: Mapping[str, str], query: httpx.QueryParams) -> RawDirResponse:
        try:
            data = self._pipeline.send(_OPS["get_rawdir"], path_parameters=params, query=query)
        except HttpResponseError as error:
            if error.status_code != 404:
                raise
            failure: Exception = RawFileNotFoundError(error.operation, 404)
        else:
            try:
                return RawDirResponse.model_validate(data)
            except ValidationError:
                failure = InvalidResponseError("raw.get_rawdir returned an invalid response.")
        raise failure

    def _stream(self, name: str, params: Mapping[str, str], query: httpx.QueryParams | None,
                sink: Callable[[bytes], object], max_bytes: int | None, overall_timeout: float | None) -> int:
        try:
            return self._pipeline.stream(_OPS[name], sink=sink, path_parameters=params, query=query,
                                         max_bytes=max_bytes, overall_timeout=overall_timeout)
        except HttpResponseError as error:
            if error.status_code != 404:
                raise
            failure = RawFileNotFoundError(error.operation, 404)
        raise failure

    def _to_file(self, name: str, params: Mapping[str, str], query: httpx.QueryParams | None,
                 destination: str | PathLike[str], replace_existing: bool, max_bytes: int | None,
                 overall_timeout: float | None) -> Path:
        path, _ = write_file(destination, lambda write: self._stream(
            name, params, query, write, max_bytes, overall_timeout), replace_existing=replace_existing)
        return path


def _range_query(offset: int | None, length: int | None, decompress: bool | None) -> httpx.QueryParams:
    if offset is not None and (type(offset) is not int or offset < 0):
        raise ValueError("offset must be a nonnegative integer.")
    if length is not None and (type(length) is not int or length < 1):
        raise ValueError("length must be a positive integer.")
    return _query(offset=offset, length=length, decompress=decompress)
