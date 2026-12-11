from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.scale_enum_plot import ScaleEnumPlot, check_scale_enum_plot
from ..types import UNSET, Unset

T = TypeVar("T", bound="AxisLimitedScale")


@_attrs_define
class AxisLimitedScale:
    """Configuration for a plot axis with limited scaling options."""

    search_quantity: str
    """
            Path of the targeted search quantity. Note that you can most of the features
            JMESPath syntax here to further specify a selection of values. This
            becomes especially useful when dealing with repeated sections or
            statistical values.
             """
    quantity: None | str | Unset = UNSET
    scale: None | ScaleEnumPlot | Unset = "linear"
    """ Defines the axis scaling. Defaults to linear scaling. """
    title: None | str | Unset = UNSET
    """ Custom title to show for the axis. """
    unit: None | str | Unset = UNSET
    """ Custom unit used for displaying the values. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        search_quantity = self.search_quantity

        quantity: None | str | Unset
        if isinstance(self.quantity, Unset):
            quantity = UNSET
        else:
            quantity = self.quantity

        scale: None | str | Unset
        if isinstance(self.scale, Unset):
            scale = UNSET
        elif isinstance(self.scale, str):
            scale = self.scale
        else:
            scale = self.scale

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        unit: None | str | Unset
        if isinstance(self.unit, Unset):
            unit = UNSET
        else:
            unit = self.unit

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "search_quantity": search_quantity,
            }
        )
        if quantity is not UNSET:
            field_dict["quantity"] = quantity
        if scale is not UNSET:
            field_dict["scale"] = scale
        if title is not UNSET:
            field_dict["title"] = title
        if unit is not UNSET:
            field_dict["unit"] = unit

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        search_quantity = d.pop("search_quantity")

        def _parse_quantity(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        quantity = _parse_quantity(d.pop("quantity", UNSET))

        def _parse_scale(data: object) -> None | ScaleEnumPlot | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                scale_type_0 = check_scale_enum_plot(data)

                return scale_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | ScaleEnumPlot | Unset, data)

        scale = _parse_scale(d.pop("scale", UNSET))

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        def _parse_unit(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        unit = _parse_unit(d.pop("unit", UNSET))

        axis_limited_scale = cls(
            search_quantity=search_quantity,
            quantity=quantity,
            scale=scale,
            title=title,
            unit=unit,
        )

        axis_limited_scale.additional_properties = d
        return axis_limited_scale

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
