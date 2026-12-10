"""``client.raw``: an upload's raw files (``/uploads/{upload_id}/raw…`` and ``/rawdir``).

Records are NOMAD's own raw-directory models, inherited; operations come from the generated
route manifest. The SDK adds path checks, byte ranges, size caps, and atomic downloads.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from contextlib import ExitStack
from os import PathLike
from pathlib import Path
from typing import Any

import httpx

from ._core.http import OperationInfo, RequestPipeline
from ._core.values import PagedList, UploadLike, query_extension, upload_path, write_file
from .exceptions import RawFileNotFoundError
from .rest import Pagination, call, empty_if_none, operation, parsed, record
from .uploads import Upload, multipart_files, send_upload_write, upload_id

_NOMAD = "nomad.app.v1.routers.uploads.models"
_OPS = {name: operation(f"uploads.{key}", f"raw.{name}", text) for name, key, text in (
    ("get_rawdir", "get_upload_rawdir_path", "Describe a raw file or list a folder."),
    ("download", "get_upload_raw_path", "Download a raw file, or a folder as zip."),
    ("download_upload", "get_upload_raw", "Download a published upload's raw files as zip."),
    ("upload_files", "put_upload_raw_path", "Upload files into a folder of the upload."),
    ("delete", "delete_upload_raw_path", "Delete a raw file or folder."),
    ("create_dir", "post_upload_raw_create_dir_path", "Create an empty folder."),
)}
_READ_LIMIT = 16 * 1024 * 1024


# ═══ records ══════════════════════════════════════════════════════════════════
class RawFileInfo(record(f"{_NOMAD}:RawDirFileMetadata")):                      # type: ignore[misc]
    """Metadata of one raw file (NOMAD's ``RawDirFileMetadata``)."""


class RawDirElement(record(f"{_NOMAD}:RawDirElementMetadata")):                 # type: ignore[misc]
    """One child of a folder listing (NOMAD's ``RawDirElementMetadata``)."""


class RawDirListing(record(f"{_NOMAD}:RawDirDirectoryMetadata")):               # type: ignore[misc]
    """A folder's metadata and one page of its children (NOMAD's ``RawDirDirectoryMetadata``)."""

    content: tuple[RawDirElement, ...] = ()
    _lists = empty_if_none("content")


class RawDirResponse(record(f"{_NOMAD}:RawDirResponse")):                       # type: ignore[misc]
    """``GET /uploads/{upload_id}/rawdir/{path}``: a file or a folder page (NOMAD's ``RawDirResponse``)."""

    file_metadata: RawFileInfo | None = None
    directory_metadata: RawDirListing | None = None
    pagination: Pagination | None = None

    @property
    def is_file(self) -> bool:
        return self.file_metadata is not None

    @property
    def data(self) -> tuple[RawDirElement, ...]:
        """The folder's children on this page (empty for a file)."""
        return self.directory_metadata.content if self.directory_metadata else ()

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value if self.pagination else None


# ═══ operations ═══════════════════════════════════════════════════════════════
def _query(**values: object) -> httpx.QueryParams:
    return httpx.QueryParams({key: value for key, value in values.items() if value is not None})


def _range_query(offset: int | None, length: int | None, decompress: bool | None) -> httpx.QueryParams:
    if offset is not None and (type(offset) is not int or offset < 0):
        raise ValueError("offset must be a nonnegative integer.")
    if length is not None and (type(length) is not int or length < 1):
        raise ValueError("length must be a positive integer.")
    return _query(offset=offset, length=length, decompress=decompress)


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
        return PagedList(lambda q: self._rawdir(params, q), options, operation="raw.get_rawdir",
                         limit=limit, extra_query=_query(include_entry_info=include_entry_info or None))

    def read_bytes(self, upload: UploadLike, path: str | Sequence[str], *, offset: int | None = None,
                   length: int | None = None, decompress: bool | None = None,
                   max_bytes: int = _READ_LIMIT, overall_timeout: float | None = None) -> bytes:
        """Return a raw file (or a byte range of it) in memory, capped by ``max_bytes``."""
        chunks: list[bytes] = []
        self._stream("download", self._path(upload, path), _range_query(offset, length, decompress),
                     chunks.append, max_bytes, overall_timeout)
        return b"".join(chunks)

    def download(self, upload: UploadLike, path: str | Sequence[str], *, destination: str | PathLike[str],
                 replace_existing: bool = False, offset: int | None = None, length: int | None = None,
                 decompress: bool | None = None, compress: bool | None = None, glob_pattern: str | None = None,
                 re_pattern: str | None = None, include_files: Sequence[str] | None = None,
                 max_bytes: int | None = None, overall_timeout: float | None = None) -> Path:
        """``GET /uploads/{upload_id}/raw/{path}`` streamed to ``destination``.

        A folder needs ``compress=True`` (NOMAD returns a zip). ``offset`` and
        ``length`` select a byte range of a single file.
        """
        if compress and (offset is not None or length is not None):
            raise ValueError("offset and length apply to single files, not compressed folders.")
        query = _range_query(offset, length, decompress).merge(_query(
            compress=compress, glob_pattern=glob_pattern, re_pattern=re_pattern,
            include_files=list(include_files) if include_files is not None else None))
        return self._to_file("download", self._path(upload, path), query, destination, replace_existing,
                             max_bytes, overall_timeout)

    def download_upload(self, upload: UploadLike, *, destination: str | PathLike[str],
                        replace_existing: bool = False, max_bytes: int | None = None,
                        overall_timeout: float | None = None) -> Path:
        """``GET /uploads/{upload_id}/raw``: the stored zip of a published upload."""
        return self._to_file("download_upload", {"upload_id": upload_id(upload)}, None, destination,
                             replace_existing, max_bytes, overall_timeout)

    def upload_files(self, upload: UploadLike, *, files: Sequence[str | PathLike[str]],
                     path: str | Sequence[str] = "", overwrite_if_exists: bool = True, auto_decompress: bool = True,
                     trigger_processing: bool = True, overall_timeout: float | None = None,
                     extra_query: Mapping[str, object] | None = None) -> Upload:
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
            return send_upload_write(self._pipeline, _OPS["upload_files"], self._path(upload, path, allow_root=True),
                                     query=query, files=parts, overall_timeout=overall_timeout,
                                     not_found=RawFileNotFoundError)

    def delete(self, upload: UploadLike, path: str | Sequence[str], *, trigger_processing: bool = True,
               delete_everything: bool = False) -> Upload:
        """``DELETE /uploads/{upload_id}/raw/{path}``; an empty path deletes all files.

        Deleting every file requires ``delete_everything=True``.
        """
        params = self._path(upload, path, allow_root=True)
        if not params["path"] and not delete_everything:
            raise ValueError("Pass delete_everything=True to delete every file in the upload.")
        return send_upload_write(self._pipeline, _OPS["delete"], params, not_found=RawFileNotFoundError,
                                 query=_query(trigger_processing=trigger_processing))

    def create_dir(self, upload: UploadLike, path: str | Sequence[str]) -> Upload:
        """``POST /uploads/{upload_id}/raw-create-dir/{path}``."""
        return send_upload_write(self._pipeline, _OPS["create_dir"], self._path(upload, path),
                                 not_found=RawFileNotFoundError)

    @staticmethod
    def _path(upload: UploadLike, path: str | Sequence[str], *, allow_root: bool = False) -> dict[str, str]:
        return {"upload_id": upload_id(upload), "path": upload_path(path, allow_root=allow_root)}

    def _rawdir(self, params: Mapping[str, str], query: httpx.QueryParams) -> RawDirResponse:
        op = _OPS["get_rawdir"]
        data = call(self._pipeline, op, path=params, query=query, errors={404: RawFileNotFoundError})
        return parsed(RawDirResponse, data, op)  # type: ignore[no-any-return]

    def _stream(self, name: str, params: Mapping[str, str], query: httpx.QueryParams | None,
                sink: Callable[[bytes], Any], max_bytes: int | None, overall_timeout: float | None) -> int:
        return call(self._pipeline, _OPS[name], path=params, query=query, sink=sink,  # type: ignore[no-any-return]
                    errors={404: RawFileNotFoundError}, max_bytes=max_bytes, overall_timeout=overall_timeout)

    def _to_file(self, name: str, params: Mapping[str, str], query: httpx.QueryParams | None,
                 destination: str | PathLike[str], replace_existing: bool, max_bytes: int | None,
                 overall_timeout: float | None) -> Path:
        path, _ = write_file(destination, lambda write: self._stream(
            name, params, query, write, max_bytes, overall_timeout), replace_existing=replace_existing)
        return path


__all__ = ["RawDirElement", "RawDirListing", "RawDirResponse", "RawFileInfo", "RawOperations"]
