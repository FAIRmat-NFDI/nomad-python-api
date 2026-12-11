from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.auto_date_histogram_aggregation_response import (
        AutoDateHistogramAggregationResponse,
    )
    from ..models.date_histogram_aggregation_response import (
        DateHistogramAggregationResponse,
    )
    from ..models.histogram_aggregation_response import HistogramAggregationResponse
    from ..models.min_max_aggregation_response import MinMaxAggregationResponse
    from ..models.percentiles_aggregation_response import PercentilesAggregationResponse
    from ..models.statistics_aggregation_response import StatisticsAggregationResponse
    from ..models.terms_aggregation_response import TermsAggregationResponse


T = TypeVar("T", bound="AggregationResponse")


@_attrs_define
class AggregationResponse:
    auto_date_histogram: AutoDateHistogramAggregationResponse | None | Unset = UNSET
    date_histogram: DateHistogramAggregationResponse | None | Unset = UNSET
    histogram: HistogramAggregationResponse | None | Unset = UNSET
    min_max: MinMaxAggregationResponse | None | Unset = UNSET
    percentiles: None | PercentilesAggregationResponse | Unset = UNSET
    statistics: None | StatisticsAggregationResponse | Unset = UNSET
    terms: None | TermsAggregationResponse | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.auto_date_histogram_aggregation_response import (
            AutoDateHistogramAggregationResponse,
        )
        from ..models.date_histogram_aggregation_response import (
            DateHistogramAggregationResponse,
        )
        from ..models.histogram_aggregation_response import HistogramAggregationResponse
        from ..models.min_max_aggregation_response import MinMaxAggregationResponse
        from ..models.percentiles_aggregation_response import (
            PercentilesAggregationResponse,
        )
        from ..models.statistics_aggregation_response import (
            StatisticsAggregationResponse,
        )
        from ..models.terms_aggregation_response import TermsAggregationResponse

        auto_date_histogram: dict[str, Any] | None | Unset
        if isinstance(self.auto_date_histogram, Unset):
            auto_date_histogram = UNSET
        elif isinstance(self.auto_date_histogram, AutoDateHistogramAggregationResponse):
            auto_date_histogram = self.auto_date_histogram.to_dict()
        else:
            auto_date_histogram = self.auto_date_histogram

        date_histogram: dict[str, Any] | None | Unset
        if isinstance(self.date_histogram, Unset):
            date_histogram = UNSET
        elif isinstance(self.date_histogram, DateHistogramAggregationResponse):
            date_histogram = self.date_histogram.to_dict()
        else:
            date_histogram = self.date_histogram

        histogram: dict[str, Any] | None | Unset
        if isinstance(self.histogram, Unset):
            histogram = UNSET
        elif isinstance(self.histogram, HistogramAggregationResponse):
            histogram = self.histogram.to_dict()
        else:
            histogram = self.histogram

        min_max: dict[str, Any] | None | Unset
        if isinstance(self.min_max, Unset):
            min_max = UNSET
        elif isinstance(self.min_max, MinMaxAggregationResponse):
            min_max = self.min_max.to_dict()
        else:
            min_max = self.min_max

        percentiles: dict[str, Any] | None | Unset
        if isinstance(self.percentiles, Unset):
            percentiles = UNSET
        elif isinstance(self.percentiles, PercentilesAggregationResponse):
            percentiles = self.percentiles.to_dict()
        else:
            percentiles = self.percentiles

        statistics: dict[str, Any] | None | Unset
        if isinstance(self.statistics, Unset):
            statistics = UNSET
        elif isinstance(self.statistics, StatisticsAggregationResponse):
            statistics = self.statistics.to_dict()
        else:
            statistics = self.statistics

        terms: dict[str, Any] | None | Unset
        if isinstance(self.terms, Unset):
            terms = UNSET
        elif isinstance(self.terms, TermsAggregationResponse):
            terms = self.terms.to_dict()
        else:
            terms = self.terms

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if auto_date_histogram is not UNSET:
            field_dict["auto_date_histogram"] = auto_date_histogram
        if date_histogram is not UNSET:
            field_dict["date_histogram"] = date_histogram
        if histogram is not UNSET:
            field_dict["histogram"] = histogram
        if min_max is not UNSET:
            field_dict["min_max"] = min_max
        if percentiles is not UNSET:
            field_dict["percentiles"] = percentiles
        if statistics is not UNSET:
            field_dict["statistics"] = statistics
        if terms is not UNSET:
            field_dict["terms"] = terms

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.auto_date_histogram_aggregation_response import (
            AutoDateHistogramAggregationResponse,
        )
        from ..models.date_histogram_aggregation_response import (
            DateHistogramAggregationResponse,
        )
        from ..models.histogram_aggregation_response import HistogramAggregationResponse
        from ..models.min_max_aggregation_response import MinMaxAggregationResponse
        from ..models.percentiles_aggregation_response import (
            PercentilesAggregationResponse,
        )
        from ..models.statistics_aggregation_response import (
            StatisticsAggregationResponse,
        )
        from ..models.terms_aggregation_response import TermsAggregationResponse

        d = dict(src_dict)

        def _parse_auto_date_histogram(
            data: object,
        ) -> AutoDateHistogramAggregationResponse | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                auto_date_histogram_type_0 = (
                    AutoDateHistogramAggregationResponse.from_dict(data)
                )

                return auto_date_histogram_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AutoDateHistogramAggregationResponse | None | Unset, data)

        auto_date_histogram = _parse_auto_date_histogram(
            d.pop("auto_date_histogram", UNSET)
        )

        def _parse_date_histogram(
            data: object,
        ) -> DateHistogramAggregationResponse | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                date_histogram_type_0 = DateHistogramAggregationResponse.from_dict(data)

                return date_histogram_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DateHistogramAggregationResponse | None | Unset, data)

        date_histogram = _parse_date_histogram(d.pop("date_histogram", UNSET))

        def _parse_histogram(
            data: object,
        ) -> HistogramAggregationResponse | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                histogram_type_0 = HistogramAggregationResponse.from_dict(data)

                return histogram_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(HistogramAggregationResponse | None | Unset, data)

        histogram = _parse_histogram(d.pop("histogram", UNSET))

        def _parse_min_max(data: object) -> MinMaxAggregationResponse | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                min_max_type_0 = MinMaxAggregationResponse.from_dict(data)

                return min_max_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MinMaxAggregationResponse | None | Unset, data)

        min_max = _parse_min_max(d.pop("min_max", UNSET))

        def _parse_percentiles(
            data: object,
        ) -> None | PercentilesAggregationResponse | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                percentiles_type_0 = PercentilesAggregationResponse.from_dict(data)

                return percentiles_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PercentilesAggregationResponse | Unset, data)

        percentiles = _parse_percentiles(d.pop("percentiles", UNSET))

        def _parse_statistics(
            data: object,
        ) -> None | StatisticsAggregationResponse | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                statistics_type_0 = StatisticsAggregationResponse.from_dict(data)

                return statistics_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | StatisticsAggregationResponse | Unset, data)

        statistics = _parse_statistics(d.pop("statistics", UNSET))

        def _parse_terms(data: object) -> None | TermsAggregationResponse | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                terms_type_0 = TermsAggregationResponse.from_dict(data)

                return terms_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | TermsAggregationResponse | Unset, data)

        terms = _parse_terms(d.pop("terms", UNSET))

        aggregation_response = cls(
            auto_date_histogram=auto_date_histogram,
            date_histogram=date_histogram,
            histogram=histogram,
            min_max=min_max,
            percentiles=percentiles,
            statistics=statistics,
            terms=terms,
        )

        aggregation_response.additional_properties = d
        return aggregation_response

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
