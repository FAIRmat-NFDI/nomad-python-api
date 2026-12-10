"""``client.datasets``: NOMAD's ``/datasets`` routes. Records are NOMAD's own models, inherited."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import httpx

from ._core.values import DatasetLike, EntryLike, PagedList, query_value, resource_id
from .exceptions import DatasetNotFoundError, DatasetRequestError
from ._core.values import query_extension
from .rest import call, operation, parsed, record

_NOMAD = "nomad.app.v1.routers.datasets"
_FILTERS = {"dataset_id", "dataset_name", "user_id", "dataset_type", "doi", "prefix"}
_PAGING = {"page_size", "order_by", "order", "page_after_value", "page", "page_offset"}
_ERRORS = {400: DatasetRequestError, 409: DatasetRequestError, 422: DatasetRequestError}
_OPS = {name: operation(key, f"datasets.{name}", text) for name, key, text in (
    ("list", "datasets.get_datasets", "List datasets."),
    ("get", "datasets.get_dataset", "Get one dataset."),
    ("create", "datasets.post_datasets", "Create a dataset."),
    ("delete", "datasets.delete_dataset", "Delete a dataset without a DOI."),
    ("assign_doi", "datasets.assign_doi", "Assign a DOI to a dataset."),
)}


class Dataset(record(f"{_NOMAD}:Dataset", hidden={"user_id"})):   # type: ignore[misc]
    """A named, citable collection of entries: NOMAD's ``Dataset`` model."""

    entries: tuple[str, ...] | None = None    # NOMAD declares ``str``; the service returns entry IDs


class DatasetPage(record(f"{_NOMAD}:DatasetsResponse")):          # type: ignore[misc]
    """One page of ``GET /datasets``: NOMAD's ``DatasetsResponse``."""

    data: tuple[Dataset, ...] = ()

    @property
    def next_cursor(self) -> str | None:
        return self.pagination.next_page_after_value if self.pagination else None


def dataset_id(target: object) -> str:
    return resource_id(target, "dataset_id")


class DatasetOperations:
    """Typed calls that mirror NOMAD's ``/datasets`` routes one to one.

    Add entries to an existing dataset by editing the entries' ``datasets`` metadata:
    ``client.entries.edit(metadata={"datasets": {"add": [dataset_id]}}, entries=[...])``.
    """

    def __init__(self, pipeline: Any) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> Any:
        return _OPS[name].info

    def list(self, *, limit: int | None = None, extra_query: Mapping[str, object] | None = None,
             **filters: object) -> PagedList[Dataset]:
        """``GET /datasets`` with REST filters such as ``user_id``, ``dataset_name``, ``prefix``, ``doi``."""
        unknown = set(filters) - _FILTERS - _PAGING
        if unknown:
            raise ValueError(f"Unknown dataset listing options: {', '.join(sorted(unknown))}.")
        extra = query_extension(extra_query, _FILTERS | _PAGING)
        return PagedList(self._page, filters, operation="datasets.list", limit=limit, extra_query=extra)

    def get(self, dataset: DatasetLike) -> Dataset:
        return self._send("get", dataset)

    def create(self, *, dataset_name: str, dataset_type: str = "owned", entries: Sequence[EntryLike] | None = None,
               query: Any = None) -> Dataset:
        """``POST /datasets``: a new dataset, optionally with entries (by ID or by query)."""
        from .entries._operations import entry_id
        if not isinstance(dataset_name, str) or not dataset_name.strip():
            raise ValueError("dataset_name must be a nonempty string.")
        if dataset_type not in ("owned", "foreign"):
            raise ValueError("dataset_type must be 'owned' or 'foreign'.")
        body: dict[str, Any] = {"dataset_name": dataset_name, "dataset_type": dataset_type}
        if entries is not None:
            body["entries"] = [entry_id(e) for e in entries]
        if query is not None:
            body["query"] = query_value(query)
        return self._send("create", None, body=body)

    def delete(self, dataset: DatasetLike) -> Dataset:
        """``DELETE /datasets/{dataset_id}``; NOMAD refuses datasets that have a DOI."""
        return self._send("delete", dataset)

    def assign_doi(self, dataset: DatasetLike) -> Dataset:
        """``POST /datasets/{dataset_id}/action/doi``: register a DOI at DataCite.

        A DOI is permanent and public. NOMAD requires DataCite on the deployment, at
        least one entry, and that you own the dataset.
        """
        return self._send("assign_doi", dataset)

    def _page(self, query: httpx.QueryParams) -> DatasetPage:
        op = _OPS["list"]
        return parsed(DatasetPage, call(self._pipeline, op, query=query), op)

    def _send(self, name: str, dataset: DatasetLike | None, *, body: dict[str, Any] | None = None) -> Dataset:
        op = _OPS[name]
        path = None if dataset is None else {"dataset_id": dataset_id(dataset)}
        errors = {**_ERRORS, **({404: DatasetNotFoundError} if path else {})}
        data = call(self._pipeline, op, path=path, json_body=body, errors=errors)
        return parsed(Dataset, data.get("data") if isinstance(data, dict) else None, op)


__all__ = ["Dataset", "DatasetOperations", "DatasetPage", "dataset_id"]
