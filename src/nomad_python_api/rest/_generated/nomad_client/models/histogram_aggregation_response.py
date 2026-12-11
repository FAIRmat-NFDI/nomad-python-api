from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.bounds import Bounds
    from ..models.bucket import Bucket


T = TypeVar("T", bound="HistogramAggregationResponse")


@_attrs_define
class HistogramAggregationResponse:
    quantity: str
    """ The mandatory name of the quantity for the aggregation. Aggregations
    can only be computed for those search metadata that have discrete values;
    an aggregation buckets entries that have the same value for this quantity. """
    buckets: int | None | Unset = UNSET
    """ The number of buckets to use. Provide either this or the interval.
    The interval for the bucketing is automatically chosen to achieve
    the target number of buckets. Notice that for integer data types
    (int, long, date), the returned number of buckets may be smaller
    than the requested amount if the histogram range is smaller than
    the number of buckets. This setting will override the interval. """
    data: list[Bucket] | Unset = UNSET
    """ The aggregation data as a list. """
    exclude_from_search: bool | Unset = False
    """ If set to true, top-level search criteria involving the aggregation quantity, will not
    be applied for this aggregation. Therefore, the aggregation will return all
    values for the quantity, even if the possible values where filtered by the query.

    There are two limitations. This is only supported with queries that start with a
    dictionary. It will not work for queries with a boolean operator. It can only
    exclude top-level criteria at the root of the query dictionary. Nested criteria,
    e.g. within complex and/or constructs, cannot be considered. Using this might also
    prohibit pagination with page_after_value on aggregations in the same request. """
    extended_bounds: Bounds | None | Unset = UNSET
    interval: float | None | Unset = UNSET
    """ The histogram bucketing interval. Provide either this or the number
    of buckets. """
    metrics: list[str] | None | Unset = UNSET
    """ By default the returned aggregations will provide the number of entries for each
    value. You can add more metrics. For each metric an additional number will be
    provided for each value. Metrics are also based on search metadata. Depending on
    the metric the number will represent either a sum (`calculations` for the number
    of individual calculation in each code run) or an amount of different values
    (i.e. `materials` for the amount of different material hashes). """
    offset: float | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.bounds import Bounds

        quantity = self.quantity

        buckets: int | None | Unset
        if isinstance(self.buckets, Unset):
            buckets = UNSET
        else:
            buckets = self.buckets

        data: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.data, Unset):
            data = []
            for data_item_data in self.data:
                data_item = data_item_data.to_dict()
                data.append(data_item)

        exclude_from_search = self.exclude_from_search

        extended_bounds: dict[str, Any] | None | Unset
        if isinstance(self.extended_bounds, Unset):
            extended_bounds = UNSET
        elif isinstance(self.extended_bounds, Bounds):
            extended_bounds = self.extended_bounds.to_dict()
        else:
            extended_bounds = self.extended_bounds

        interval: float | None | Unset
        if isinstance(self.interval, Unset):
            interval = UNSET
        else:
            interval = self.interval

        metrics: list[str] | None | Unset
        if isinstance(self.metrics, Unset):
            metrics = UNSET
        elif isinstance(self.metrics, list):
            metrics = self.metrics

        else:
            metrics = self.metrics

        offset: float | None | Unset
        if isinstance(self.offset, Unset):
            offset = UNSET
        else:
            offset = self.offset

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "quantity": quantity,
            }
        )
        if buckets is not UNSET:
            field_dict["buckets"] = buckets
        if data is not UNSET:
            field_dict["data"] = data
        if exclude_from_search is not UNSET:
            field_dict["exclude_from_search"] = exclude_from_search
        if extended_bounds is not UNSET:
            field_dict["extended_bounds"] = extended_bounds
        if interval is not UNSET:
            field_dict["interval"] = interval
        if metrics is not UNSET:
            field_dict["metrics"] = metrics
        if offset is not UNSET:
            field_dict["offset"] = offset

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.bounds import Bounds
        from ..models.bucket import Bucket

        d = dict(src_dict)
        quantity = d.pop("quantity")

        def _parse_buckets(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        buckets = _parse_buckets(d.pop("buckets", UNSET))

        _data = d.pop("data", UNSET)
        data: list[Bucket] | Unset = UNSET
        if _data is not UNSET:
            data = []
            for data_item_data in _data:
                data_item = Bucket.from_dict(data_item_data)

                data.append(data_item)

        exclude_from_search = d.pop("exclude_from_search", UNSET)

        def _parse_extended_bounds(data: object) -> Bounds | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                extended_bounds_type_0 = Bounds.from_dict(data)

                return extended_bounds_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Bounds | None | Unset, data)

        extended_bounds = _parse_extended_bounds(d.pop("extended_bounds", UNSET))

        def _parse_interval(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        interval = _parse_interval(d.pop("interval", UNSET))

        def _parse_metrics(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                metrics_type_0 = cast(list[str], data)

                return metrics_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        metrics = _parse_metrics(d.pop("metrics", UNSET))

        def _parse_offset(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        offset = _parse_offset(d.pop("offset", UNSET))

        histogram_aggregation_response = cls(
            quantity=quantity,
            buckets=buckets,
            data=data,
            exclude_from_search=exclude_from_search,
            extended_bounds=extended_bounds,
            interval=interval,
            metrics=metrics,
            offset=offset,
        )

        histogram_aggregation_response.additional_properties = d
        return histogram_aggregation_response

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
