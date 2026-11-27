"""REST-aligned operations for NOMAD datasets (``/datasets``)."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

import httpx
from pydantic import ValidationError

from .._core._lists import PagedList
from .._core._operation import Operation, OperationInfo
from .._core._pipeline import RequestPipeline
from .._scopes import Scope
from ..exceptions import (
    DataWriteOutcomeUnknownError, DatasetNotFoundError, DatasetRequestError, HttpResponseError,
    InvalidResponseError, PoolTimeoutError, TransportError,
)
from ..identity._directory_support import query_extension
from ._models import Dataset, DatasetPage

_ID = re.compile(r"[A-Za-z0-9_-]+")
_ONE = "/datasets/{dataset_id}"
_FILTERS = {"dataset_id", "dataset_name", "user_id", "dataset_type", "doi", "prefix"}
_PAGING = {"page_size", "order_by", "order", "page_after_value", "page", "page_offset"}


def _op(name: str, text: str, scope: Scope, method: str, path: str) -> Operation:
    return Operation(OperationInfo(f"datasets.{name}", text, frozenset({scope})), method, path)


_OPS = {op.info.name.split(".", 1)[1]: op for op in (
    _op("list", "List datasets.", Scope.DATASETS_READ, "GET", "/datasets"),
    _op("get", "Get one dataset.", Scope.DATASETS_READ, "GET", _ONE),
    _op("create", "Create a dataset.", Scope.DATASETS_WRITE, "POST", "/datasets"),
    _op("delete", "Delete a dataset without a DOI.", Scope.DATASETS_DELETE, "DELETE", _ONE),
    _op("assign_doi", "Assign a DOI to a dataset.", Scope.DATASETS_ASSIGN_DOI, "POST", _ONE + "/action/doi"),
)}


def dataset_id(target: object) -> str:
    value = target.dataset_id if isinstance(target, Dataset) else target
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError("Supply a Dataset or a valid dataset ID.")
    return value


class DatasetOperations:
    """Typed calls that mirror NOMAD's ``/datasets`` REST operations one to one.

    Add entries to an existing dataset by editing the entries' ``datasets`` metadata:
    ``client.entries.edit(metadata={"datasets": {"add": [dataset_id]}}, entries=[...])``.
    """

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> OperationInfo:
        return _OPS[name].info

    def list(self, *, limit: int | None = None, extra_query: Mapping[str, object] | None = None,
             **filters: object) -> PagedList[Dataset]:
        """``GET /datasets`` with REST filters such as ``user_id``, ``dataset_name``, ``prefix``, ``doi``."""
        unknown = set(filters) - _FILTERS - _PAGING
        if unknown:
            raise ValueError(f"Unknown dataset listing options: {', '.join(sorted(unknown))}.")
        extra = query_extension(extra_query, _FILTERS | _PAGING)
        return PagedList(self._page, filters, operation="datasets.list", limit=limit, extra_query=extra)

    def get(self, dataset: Dataset | str) -> Dataset:
        return self._send(_OPS["get"], dataset)

    def create(self, *, dataset_name: str, dataset_type: str = "owned", entries: Sequence[str] | None = None,
               query: Mapping[str, Any] | None = None) -> Dataset:
        """``POST /datasets``: a new dataset, optionally with entries (by ID or by query)."""
        if not isinstance(dataset_name, str) or not dataset_name.strip():
            raise ValueError("dataset_name must be a nonempty string.")
        if dataset_type not in ("owned", "foreign"):
            raise ValueError("dataset_type must be 'owned' or 'foreign'.")
        body: dict[str, Any] = {"dataset_name": dataset_name, "dataset_type": dataset_type}
        if entries is not None:
            body["entries"] = [getattr(e, "entry_id", e) for e in entries]
        if query is not None:
            body["query"] = dict(query)
        return self._send(_OPS["create"], None, body=body, write=True)

    def delete(self, dataset: Dataset | str) -> Dataset:
        """``DELETE /datasets/{dataset_id}``; NOMAD refuses datasets that have a DOI."""
        return self._send(_OPS["delete"], dataset, write=True)

    def assign_doi(self, dataset: Dataset | str) -> Dataset:
        """``POST /datasets/{dataset_id}/action/doi``: register a DOI at DataCite.

        A DOI is permanent and public. NOMAD requires DataCite on the deployment, at
        least one entry, and that you own the dataset.
        """
        return self._send(_OPS["assign_doi"], dataset, write=True)

    def _page(self, query: httpx.QueryParams) -> DatasetPage:
        data = self._pipeline.send(_OPS["list"], query=query)
        try:
            return DatasetPage.model_validate(data)
        except ValidationError:
            pass
        raise InvalidResponseError("datasets.list returned an invalid response.")

    def _send(self, operation: Operation, dataset: Dataset | str | None, *, body: dict[str, Any] | None = None,
              write: bool = False) -> Dataset:
        path = None if dataset is None else {"dataset_id": dataset_id(dataset)}
        failure: Exception
        try:
            data = self._pipeline.send(operation, path_parameters=path, json_body=body)
        except PoolTimeoutError:
            raise
        except (TransportError, InvalidResponseError):
            if not write:
                raise
            failure = DataWriteOutcomeUnknownError(operation.info.name)
        except HttpResponseError as error:
            status = error.status_code
            if status == 404 and path is not None:
                failure = DatasetNotFoundError(error.operation, status)
            elif status in (400, 409, 422):
                failure = DatasetRequestError(error.operation, status)
            elif write and (status >= 500 or 200 <= status < 300):
                failure = DataWriteOutcomeUnknownError(operation.info.name, status)
            else:
                raise
        else:
            try:
                return Dataset.model_validate(data.get("data") if isinstance(data, dict) else None)
            except ValidationError:
                failure = (DataWriteOutcomeUnknownError(operation.info.name, operation.success_status) if write
                           else InvalidResponseError(f"{operation.info.name} returned an invalid response."))
        raise failure
