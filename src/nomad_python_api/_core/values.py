"""Value helpers shared by the features: resource IDs and references, typed inputs, upload-relative paths, atomic file writes, and paged lists."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from collections.abc import Mapping
from typing import Any, Protocol, Union
from collections.abc import Mapping, Sequence
from typing import Any
import stat
import tarfile
import zipfile
from collections.abc import Sequence
from pathlib import Path
import os
import tempfile
from collections.abc import Callable
from contextlib import suppress
from os import PathLike
from typing import TypeVar
from collections.abc import Callable, Iterator, Mapping
from typing import Generic, Protocol, TypeVar
import httpx
from ..exceptions import InvalidResponseError

# ── paging and extension fields shared by every listing ───────────────────────

POSITIONS = ("page_after_value", "page", "page_offset")
_RESERVED_EXTRA = {"authorization", "access_token", "token", "raw_token", "extra_json", "extra_query"}
_PageT = TypeVar("_PageT")


def iter_pages(fetch: Callable[[httpx.QueryParams], Any], params: dict[str, object],
               extra: httpx.QueryParams, *, operation: str) -> Iterator[Any]:
    """Follow ``next_page_after_value`` until the last page; a repeated cursor is an invalid reply."""
    params = dict(params)
    seen = {params.get("page_after_value")}
    while True:
        page = fetch(httpx.QueryParams(params).merge(extra))
        cursor = page.next_cursor
        if cursor and cursor in seen:
            raise InvalidResponseError(f"{operation} received a repeated continuation token.")
        yield page
        if not cursor or params.get("page_size") == 0:
            return
        seen.add(cursor)
        params.pop("page", None)
        params.pop("page_offset", None)
        params["page_after_value"] = cursor


def with_cursor(params: dict[str, object], cursor: str | None, *, resource: str) -> dict[str, object]:
    if cursor is None:
        return params
    if not isinstance(cursor, str) or not cursor:
        raise ValueError("Supply a nonempty continuation token.")
    if any(key in params for key in POSITIONS):
        raise ValueError(f"Choose a continuation token or a {resource} pagination position.")
    return params | {"page_after_value": cursor}


def extra_fields(values: Mapping[str, object] | None, reserved: set[str], *, option: str) -> dict[str, object]:
    """Custom fields an Oasis adds; documented and secret-bearing names are refused."""
    if values is None:
        return {}
    if not isinstance(values, Mapping) or any(
            not isinstance(key, str) or not key or key.lower() in reserved | _RESERVED_EXTRA for key in values):
        raise ValueError(f"{option} must contain only custom fields.")
    return dict(values)


def json_extension(values: Mapping[str, object] | None, reserved: set[str]) -> dict[str, object]:
    fields = extra_fields(values, reserved, option="extra_json")
    try:
        return json.loads(json.dumps(fields, allow_nan=False))  # type: ignore[no-any-return]
    except (TypeError, ValueError, RecursionError):
        raise ValueError("extra_json must contain JSON-compatible values.") from None


def query_extension(values: Mapping[str, object] | None, reserved: set[str]) -> httpx.QueryParams:
    fields = extra_fields(values, reserved, option="extra_query")
    if isinstance(values, httpx.QueryParams):
        return values
    try:
        return httpx.QueryParams(fields)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        raise ValueError("extra_query must contain serializable query values.") from None



_ID_TEXT = r"[A-Za-z0-9_-]+"
_PATTERN = re.compile(rf"^(?:nomad:)?/uploads/(?P<upload>{_ID_TEXT})(?:/archive/(?P<entry>{_ID_TEXT}))?(?P<fragment>#.*)?$")


@dataclass(frozen=True)
class Reference:
    upload_id: str
    entry_id: str | None = None
    fragment: str | None = None

    @classmethod
    def parse(cls, value: str) -> Reference:
        match = _PATTERN.match(value) if isinstance(value, str) else None
        if match is None:
            raise ValueError(
                f"{value!r} is not a NOMAD reference. Use 'nomad:/uploads/<upload_id>' or "
                "'nomad:/uploads/<upload_id>/archive/<entry_id>'."
            )
        return cls(match["upload"], match["entry"], match["fragment"] or None)

    def __str__(self) -> str:
        text = f"nomad:/uploads/{self.upload_id}"
        if self.entry_id:
            text += f"/archive/{self.entry_id}"
        return text + (self.fragment or "")


class HasUploadId(Protocol):
    """Anything with an ``upload_id``: ``Upload``, ``UploadEntry``, ``Project``, …"""

    @property
    def upload_id(self) -> str: ...


class HasEntryId(Protocol):
    """Anything with an ``entry_id``: ``Entry``, ``UploadEntry``, search results as models, …"""

    @property
    def entry_id(self) -> str: ...


class HasDatasetId(Protocol):
    """Anything with a ``dataset_id``: the ``Dataset`` record or object."""

    @property
    def dataset_id(self) -> str: ...


# The forms every resource parameter accepts (see the "Accepted inputs" reference).
UploadLike = Union[str, HasUploadId, Mapping[str, Any]]
EntryLike = Union[str, HasEntryId, Mapping[str, Any]]
DatasetLike = Union[str, HasDatasetId, Mapping[str, Any]]

_ID = re.compile(r"[A-Za-z0-9_-]+")
_FORMS = {
    "upload_id": "an upload ID, an Upload, a Project, a 'nomad:/uploads/<id>' reference, or {'upload_id': ...}",
    "entry_id": "an entry ID, an Entry, a 'nomad:/uploads/<id>/archive/<entry_id>' reference, or {'entry_id': ...}",
    "dataset_id": "a dataset ID, a Dataset, or {'dataset_id': ...}",
}


def resource_id(target: object, key: str) -> str:
    """Return the ``key`` (``upload_id``, ``entry_id``, ``dataset_id``) of ``target``."""
    if isinstance(target, Mapping):
        value = target.get(key)
    elif isinstance(target, str) and target.startswith(("nomad:", "/uploads/")):
        value = _from_reference(target, key)
    elif isinstance(target, str):
        value = target
    else:
        value = getattr(target, key, None)
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError(f"Supply {_FORMS[key]}.")
    return value


def _from_reference(text: str, key: str) -> str:
    ref = Reference.parse(text)
    if ref.fragment:
        raise ValueError(f"{text!r} points inside an archive; pass the entry or project reference.")
    if key == "upload_id":
        if ref.entry_id:
            raise ValueError(f"{text!r} names an entry; for the project use 'nomad:/uploads/{ref.upload_id}'.")
        return ref.upload_id
    if key == "entry_id":
        if not ref.entry_id:
            raise ValueError(f"{text!r} names a project; pass an entry reference or entry ID.")
        return ref.entry_id
    raise ValueError("Datasets have no nomad: reference; pass the dataset ID.")


def query_value(query: Any) -> dict[str, Any] | None:
    """A search query from a ``Condition``, an ``EntryQuery``, or a dict."""
    if query is None:
        return None
    if isinstance(query, Mapping):
        return dict(query)
    inner = getattr(query, "query", None)
    if isinstance(inner, Mapping):
        return dict(inner)
    raise TypeError("query= takes a condition (F.x == …), a query (Entries(…).filter(…)), or a dict.")


def metadata_required(required: Any) -> dict[str, Any] | None:
    """Which metadata fields to return, from fields (``[F.entry_id, F.mainfile]``) or a dict."""
    if required is None:
        return None
    if isinstance(required, Mapping):
        return dict(required)
    items = [required] if hasattr(required, "path") else required
    if isinstance(items, Sequence) and not isinstance(items, (str, bytes)):
        paths = [item.path if hasattr(item, "path") else item for item in items]
        if all(isinstance(p, str) and p for p in paths):
            return {"include": paths}
    raise TypeError("required= takes fields ([F.entry_id, F.results.material]) or a dict.")


def archive_required(required: Any) -> Mapping[str, Any] | str:
    """Which archive branches to return, from ``A`` selections, ``"*"``, or a dict."""
    if required == "*":
        return "*"
    if isinstance(required, Mapping):
        return dict(required)
    selection = getattr(required, "required", None)
    if selection is not None:
        return selection
    if isinstance(required, Sequence) and not isinstance(required, (str, bytes)) and required:
        merged: Any = None
        for item in required:
            part = archive_required(item)
            merged = part if merged is None else merge_required(merged, part)
        return merged
    raise ValueError("required must select archive sections, e.g. A.results.material, {'results': '*'}, "
                     "or '*' for all.")


def order_value(order_by: Any) -> str | None:
    """A sort field from ``F.…`` or its dotted name."""
    if order_by is None or isinstance(order_by, str):
        return order_by
    path = getattr(order_by, "path", None)
    if isinstance(path, str):
        return path
    raise TypeError("order_by= takes a field (F.entry_create_time) or its dotted name.")


def merge_required(a: Any, b: Any) -> Any:
    """Combine two ``required`` selections; ``"*"`` covers everything below it."""
    if a == "*" or b == "*":
        return "*"
    merged = dict(a)
    for key, value in b.items():
        merged[key] = merge_required(merged[key], value) if key in merged else value
    return merged


_MAX_MEMBERS = 200_000
_TAR_SUFFIXES = (".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tbz2", ".tar.xz", ".txz")


def upload_path(value: str | Sequence[str], *, allow_root: bool = False) -> str:
    """Return a normalised upload-relative path such as ``relax/OUTCAR``.

    Accepts ``"relax/OUTCAR"``, ``"/relax//OUTCAR/"``, or ``("relax", "OUTCAR")``.
    Rejects ``.`` and ``..`` segments, backslashes, and control characters, so a
    path can never leave the upload.
    """
    if isinstance(value, str):
        segments = value.split("/")
    elif isinstance(value, Sequence) and all(isinstance(part, str) and "/" not in part for part in value):
        segments = list(value)
    else:
        raise TypeError("Use a path string like 'relax/OUTCAR' or a tuple of names like ('relax', 'OUTCAR').")
    parts = [part for part in segments if part]
    for part in parts:
        if part in (".", "..") or "\\" in part or not part.isprintable():
            raise ValueError(f"Unsafe upload path segment {part!r}: use '/' between plain names.")
    if not parts and not allow_root:
        raise ValueError("Name a file or folder inside the upload.")
    return "/".join(parts)


def _unsafe(name: str) -> bool:
    parts = name.replace("\\", "/").split("/")
    return name.startswith(("/", "\\")) or (len(name) > 1 and name[1] == ":") or ".." in parts


def check_archive(path: Path) -> None:
    """Refuse zip or tar files whose members could escape their folder when extracted."""
    name = path.name.lower()
    if name.endswith(".zip"):
        with zipfile.ZipFile(path) as archive:
            members = archive.infolist()
            if len(members) > _MAX_MEMBERS:
                raise ValueError(f"{path.name} has more than {_MAX_MEMBERS} members.")
            for info in members:
                if _unsafe(info.filename) or stat.S_ISLNK(info.external_attr >> 16):
                    raise ValueError(f"{path.name} contains an unsafe member {info.filename!r}.")
    elif name.endswith(_TAR_SUFFIXES):
        with tarfile.open(path) as archive:
            for count, member in enumerate(archive, 1):
                if count > _MAX_MEMBERS:
                    raise ValueError(f"{path.name} has more than {_MAX_MEMBERS} members.")
                if _unsafe(member.name) or not (member.isfile() or member.isdir()):
                    raise ValueError(f"{path.name} contains an unsafe or special member {member.name!r}.")


_T = TypeVar("_T")


def write_file(
    destination: str | PathLike[str],
    writer: Callable[[Callable[[bytes], object]], _T],
    *,
    replace_existing: bool,
) -> tuple[Path, _T]:
    """Write a download atomically and return the final path and the writer's result.

    The data goes to a temporary file in the destination folder and is moved into
    place only after ``writer`` finishes. An existing file is kept unless
    ``replace_existing`` is true. Partial files are always removed on failure.
    """
    path = Path(destination)
    if path.is_dir():
        raise IsADirectoryError(f"{path} is a folder. Choose a file path for the download.")
    if not replace_existing and path.exists():
        raise FileExistsError(f"{path} exists. Pass replace_existing=True to replace it.")
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".part")
    try:
        with os.fdopen(handle, "wb") as file:
            result = writer(file.write)
        if replace_existing:
            os.replace(temporary, path)
        else:
            _move_without_replacing(temporary, path)
    except BaseException:
        with suppress(FileNotFoundError):
            os.unlink(temporary)
        raise
    return path, result


def _move_without_replacing(temporary: str, path: Path) -> None:
    try:
        os.link(temporary, path)          # atomic: fails if the target appeared meanwhile
    except FileExistsError:
        raise FileExistsError(f"{path} exists. Pass replace_existing=True to replace it.") from None
    except OSError:
        try:
            reservation = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise FileExistsError(f"{path} exists. Pass replace_existing=True to replace it.") from None
        os.close(reservation)
        try:
            os.replace(temporary, path)
        except BaseException:
            with suppress(FileNotFoundError):
                os.unlink(path)
            raise
        return
    os.unlink(temporary)


_Item = TypeVar("_Item")


class _Page(Protocol[_Item]):  # type: ignore[misc]
    data: tuple[_Item, ...]

    @property
    def next_cursor(self) -> str | None: ...


class PagedList(Generic[_Item]):
    """Iterate a NOMAD listing page by page, fetching only when iterated.

    ``limit`` caps the number of items. :meth:`pages` exposes the raw pages,
    including pagination totals.
    """

    def __init__(
        self, fetch: Callable[[httpx.QueryParams], "_Page[_Item]"], params: Mapping[str, object],
        *, operation: str, limit: int | None = None, extra_query: httpx.QueryParams | None = None,
    ) -> None:
        if limit is not None and (type(limit) is not int or limit < 0):
            raise ValueError("limit must be a nonnegative integer.")
        if sum(key in params for key in POSITIONS) > 1:
            raise ValueError("Choose one pagination position.")
        self._fetch = fetch
        self._params = dict(params)
        self._operation = operation
        self._limit = limit
        self._extra = extra_query or httpx.QueryParams()

    def pages(self) -> Iterator["_Page[_Item]"]:
        return iter_pages(self._fetch, self._params, self._extra, operation=self._operation)

    def __iter__(self) -> Iterator[_Item]:
        count = 0
        for page in self.pages():
            for item in page.data:
                if self._limit is not None and count >= self._limit:
                    return
                yield item
                count += 1


class BodyPagedList(Generic[_Item]):
    """Iterate a NOMAD POST query whose pagination lives in the JSON body.

    Each page sends ``body`` with ``pagination.page_after_value`` set to the
    previous page's cursor. A repeated cursor stops with an error.
    """

    def __init__(self, fetch: Callable[[dict[str, object]], "_Page[_Item]"], body: Mapping[str, object],
                 *, operation: str, limit: int | None = None) -> None:
        if limit is not None and (type(limit) is not int or limit < 0):
            raise ValueError("limit must be a nonnegative integer.")
        self._fetch, self._body, self._operation, self._limit = fetch, dict(body), operation, limit

    def pages(self) -> Iterator["_Page[_Item]"]:
        body = dict(self._body)
        pagination = dict(body.get("pagination") or {})
        seen = {pagination.get("page_after_value")}
        while True:
            page = self._fetch(body | {"pagination": pagination} if pagination else body)
            yield page
            cursor = page.next_cursor
            if not cursor or pagination.get("page_size") == 0:
                return
            if cursor in seen:
                raise InvalidResponseError(f"{self._operation} received a repeated continuation token.")
            seen.add(cursor)
            pagination = {k: v for k, v in pagination.items() if k not in ("page", "page_offset")}
            pagination["page_after_value"] = cursor

    def __iter__(self) -> Iterator[_Item]:
        count = 0
        for page in self.pages():
            for item in page.data:
                if self._limit is not None and count >= self._limit:
                    return
                yield item
                count += 1
