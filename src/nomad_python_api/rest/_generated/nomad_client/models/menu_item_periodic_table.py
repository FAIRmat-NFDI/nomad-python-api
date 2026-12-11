from __future__ import annotations

from collections.abc import Mapping
from typing import (
    Any,
    Literal,
    TypeVar,
    cast,
)

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.scale_enum import ScaleEnum, check_scale_enum
from ..types import UNSET, Unset

T = TypeVar("T", bound="MenuItemPeriodicTable")


@_attrs_define
class MenuItemPeriodicTable:
    """Menu item that shows a periodic table built from values stored into a
    text quantity.

    """

    search_quantity: str
    """ The targeted search quantity. """
    type_: Literal["periodic_table"]
    """ Set as `periodic_table` to get this widget type. """
    quantity: None | str | Unset = UNSET
    scale: None | ScaleEnum | Unset = "linear"
    """ Statistics scaling. """
    show_header: bool | Unset = True
    """ Whether to show the header. """
    show_statistics: bool | Unset = True
    """ Whether to show statistics for the options. """
    title: None | str | Unset = UNSET
    """ Custom item title. """
    width: int | Unset = 12
    """ Width of the item, 12 means maximum width. Note that the menu size can be changed. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        search_quantity = self.search_quantity

        type_ = self.type_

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

        show_header = self.show_header

        show_statistics = self.show_statistics

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        width = self.width

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "search_quantity": search_quantity,
                "type": type_,
            }
        )
        if quantity is not UNSET:
            field_dict["quantity"] = quantity
        if scale is not UNSET:
            field_dict["scale"] = scale
        if show_header is not UNSET:
            field_dict["show_header"] = show_header
        if show_statistics is not UNSET:
            field_dict["show_statistics"] = show_statistics
        if title is not UNSET:
            field_dict["title"] = title
        if width is not UNSET:
            field_dict["width"] = width

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        search_quantity = d.pop("search_quantity")

        type_ = cast(Literal["periodic_table"], d.pop("type"))
        if type_ != "periodic_table":
            raise ValueError(f"type must match const 'periodic_table', got '{type_}'")

        def _parse_quantity(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        quantity = _parse_quantity(d.pop("quantity", UNSET))

        def _parse_scale(data: object) -> None | ScaleEnum | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                scale_type_0 = check_scale_enum(data)

                return scale_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | ScaleEnum | Unset, data)

        scale = _parse_scale(d.pop("scale", UNSET))

        show_header = d.pop("show_header", UNSET)

        show_statistics = d.pop("show_statistics", UNSET)

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        width = d.pop("width", UNSET)

        menu_item_periodic_table = cls(
            search_quantity=search_quantity,
            type_=type_,
            quantity=quantity,
            scale=scale,
            show_header=show_header,
            show_statistics=show_statistics,
            title=title,
            width=width,
        )

        menu_item_periodic_table.additional_properties = d
        return menu_item_periodic_table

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
