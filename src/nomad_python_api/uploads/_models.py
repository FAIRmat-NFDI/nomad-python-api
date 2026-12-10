"""Typed REST models for NOMAD uploads (shown as projects in the GUI)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ..identity.directory import Pagination

# NOMAD's ProcessStatus groups (nomad/models/common.py).
PROCESSING_STATUSES = frozenset({"PENDING", "RUNNING", "WAITING_FOR_RESULT"})


class ProcessingState(BaseModel):
    """Processing fields that NOMAD reports for both uploads and entries."""

    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)

    process_running: bool = False
    current_process: str | None = None
    process_status: str | None = None
    last_status_message: str | None = None
    errors: tuple[Any, ...] = ()
    warnings: tuple[Any, ...] = ()
    complete_time: datetime | None = None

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


class Upload(ProcessingState):
    """One upload as returned by ``GET /uploads/{upload_id}`` (``UploadProcData``)."""

    upload_id: str = Field(min_length=1)
    upload_name: str | None = None
    description: str | None = None
    upload_create_time: datetime | None = None
    main_author: str | None = None
    coauthors: tuple[str, ...] = ()
    coauthor_groups: tuple[str, ...] = ()
    reviewers: tuple[str, ...] = ()
    reviewer_groups: tuple[str, ...] = ()
    writers: tuple[str, ...] = ()
    writer_groups: tuple[str, ...] = ()
    viewers: tuple[str, ...] = ()
    viewer_groups: tuple[str, ...] = ()
    published: bool = False
    published_to: tuple[str, ...] = ()
    publish_time: datetime | None = None
    with_embargo: bool = False
    embargo_length: int = 0
    license: str | None = None
    doi: Any = None
    entries: int | None = None


class UploadEntry(ProcessingState):
    """One entry as seen from its upload (``EntryProcData``)."""

    entry_id: str = Field(min_length=1)
    upload_id: str = Field(min_length=1)
    mainfile: str
    mainfile_key: str | None = None
    parser_name: str | None = None
    entry_create_time: datetime | None = None
    entry_metadata: dict[str, Any] | None = None


class UploadPage(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)

    pagination: Pagination
    data: tuple[Upload, ...] = ()

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value


class UploadEntryPage(UploadPage):
    data: tuple[UploadEntry, ...] = ()  # type: ignore[assignment]
    processing_successful: int | None = None
    processing_failed: int | None = None
    upload: Upload | None = None
