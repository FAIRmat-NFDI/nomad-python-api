"""Typed REST models for an upload's raw files (``rawdir``)."""

from pydantic import BaseModel, ConfigDict

from ..identity.directory import Pagination


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)


class RawFileInfo(_Model):
    """Metadata of one raw file (``RawDirFileMetadata``)."""

    name: str
    size: int | None = None
    entry_id: str | None = None
    parser_name: str | None = None


class RawDirElement(RawFileInfo):
    """One child of a folder listing (``RawDirElementMetadata``)."""

    is_file: bool


class RawDirListing(_Model):
    """A folder's metadata and one page of its children (``RawDirDirectoryMetadata``)."""

    name: str
    size: int | None = None
    content: tuple[RawDirElement, ...] = ()


class RawDirResponse(_Model):
    """``GET /uploads/{upload_id}/rawdir/{path}``: a file or a folder page."""

    path: str
    access: str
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
