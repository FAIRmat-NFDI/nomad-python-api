from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.auto_date_histogram_aggregation import AutoDateHistogramAggregation
    from ..models.date_histogram_aggregation import DateHistogramAggregation
    from ..models.histogram_aggregation import HistogramAggregation
    from ..models.min_max_aggregation import MinMaxAggregation
    from ..models.percentiles_aggregation import PercentilesAggregation
    from ..models.statistics_aggregation import StatisticsAggregation
    from ..models.terms_aggregation import TermsAggregation


T = TypeVar("T", bound="Aggregation")


@_attrs_define
class Aggregation:
    auto_date_histogram: AutoDateHistogramAggregation | None | Unset = UNSET
    """ A `auto_date_histogram` aggregation is like a normal
    `date_histogram` but instead of providing an explicit time step,
    you can provide a target number of buckets.:

    ```json
    {
        "aggregations": {
            "upload_create_times": {
                "auto_date_histogram": {
                    "quantity": "upload_create_time",
                    "buckets": "10"
                }
            }
        }
    }
    ```

    The used quantity must be a datetime typed quantity. Buckets are
    integer numbers that determine the targeted amount of buckets.
    Notice that number of buckets returned will always be less than or
    equal to this target number. The default is to target 10 buckets. """
    date_histogram: DateHistogramAggregation | None | Unset = UNSET
    """ A `date_histogram` aggregation is like a normal `histogram` but for date valued
    quantities.:

    ```json
    {
        "aggregations": {
            "upload_create_times": {
                "date_histogram": {
                    "quantity": "upload_create_time",
                    "interval": "1M"
                }
            }
        }
    }
    ```

    The used quantity must be a datetime typed quantity. Intervals are strings
    that determine a time period. The default is one month, `1M`. """
    histogram: HistogramAggregation | None | Unset = UNSET
    """ A `histogram` aggregation allows to get the ranges quantity values and
    how many (or another metrics) entries exhibit values in those ranges:

    ```json
    {
        "aggregations": {
            "calculations_per_entry": {
                "histogram": {
                    "quantity": "properties.n_calculations",
                    "interval": 10
                }
            }
        }
    }
    ```

    The used quantity must be a float or int typed quantity. An interval is
    mandatory and determines the bucket size. """
    min_max: MinMaxAggregation | None | Unset = UNSET
    """ A `min_max` aggregation allows to get the minumum and maximum quantity values:

    ```json
    {
        "aggregations": {
            "calculations_per_entry": {
                "min_max": {
                    "quantity": "results.properties.n_calculations"
                }
            }
        }
    }
    ```

    The used quantity must be a float or int typed quantity. """
    percentiles: None | PercentilesAggregation | Unset = UNSET
    """ A `percentiles` aggregation computes the specified percentile values
    for a numeric quantity. By default it returns the 0th, 25th, 50th,
    75th and 100th percentiles but arbitrary percentile values can be
    requested via the `percents` parameter. Optionally a `group_by`
    quantity can be specified to obtain separate percentiles for each
    distinct value of that categorical quantity.

    ```json
    {
        "aggregations": {
            "energy_distribution": {
                "percentiles": {
                    "quantity": "results.properties.electronic.band_structure_electronic.band_gap.value",
                    "percents": [10, 50, 90],
                    "group_by": "results.method.simulation.program_name",
                    "group_by_size": 10
                }
            }
        }
    }
    ```

    The used quantity must be a float or int typed quantity. """
    statistics: None | StatisticsAggregation | Unset = UNSET
    """ A `statistics` aggregation allows to get metrics (sums or cardinalities) from all data
    that matches the search.

    ```json
    {
        "aggregations": {
            "statistics": {
                "global": {
                    "metrics": ["results.properties.n_calculations", "results.material.material_id"]
                }
            }
        }
    }
    ``` """
    terms: None | TermsAggregation | Unset = UNSET
    """ A `terms` aggregation allows to get the values of a quantity that occur in
    the search query result data. For each value, a bucket is created with
    information about how many entries have the value (or additional metrics).
    For example to get all entries that use a certain code, you can use:
    ```json
    {
        "aggregations": {
            "all_codes": {
                "terms": {
                    "quantity": "results.method.simulation.program_name"
                }
            }
        }
    }
    ```

    Terms aggregations can also be used to paginate though all values of a certain
    quantities. Each page will be companied with a `page_after_value` that
    can be used to retrieve the next value. For example to go through all datasets
    available in the search query:
    ```json
    {
        "aggregations": {
            "all_datasets": {
                "terms": {
                    "quantity": "datasets",
                    "pagination": {
                        "page_size": 100
                    }
                }
            }
        }
    }
    ``` """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.auto_date_histogram_aggregation import (
            AutoDateHistogramAggregation,
        )
        from ..models.date_histogram_aggregation import DateHistogramAggregation
        from ..models.histogram_aggregation import HistogramAggregation
        from ..models.min_max_aggregation import MinMaxAggregation
        from ..models.percentiles_aggregation import PercentilesAggregation
        from ..models.statistics_aggregation import StatisticsAggregation
        from ..models.terms_aggregation import TermsAggregation

        auto_date_histogram: dict[str, Any] | None | Unset
        if isinstance(self.auto_date_histogram, Unset):
            auto_date_histogram = UNSET
        elif isinstance(self.auto_date_histogram, AutoDateHistogramAggregation):
            auto_date_histogram = self.auto_date_histogram.to_dict()
        else:
            auto_date_histogram = self.auto_date_histogram

        date_histogram: dict[str, Any] | None | Unset
        if isinstance(self.date_histogram, Unset):
            date_histogram = UNSET
        elif isinstance(self.date_histogram, DateHistogramAggregation):
            date_histogram = self.date_histogram.to_dict()
        else:
            date_histogram = self.date_histogram

        histogram: dict[str, Any] | None | Unset
        if isinstance(self.histogram, Unset):
            histogram = UNSET
        elif isinstance(self.histogram, HistogramAggregation):
            histogram = self.histogram.to_dict()
        else:
            histogram = self.histogram

        min_max: dict[str, Any] | None | Unset
        if isinstance(self.min_max, Unset):
            min_max = UNSET
        elif isinstance(self.min_max, MinMaxAggregation):
            min_max = self.min_max.to_dict()
        else:
            min_max = self.min_max

        percentiles: dict[str, Any] | None | Unset
        if isinstance(self.percentiles, Unset):
            percentiles = UNSET
        elif isinstance(self.percentiles, PercentilesAggregation):
            percentiles = self.percentiles.to_dict()
        else:
            percentiles = self.percentiles

        statistics: dict[str, Any] | None | Unset
        if isinstance(self.statistics, Unset):
            statistics = UNSET
        elif isinstance(self.statistics, StatisticsAggregation):
            statistics = self.statistics.to_dict()
        else:
            statistics = self.statistics

        terms: dict[str, Any] | None | Unset
        if isinstance(self.terms, Unset):
            terms = UNSET
        elif isinstance(self.terms, TermsAggregation):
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
        from ..models.auto_date_histogram_aggregation import (
            AutoDateHistogramAggregation,
        )
        from ..models.date_histogram_aggregation import DateHistogramAggregation
        from ..models.histogram_aggregation import HistogramAggregation
        from ..models.min_max_aggregation import MinMaxAggregation
        from ..models.percentiles_aggregation import PercentilesAggregation
        from ..models.statistics_aggregation import StatisticsAggregation
        from ..models.terms_aggregation import TermsAggregation

        d = dict(src_dict)

        def _parse_auto_date_histogram(
            data: object,
        ) -> AutoDateHistogramAggregation | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                auto_date_histogram_type_0 = AutoDateHistogramAggregation.from_dict(
                    data
                )

                return auto_date_histogram_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AutoDateHistogramAggregation | None | Unset, data)

        auto_date_histogram = _parse_auto_date_histogram(
            d.pop("auto_date_histogram", UNSET)
        )

        def _parse_date_histogram(
            data: object,
        ) -> DateHistogramAggregation | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                date_histogram_type_0 = DateHistogramAggregation.from_dict(data)

                return date_histogram_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DateHistogramAggregation | None | Unset, data)

        date_histogram = _parse_date_histogram(d.pop("date_histogram", UNSET))

        def _parse_histogram(data: object) -> HistogramAggregation | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                histogram_type_0 = HistogramAggregation.from_dict(data)

                return histogram_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(HistogramAggregation | None | Unset, data)

        histogram = _parse_histogram(d.pop("histogram", UNSET))

        def _parse_min_max(data: object) -> MinMaxAggregation | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                min_max_type_0 = MinMaxAggregation.from_dict(data)

                return min_max_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MinMaxAggregation | None | Unset, data)

        min_max = _parse_min_max(d.pop("min_max", UNSET))

        def _parse_percentiles(data: object) -> None | PercentilesAggregation | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                percentiles_type_0 = PercentilesAggregation.from_dict(data)

                return percentiles_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PercentilesAggregation | Unset, data)

        percentiles = _parse_percentiles(d.pop("percentiles", UNSET))

        def _parse_statistics(data: object) -> None | StatisticsAggregation | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                statistics_type_0 = StatisticsAggregation.from_dict(data)

                return statistics_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | StatisticsAggregation | Unset, data)

        statistics = _parse_statistics(d.pop("statistics", UNSET))

        def _parse_terms(data: object) -> None | TermsAggregation | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                terms_type_0 = TermsAggregation.from_dict(data)

                return terms_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | TermsAggregation | Unset, data)

        terms = _parse_terms(d.pop("terms", UNSET))

        aggregation = cls(
            auto_date_histogram=auto_date_histogram,
            date_histogram=date_histogram,
            histogram=histogram,
            min_max=min_max,
            percentiles=percentiles,
            statistics=statistics,
            terms=terms,
        )

        aggregation.additional_properties = d
        return aggregation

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
