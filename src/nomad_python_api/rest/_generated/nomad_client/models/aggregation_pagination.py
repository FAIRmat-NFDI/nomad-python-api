from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.direction import Direction, check_direction
from ..types import UNSET, Unset

T = TypeVar("T", bound="AggregationPagination")


@_attrs_define
class AggregationPagination:
    order: Direction | None | Unset = "asc"
    """ The ordering direction of the results based on `order_by`. Its either
    ascending `asc` or descending `desc`. Default is `asc`. """
    order_by: None | str | Unset = UNSET
    """ Either the string "count", "value", or the name of a quantity. If omitted the buckets
    will be ordered by the item "count".

    If you provide a quantity, all items
    in a bucket must have the same value for this quantity. For example, aggregating
    entries on `upload_id` and ordering with the buckets by `upload_create_time` is fine,
    because all entries in an upload have the same `upload_create_time`. The API cannot
    check this rule and the results will be unpredictable.

    If you want to order by the bucket values, you can either use "value" or use
    the aggregation quantity to `order_by`. The result will be the same, because
    the bucket values are the quantity values. """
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
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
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

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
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

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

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

        aggregation_pagination = cls(
            order=order,
            order_by=order_by,
            page=page,
            page_after_value=page_after_value,
            page_offset=page_offset,
            page_size=page_size,
        )

        aggregation_pagination.additional_properties = d
        return aggregation_pagination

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
