"""Typed REST models for NOMAD datasets."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from ..identity._paging import Pagination


class Dataset(BaseModel):
    """A named, citable collection of entries (``Dataset``)."""

    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)

    dataset_id: str
    dataset_name: str | None = None
    user_id: str | None = None
    doi: str | None = None
    pid: str | None = None
    dataset_create_time: datetime | None = None
    dataset_modified_time: datetime | None = None
    dataset_type: Literal["owned", "foreign"] | None = None
    query: dict[str, Any] | None = None
    entries: tuple[str, ...] | None = None


class DatasetPage(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)

    pagination: Pagination | None = None
    data: tuple[Dataset, ...] = ()

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value if self.pagination else None
