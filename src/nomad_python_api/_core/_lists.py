"""A reusable lazy, cursor-paged list for REST listings."""

from collections.abc import Callable, Iterator, Mapping
from typing import Generic, Protocol, TypeVar

import httpx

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
