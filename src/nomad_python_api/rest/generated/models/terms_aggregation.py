from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.aggregated_entities import AggregatedEntities
    from ..models.aggregation_pagination import AggregationPagination


T = TypeVar("T", bound="TermsAggregation")


@_attrs_define
class TermsAggregation:
    quantity: str
    """ The mandatory name of the quantity for the aggregation. Aggregations
    can only be computed for those search metadata that have discrete values;
    an aggregation buckets entries that have the same value for this quantity. """
    entries: AggregatedEntities | None | Unset = UNSET
    """ Optionally, a set of entries can be returned for each value. These are basically
    example entries that have the respective bucket value. """
    exclude_from_search: bool | Unset = False
    """ If set to true, top-level search criteria involving the aggregation quantity, will not
    be applied for this aggregation. Therefore, the aggregation will return all
    values for the quantity, even if the possible values where filtered by the query.

    There are two limitations. This is only supported with queries that start with a
    dictionary. It will not work for queries with a boolean operator. It can only
    exclude top-level criteria at the root of the query dictionary. Nested criteria,
    e.g. within complex and/or constructs, cannot be considered. Using this might also
    prohibit pagination with page_after_value on aggregations in the same request. """
    include: list[str] | None | str | Unset = UNSET
    """ An optional filter for aggregation values. You can either specify a
    single string which must be contained in the aggregation value or then
    provide an array of keywords for which the aggregation will be created.

    This is only available for non paginated aggregations. """
    metrics: list[str] | None | Unset = UNSET
    """ By default the returned aggregations will provide the number of entries for each
    value. You can add more metrics. For each metric an additional number will be
    provided for each value. Metrics are also based on search metadata. Depending on
    the metric the number will represent either a sum (`calculations` for the number
    of individual calculation in each code run) or an amount of different values
    (i.e. `materials` for the amount of different material hashes). """
    pagination: AggregationPagination | None | Unset = UNSET
    """ Only the data few values are returned for each API call. Aggregation
    pagination allows to get all available values by pagination. It also allows to
    order values.

    You can only use pagination (to page through all available values) or size (to
    get the size number of values with the most available data). """
    size: int | None | Unset = UNSET
    """ The amount of aggregation values is limited. This allows you to configure the
    maximum number of aggregated values to return. If you need to exaust all
    possible value, use `pagination`. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.aggregated_entities import AggregatedEntities
        from ..models.aggregation_pagination import AggregationPagination

        quantity = self.quantity

        entries: dict[str, Any] | None | Unset
        if isinstance(self.entries, Unset):
            entries = UNSET
        elif isinstance(self.entries, AggregatedEntities):
            entries = self.entries.to_dict()
        else:
            entries = self.entries

        exclude_from_search = self.exclude_from_search

        include: list[str] | None | str | Unset
        if isinstance(self.include, Unset):
            include = UNSET
        elif isinstance(self.include, list):
            include = self.include

        else:
            include = self.include

        metrics: list[str] | None | Unset
        if isinstance(self.metrics, Unset):
            metrics = UNSET
        elif isinstance(self.metrics, list):
            metrics = self.metrics

        else:
            metrics = self.metrics

        pagination: dict[str, Any] | None | Unset
        if isinstance(self.pagination, Unset):
            pagination = UNSET
        elif isinstance(self.pagination, AggregationPagination):
            pagination = self.pagination.to_dict()
        else:
            pagination = self.pagination

        size: int | None | Unset
        if isinstance(self.size, Unset):
            size = UNSET
        else:
            size = self.size

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "quantity": quantity,
            }
        )
        if entries is not UNSET:
            field_dict["entries"] = entries
        if exclude_from_search is not UNSET:
            field_dict["exclude_from_search"] = exclude_from_search
        if include is not UNSET:
            field_dict["include"] = include
        if metrics is not UNSET:
            field_dict["metrics"] = metrics
        if pagination is not UNSET:
            field_dict["pagination"] = pagination
        if size is not UNSET:
            field_dict["size"] = size

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.aggregated_entities import AggregatedEntities
        from ..models.aggregation_pagination import AggregationPagination

        d = dict(src_dict)
        quantity = d.pop("quantity")

        def _parse_entries(data: object) -> AggregatedEntities | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                entries_type_0 = AggregatedEntities.from_dict(data)

                return entries_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AggregatedEntities | None | Unset, data)

        entries = _parse_entries(d.pop("entries", UNSET))

        exclude_from_search = d.pop("exclude_from_search", UNSET)

        def _parse_include(data: object) -> list[str] | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                include_type_0 = cast(list[str], data)

                return include_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | str | Unset, data)

        include = _parse_include(d.pop("include", UNSET))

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

        def _parse_pagination(data: object) -> AggregationPagination | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pagination_type_0 = AggregationPagination.from_dict(data)

                return pagination_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AggregationPagination | None | Unset, data)

        pagination = _parse_pagination(d.pop("pagination", UNSET))

        def _parse_size(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        size = _parse_size(d.pop("size", UNSET))

        terms_aggregation = cls(
            quantity=quantity,
            entries=entries,
            exclude_from_search=exclude_from_search,
            include=include,
            metrics=metrics,
            pagination=pagination,
            size=size,
        )

        terms_aggregation.additional_properties = d
        return terms_aggregation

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
