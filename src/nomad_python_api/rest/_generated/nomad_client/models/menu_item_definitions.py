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

from ..types import UNSET, Unset

T = TypeVar("T", bound="MenuItemDefinitions")


@_attrs_define
class MenuItemDefinitions:
    """Menu item that shows a tree for filtering data by the presence of definitions."""

    type_: Literal["definitions"]
    """ Set as `definitions` to get this menu item type. """
    show_header: bool | Unset = True
    """ Whether to show the header. """
    title: None | str | Unset = UNSET
    """ Custom item title. """
    width: int | Unset = 12
    """ Width of the item, 12 means maximum width. Note that the menu size can be changed. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_ = self.type_

        show_header = self.show_header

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
                "type": type_,
            }
        )
        if show_header is not UNSET:
            field_dict["show_header"] = show_header
        if title is not UNSET:
            field_dict["title"] = title
        if width is not UNSET:
            field_dict["width"] = width

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        type_ = cast(Literal["definitions"], d.pop("type"))
        if type_ != "definitions":
            raise ValueError(f"type must match const 'definitions', got '{type_}'")

        show_header = d.pop("show_header", UNSET)

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        width = d.pop("width", UNSET)

        menu_item_definitions = cls(
            type_=type_,
            show_header=show_header,
            title=title,
            width=width,
        )

        menu_item_definitions.additional_properties = d
        return menu_item_definitions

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
