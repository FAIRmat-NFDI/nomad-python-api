from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.bucket import Bucket


T = TypeVar("T", bound="DateHistogramAggregationResponse")


@_attrs_define
class DateHistogramAggregationResponse:
    quantity: str
    """ The mandatory name of the quantity for the aggregation. Aggregations
    can only be computed for those search metadata that have discrete values;
    an aggregation buckets entries that have the same value for this quantity. """
    calendar_interval: None | str | Unset = UNSET
    """ The calendar interval for the date histogram (e.g. 1s, 1m, 1h, 1d, 1w, 1M, 1q, 1y).
    Only one of calendar_interval or fixed_interval can be given. """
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
    fixed_interval: None | str | Unset = UNSET
    """ The fixed interval for the date histogram (e.g. 10m, 2h, 30s).
    Only one of calendar_interval or fixed_interval can be given. """
    interval: None | str | Unset = UNSET
    """ The date histogram bucketing interval. Deprecated, use calendar_interval
    or fixed_interval instead. """
    metrics: list[str] | None | Unset = UNSET
    """ By default the returned aggregations will provide the number of entries for each
    value. You can add more metrics. For each metric an additional number will be
    provided for each value. Metrics are also based on search metadata. Depending on
    the metric the number will represent either a sum (`calculations` for the number
    of individual calculation in each code run) or an amount of different values
    (i.e. `materials` for the amount of different material hashes). """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        quantity = self.quantity

        calendar_interval: None | str | Unset
        if isinstance(self.calendar_interval, Unset):
            calendar_interval = UNSET
        else:
            calendar_interval = self.calendar_interval

        data: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.data, Unset):
            data = []
            for data_item_data in self.data:
                data_item = data_item_data.to_dict()
                data.append(data_item)

        exclude_from_search = self.exclude_from_search

        fixed_interval: None | str | Unset
        if isinstance(self.fixed_interval, Unset):
            fixed_interval = UNSET
        else:
            fixed_interval = self.fixed_interval

        interval: None | str | Unset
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

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "quantity": quantity,
            }
        )
        if calendar_interval is not UNSET:
            field_dict["calendar_interval"] = calendar_interval
        if data is not UNSET:
            field_dict["data"] = data
        if exclude_from_search is not UNSET:
            field_dict["exclude_from_search"] = exclude_from_search
        if fixed_interval is not UNSET:
            field_dict["fixed_interval"] = fixed_interval
        if interval is not UNSET:
            field_dict["interval"] = interval
        if metrics is not UNSET:
            field_dict["metrics"] = metrics

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.bucket import Bucket

        d = dict(src_dict)
        quantity = d.pop("quantity")

        def _parse_calendar_interval(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        calendar_interval = _parse_calendar_interval(d.pop("calendar_interval", UNSET))

        _data = d.pop("data", UNSET)
        data: list[Bucket] | Unset = UNSET
        if _data is not UNSET:
            data = []
            for data_item_data in _data:
                data_item = Bucket.from_dict(data_item_data)

                data.append(data_item)

        exclude_from_search = d.pop("exclude_from_search", UNSET)

        def _parse_fixed_interval(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        fixed_interval = _parse_fixed_interval(d.pop("fixed_interval", UNSET))

        def _parse_interval(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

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

        date_histogram_aggregation_response = cls(
            quantity=quantity,
            calendar_interval=calendar_interval,
            data=data,
            exclude_from_search=exclude_from_search,
            fixed_interval=fixed_interval,
            interval=interval,
            metrics=metrics,
        )

        date_histogram_aggregation_response.additional_properties = d
        return date_histogram_aggregation_response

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
