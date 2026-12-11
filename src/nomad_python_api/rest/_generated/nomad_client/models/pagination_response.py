from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.direction import Direction, check_direction
from ..types import UNSET, Unset

T = TypeVar("T", bound="PaginationResponse")


@_attrs_define
class PaginationResponse:
    total: int
    """ The total number of results that fit the given query. This is independent of
    any pagination and aggregations. """
    first_page_url: None | str | Unset = UNSET
    """ The url to get the first page. Only applicable for GET requests. """
    next_page_after_value: None | str | Unset = UNSET
    """ The *next* value to be used as `page_after_value` in a follow up requests, to get
    the next page of results. If no more results are available, `next_page_after_value`
    will not be set. """
    next_page_url: None | str | Unset = UNSET
    """ The url to get the next page. Only applicable for GET requests. """
    order: Direction | None | Unset = "asc"
    """ The ordering direction of the results based on `order_by`. Its either
    ascending `asc` or descending `desc`. Default is `asc`. """
    order_by: None | str | Unset = UNSET
    """ The results are ordered by the values of this field. If omitted, default
    ordering is applied. """
    page: int | None | Unset = UNSET
    """ The number of the page (1-based). When provided in a request, this attribute
    can be used instead of `page_after_value` to jump to a particular results page.

    **NOTE #1**: the option to request pages by submitting the `page` number is
    limited. There are api calls where this attribute cannot be used for indexing,
    or where it can only be used partially. **If you want to just iterate through
    all the results, always use the `page_after_value` and `next_page_after_value`!**

    **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used. """
    page_after_value: None | str | Unset = UNSET
    """ This attribute defines the position after which the page begins, and is used
    to navigate through the total list of results.

    When requesting the first page, no value should be provided for
    `page_after_value`. Each response will contain a value `next_page_after_value`,
    which can be used to obtain the next page (by setting `page_after_value` in
    your next request to this value).

    The field is encoded as a string, and the format of `page_after_value` and
    `next_page_after_value` depends on which API method is used.

    Some API functions additionally allows a simplified navigation, by specifying
    the page number in the key `page`. It is however always possible to use
    `page_after_value` and `next_page_after_value` to iterate through the results. """
    page_offset: int | None | Unset = UNSET
    """ The number of skipped entries. When provided in a request, this attribute
    can be used instead of `page_after_value` to jump to a particular results page.

    **NOTE #1**: the option to request pages by submitting the `page_offset` number is
    limited. There are api calls where this attribute cannot be used for indexing,
    or where it can only be used partially. **If you want to just iterate through
    all the results, always use the `page_after_value` and `next_page_after_value`!**

    **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used. """
    page_size: int | None | Unset = 10
    """ The page size, e.g. the maximum number of items contained in one response.
    A `page_size` of 0 will return no results. """
    page_url: None | str | Unset = UNSET
    """ The url of the current page. Only applicable for GET requests. """
    prev_page_url: None | str | Unset = UNSET
    """ The url to get the previous page. **NOTE:** Only applicable for some API methods,
    (namely, where indexing by `page` is possible), and only for GET requests. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        total = self.total

        first_page_url: None | str | Unset
        if isinstance(self.first_page_url, Unset):
            first_page_url = UNSET
        else:
            first_page_url = self.first_page_url

        next_page_after_value: None | str | Unset
        if isinstance(self.next_page_after_value, Unset):
            next_page_after_value = UNSET
        else:
            next_page_after_value = self.next_page_after_value

        next_page_url: None | str | Unset
        if isinstance(self.next_page_url, Unset):
            next_page_url = UNSET
        else:
            next_page_url = self.next_page_url

        order: None | str | Unset
        if isinstance(self.order, Unset):
            order = UNSET
        elif isinstance(self.order, str):
            order = self.order
        else:
            order = self.order

        order_by: None | str | Unset
        if isinstance(self.order_by, Unset):
            order_by = UNSET
        else:
            order_by = self.order_by

        page: int | None | Unset
        if isinstance(self.page, Unset):
            page = UNSET
        else:
            page = self.page

        page_after_value: None | str | Unset
        if isinstance(self.page_after_value, Unset):
            page_after_value = UNSET
        else:
            page_after_value = self.page_after_value

        page_offset: int | None | Unset
        if isinstance(self.page_offset, Unset):
            page_offset = UNSET
        else:
            page_offset = self.page_offset

        page_size: int | None | Unset
        if isinstance(self.page_size, Unset):
            page_size = UNSET
        else:
            page_size = self.page_size

        page_url: None | str | Unset
        if isinstance(self.page_url, Unset):
            page_url = UNSET
        else:
            page_url = self.page_url

        prev_page_url: None | str | Unset
        if isinstance(self.prev_page_url, Unset):
            prev_page_url = UNSET
        else:
            prev_page_url = self.prev_page_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "total": total,
            }
        )
        if first_page_url is not UNSET:
            field_dict["first_page_url"] = first_page_url
        if next_page_after_value is not UNSET:
            field_dict["next_page_after_value"] = next_page_after_value
        if next_page_url is not UNSET:
            field_dict["next_page_url"] = next_page_url
        if order is not UNSET:
            field_dict["order"] = order
        if order_by is not UNSET:
            field_dict["order_by"] = order_by
        if page is not UNSET:
            field_dict["page"] = page
        if page_after_value is not UNSET:
            field_dict["page_after_value"] = page_after_value
        if page_offset is not UNSET:
            field_dict["page_offset"] = page_offset
        if page_size is not UNSET:
            field_dict["page_size"] = page_size
        if page_url is not UNSET:
            field_dict["page_url"] = page_url
        if prev_page_url is not UNSET:
            field_dict["prev_page_url"] = prev_page_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        total = d.pop("total")

        def _parse_first_page_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        first_page_url = _parse_first_page_url(d.pop("first_page_url", UNSET))

        def _parse_next_page_after_value(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        next_page_after_value = _parse_next_page_after_value(
            d.pop("next_page_after_value", UNSET)
        )

        def _parse_next_page_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        next_page_url = _parse_next_page_url(d.pop("next_page_url", UNSET))

        def _parse_order(data: object) -> Direction | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                order_type_0 = check_direction(data)

                return order_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Direction | None | Unset, data)

        order = _parse_order(d.pop("order", UNSET))

        def _parse_order_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        order_by = _parse_order_by(d.pop("order_by", UNSET))

        def _parse_page(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        page = _parse_page(d.pop("page", UNSET))

        def _parse_page_after_value(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        page_after_value = _parse_page_after_value(d.pop("page_after_value", UNSET))

        def _parse_page_offset(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        page_offset = _parse_page_offset(d.pop("page_offset", UNSET))

        def _parse_page_size(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        page_size = _parse_page_size(d.pop("page_size", UNSET))

        def _parse_page_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        page_url = _parse_page_url(d.pop("page_url", UNSET))

        def _parse_prev_page_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        prev_page_url = _parse_prev_page_url(d.pop("prev_page_url", UNSET))

        pagination_response = cls(
            total=total,
            first_page_url=first_page_url,
            next_page_after_value=next_page_after_value,
            next_page_url=next_page_url,
            order=order,
            order_by=order_by,
            page=page,
            page_after_value=page_after_value,
            page_offset=page_offset,
            page_size=page_size,
            page_url=page_url,
            prev_page_url=prev_page_url,
        )

        pagination_response.additional_properties = d
        return pagination_response

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
