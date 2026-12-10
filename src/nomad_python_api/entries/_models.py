"""Typed REST envelopes for NOMAD entries, metadata, archives, and entry raw files.

Metadata and archive content stay plain JSON dictionaries here, exactly as NOMAD
returns them. Typed views of that content belong to the data objects.
"""

from typing import Any

from pydantic import BaseModel, ConfigDict

from ..identity.directory import Pagination


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)


class _Paged(_Model):
    pagination: Pagination | None = None

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value if self.pagination else None


class EntryQueryPage(_Paged):
    """One page of ``POST /entries/query`` (``MetadataResponse``)."""

    owner: str | None = None
    data: tuple[dict[str, Any], ...] = ()
    aggregations: dict[str, Any] | None = None


class EntryMetadataResult(_Model):
    """``GET /entries/{entry_id}`` (``EntryMetadataResponse``)."""

    entry_id: str
    data: dict[str, Any]


class EntryArchive(_Model):
    """One entry's archive, or the requested part of it (``EntryArchive``)."""

    entry_id: str
    upload_id: str | None = None
    parser_name: str | None = None
    archive: dict[str, Any] = {}


class EntryArchivePage(_Paged):
    """One page of ``POST /entries/archive/query`` (``EntriesArchiveResponse``)."""

    owner: str | None = None
    data: tuple[EntryArchive, ...] = ()


class EntryRawFile(_Model):
    path: str
    size: int | None = None


class EntryRawFiles(_Model):
    """An entry's raw files: the mainfile first, then auxiliary files (``EntryRawDir``)."""

    entry_id: str
    upload_id: str | None = None
    mainfile: str | None = None
    mainfile_key: str | None = None
    files: tuple[EntryRawFile, ...] = ()


class EntryRawFilesPage(_Paged):
    """One page of ``POST /entries/rawdir/query`` (``EntriesRawDirResponse``)."""

    data: tuple[EntryRawFiles, ...] = ()


class EntryEditResult(_Model):
    """The echoed request of ``POST /entries/edit`` (``MetadataEditRequest``)."""

    owner: str | None = None
    query: Any = None
    metadata: dict[str, Any] | None = None
    entries: dict[str, dict[str, Any]] | None = None
    entries_key: str | None = None
    verify_only: bool | None = None
