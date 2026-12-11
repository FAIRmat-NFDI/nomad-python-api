from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.statistics_aggregation_response_data_type_0 import (
        StatisticsAggregationResponseDataType0,
    )


T = TypeVar("T", bound="StatisticsAggregationResponse")


@_attrs_define
class StatisticsAggregationResponse:
    data: None | StatisticsAggregationResponseDataType0 | Unset = UNSET
    metrics: list[str] | None | Unset = UNSET
    """ A list of search quantities to act as metrics on all data. Depending on
    the metric the number will represent either a sum (`calculations` for the number
    of individual calculation in each code run) or an amount (cardinality) of
    different values (i.e. `materials` for the amount of different material hashes). """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.statistics_aggregation_response_data_type_0 import (
            StatisticsAggregationResponseDataType0,
        )

        data: dict[str, Any] | None | Unset
        if isinstance(self.data, Unset):
            data = UNSET
        elif isinstance(self.data, StatisticsAggregationResponseDataType0):
            data = self.data.to_dict()
        else:
            data = self.data

        metrics: list[str] | None | Unset
        if isinstance(self.metrics, Unset):
            metrics = UNSET
        elif isinstance(self.metrics, list):
            metrics = self.metrics

        else:
            metrics = self.metrics

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if data is not UNSET:
            field_dict["data"] = data
        if metrics is not UNSET:
            field_dict["metrics"] = metrics

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.statistics_aggregation_response_data_type_0 import (
            StatisticsAggregationResponseDataType0,
        )

        d = dict(src_dict)

        def _parse_data(
            data: object,
        ) -> None | StatisticsAggregationResponseDataType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                data_type_0 = StatisticsAggregationResponseDataType0.from_dict(data)

                return data_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | StatisticsAggregationResponseDataType0 | Unset, data)

        data = _parse_data(d.pop("data", UNSET))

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

        statistics_aggregation_response = cls(
            data=data,
            metrics=metrics,
        )

        statistics_aggregation_response.additional_properties = d
        return statistics_aggregation_response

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
