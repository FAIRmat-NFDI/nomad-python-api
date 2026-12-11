from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.percentiles_data_percentiles import PercentilesDataPercentiles


T = TypeVar("T", bound="PercentilesData")


@_attrs_define
class PercentilesData:
    count: int | None | Unset = UNSET
    """ Number of documents in this group. """
    label: None | str | Unset = UNSET
    """ Label for this percentiles group. """
    percentiles: PercentilesDataPercentiles | Unset = UNSET
    """ A mapping from percentile value to the computed result. Keys are
    string representations of the requested percentile values (e.g.
    "0.0", "25.0", "50.0"). """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        count: int | None | Unset
        if isinstance(self.count, Unset):
            count = UNSET
        else:
            count = self.count

        label: None | str | Unset
        if isinstance(self.label, Unset):
            label = UNSET
        else:
            label = self.label

        percentiles: dict[str, Any] | Unset = UNSET
        if not isinstance(self.percentiles, Unset):
            percentiles = self.percentiles.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if count is not UNSET:
            field_dict["count"] = count
        if label is not UNSET:
            field_dict["label"] = label
        if percentiles is not UNSET:
            field_dict["percentiles"] = percentiles

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.percentiles_data_percentiles import PercentilesDataPercentiles

        d = dict(src_dict)

        def _parse_count(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        count = _parse_count(d.pop("count", UNSET))

        def _parse_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        label = _parse_label(d.pop("label", UNSET))

        _percentiles = d.pop("percentiles", UNSET)
        percentiles: PercentilesDataPercentiles | Unset
        if isinstance(_percentiles, Unset):
            percentiles = UNSET
        else:
            percentiles = PercentilesDataPercentiles.from_dict(_percentiles)

        percentiles_data = cls(
            count=count,
            label=label,
            percentiles=percentiles,
        )

        percentiles_data.additional_properties = d
        return percentiles_data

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
