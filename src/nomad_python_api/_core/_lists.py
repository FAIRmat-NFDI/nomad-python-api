"""A reusable lazy, cursor-paged list for REST listings."""

from collections.abc import Callable, Iterator, Mapping
from typing import Generic, Protocol, TypeVar

import httpx

from ..exceptions import InvalidResponseError
from ..identity._paging import POSITIONS, iter_pages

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
