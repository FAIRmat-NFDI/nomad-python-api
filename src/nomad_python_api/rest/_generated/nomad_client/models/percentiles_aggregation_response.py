from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.percentiles_data import PercentilesData


T = TypeVar("T", bound="PercentilesAggregationResponse")


@_attrs_define
class PercentilesAggregationResponse:
    quantity: str
    """ The mandatory name of the quantity for the aggregation. Aggregations
    can only be computed for those search metadata that have discrete values;
    an aggregation buckets entries that have the same value for this quantity. """
    data: list[PercentilesData] | None | Unset = UNSET
    exclude_from_search: bool | Unset = False
    """ If set to true, top-level search criteria involving the aggregation quantity, will not
    be applied for this aggregation. Therefore, the aggregation will return all
    values for the quantity, even if the possible values where filtered by the query.

    There are two limitations. This is only supported with queries that start with a
    dictionary. It will not work for queries with a boolean operator. It can only
    exclude top-level criteria at the root of the query dictionary. Nested criteria,
    e.g. within complex and/or constructs, cannot be considered. Using this might also
    prohibit pagination with page_after_value on aggregations in the same request. """
    group_by: None | str | Unset = UNSET
    """ An optional categorical quantity to group by. When provided, separate
    percentiles are returned for each distinct value of this quantity. When
    not provided, a single set of percentiles is returned for the entire
    dataset. """
    group_by_size: int | Unset = 10
    """ The maximum number of groups to return when group_by is used. Defaults
    to 10. """
    percents: list[float] | Unset = UNSET
    """ The percentile values to compute. Each value must be between 0 and 100.
    Defaults to [0, 25, 50, 75, 100]. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        quantity = self.quantity

        data: list[dict[str, Any]] | None | Unset
        if isinstance(self.data, Unset):
            data = UNSET
        elif isinstance(self.data, list):
            data = []
            for data_type_0_item_data in self.data:
                data_type_0_item = data_type_0_item_data.to_dict()
                data.append(data_type_0_item)

        else:
            data = self.data

        exclude_from_search = self.exclude_from_search

        group_by: None | str | Unset
        if isinstance(self.group_by, Unset):
            group_by = UNSET
        else:
            group_by = self.group_by

        group_by_size = self.group_by_size

        percents: list[float] | Unset = UNSET
        if not isinstance(self.percents, Unset):
            percents = self.percents

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "quantity": quantity,
            }
        )
        if data is not UNSET:
            field_dict["data"] = data
        if exclude_from_search is not UNSET:
            field_dict["exclude_from_search"] = exclude_from_search
        if group_by is not UNSET:
            field_dict["group_by"] = group_by
        if group_by_size is not UNSET:
            field_dict["group_by_size"] = group_by_size
        if percents is not UNSET:
            field_dict["percents"] = percents

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.percentiles_data import PercentilesData

        d = dict(src_dict)
        quantity = d.pop("quantity")

        def _parse_data(data: object) -> list[PercentilesData] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                data_type_0 = []
                _data_type_0 = data
                for data_type_0_item_data in _data_type_0:
                    data_type_0_item = PercentilesData.from_dict(data_type_0_item_data)

                    data_type_0.append(data_type_0_item)

                return data_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[PercentilesData] | None | Unset, data)

        data = _parse_data(d.pop("data", UNSET))

        exclude_from_search = d.pop("exclude_from_search", UNSET)

        def _parse_group_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        group_by = _parse_group_by(d.pop("group_by", UNSET))

        group_by_size = d.pop("group_by_size", UNSET)

        percents = cast(list[float], d.pop("percents", UNSET))

        percentiles_aggregation_response = cls(
            quantity=quantity,
            data=data,
            exclude_from_search=exclude_from_search,
            group_by=group_by,
            group_by_size=group_by_size,
            percents=percents,
        )

        percentiles_aggregation_response.additional_properties = d
        return percentiles_aggregation_response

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
