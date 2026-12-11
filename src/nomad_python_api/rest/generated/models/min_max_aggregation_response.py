from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="MinMaxAggregationResponse")


@_attrs_define
class MinMaxAggregationResponse:
    data: list[float | None]
    quantity: str
    """ The mandatory name of the quantity for the aggregation. Aggregations
    can only be computed for those search metadata that have discrete values;
    an aggregation buckets entries that have the same value for this quantity. """
    exclude_from_search: bool | Unset = False
    """ If set to true, top-level search criteria involving the aggregation quantity, will not
    be applied for this aggregation. Therefore, the aggregation will return all
    values for the quantity, even if the possible values where filtered by the query.

    There are two limitations. This is only supported with queries that start with a
    dictionary. It will not work for queries with a boolean operator. It can only
    exclude top-level criteria at the root of the query dictionary. Nested criteria,
    e.g. within complex and/or constructs, cannot be considered. Using this might also
    prohibit pagination with page_after_value on aggregations in the same request. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = []
        for data_item_data in self.data:
            data_item: float | None
            data_item = data_item_data
            data.append(data_item)

        quantity = self.quantity

        exclude_from_search = self.exclude_from_search

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "data": data,
                "quantity": quantity,
            }
        )
        if exclude_from_search is not UNSET:
            field_dict["exclude_from_search"] = exclude_from_search

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        data = []
        _data = d.pop("data")
        for data_item_data in _data:

            def _parse_data_item(data: object) -> float | None:
                if data is None:
                    return data
                return cast(float | None, data)

            data_item = _parse_data_item(data_item_data)

            data.append(data_item)

        quantity = d.pop("quantity")

        exclude_from_search = d.pop("exclude_from_search", UNSET)

        min_max_aggregation_response = cls(
            data=data,
            quantity=quantity,
            exclude_from_search=exclude_from_search,
        )

        min_max_aggregation_response.additional_properties = d
        return min_max_aggregation_response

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
