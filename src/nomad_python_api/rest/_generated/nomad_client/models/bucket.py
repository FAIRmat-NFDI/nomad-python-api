from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.bucket_entries_type_0_item import BucketEntriesType0Item
    from ..models.bucket_metrics_type_0 import BucketMetricsType0


T = TypeVar("T", bound="Bucket")


@_attrs_define
class Bucket:
    value: bool | float | str
    count: int | Unset = UNSET
    """ The amount of entries with this value. """
    entries: list[BucketEntriesType0Item] | None | Unset = UNSET
    """ The entries that were requested for each value. """
    metrics: BucketMetricsType0 | None | Unset = UNSET
    nested_count: int | Unset = UNSET
    """ The amount of nested entries with this values. Is the same as count for
    aggregations on non nested quantities. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.bucket_metrics_type_0 import BucketMetricsType0

        value: bool | float | str
        value = self.value

        count = self.count

        entries: list[dict[str, Any]] | None | Unset
        if isinstance(self.entries, Unset):
            entries = UNSET
        elif isinstance(self.entries, list):
            entries = []
            for entries_type_0_item_data in self.entries:
                entries_type_0_item = entries_type_0_item_data.to_dict()
                entries.append(entries_type_0_item)

        else:
            entries = self.entries

        metrics: dict[str, Any] | None | Unset
        if isinstance(self.metrics, Unset):
            metrics = UNSET
        elif isinstance(self.metrics, BucketMetricsType0):
            metrics = self.metrics.to_dict()
        else:
            metrics = self.metrics

        nested_count = self.nested_count

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "value": value,
            }
        )
        if count is not UNSET:
            field_dict["count"] = count
        if entries is not UNSET:
            field_dict["entries"] = entries
        if metrics is not UNSET:
            field_dict["metrics"] = metrics
        if nested_count is not UNSET:
            field_dict["nested_count"] = nested_count

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.bucket_entries_type_0_item import BucketEntriesType0Item
        from ..models.bucket_metrics_type_0 import BucketMetricsType0

        d = dict(src_dict)

        def _parse_value(data: object) -> bool | float | str:
            return cast(bool | float | str, data)

        value = _parse_value(d.pop("value"))

        count = d.pop("count", UNSET)

        def _parse_entries(data: object) -> list[BucketEntriesType0Item] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                entries_type_0 = []
                _entries_type_0 = data
                for entries_type_0_item_data in _entries_type_0:
                    entries_type_0_item = BucketEntriesType0Item.from_dict(
                        entries_type_0_item_data
                    )

                    entries_type_0.append(entries_type_0_item)

                return entries_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[BucketEntriesType0Item] | None | Unset, data)

        entries = _parse_entries(d.pop("entries", UNSET))

        def _parse_metrics(data: object) -> BucketMetricsType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                metrics_type_0 = BucketMetricsType0.from_dict(data)

                return metrics_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(BucketMetricsType0 | None | Unset, data)

        metrics = _parse_metrics(d.pop("metrics", UNSET))

        nested_count = d.pop("nested_count", UNSET)

        bucket = cls(
            value=value,
            count=count,
            entries=entries,
            metrics=metrics,
            nested_count=nested_count,
        )

        bucket.additional_properties = d
        return bucket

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
