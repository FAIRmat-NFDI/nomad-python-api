from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Layout")


@_attrs_define
class Layout:
    """Defines widget size and grid positioning for different breakpoints."""

    h: int
    """ Height in grid units """
    w: int
    """ Width in grid units. """
    x: int
    """ Horizontal start location in the grid. """
    y: int
    """ Vertical start location in the grid. """
    min_h: int | None | Unset = 3
    """ Minimum height in grid units. """
    min_w: int | None | Unset = 3
    """ Minimum width in grid units. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        h = self.h

        w = self.w

        x = self.x

        y = self.y

        min_h: int | None | Unset
        if isinstance(self.min_h, Unset):
            min_h = UNSET
        else:
            min_h = self.min_h

        min_w: int | None | Unset
        if isinstance(self.min_w, Unset):
            min_w = UNSET
        else:
            min_w = self.min_w

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "h": h,
                "w": w,
                "x": x,
                "y": y,
            }
        )
        if min_h is not UNSET:
            field_dict["minH"] = min_h
        if min_w is not UNSET:
            field_dict["minW"] = min_w

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        h = d.pop("h")

        w = d.pop("w")

        x = d.pop("x")

        y = d.pop("y")

        def _parse_min_h(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        min_h = _parse_min_h(d.pop("minH", UNSET))

        def _parse_min_w(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        min_w = _parse_min_w(d.pop("minW", UNSET))

        layout = cls(
            h=h,
            w=w,
            x=x,
            y=y,
            min_h=min_h,
            min_w=min_w,
        )

        layout.additional_properties = d
        return layout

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
