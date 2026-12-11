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

T = TypeVar("T", bound="RowActionNorth")


@_attrs_define
class RowActionNorth:
    """Action that will open a NORTH tool given its name in the archive."""

    filepath: str
    """ JMESPath pointing to a path in the archive that contains the filepath. """
    tool_name: str
    """ Name of the NORTH tool to open. """
    description: None | str | Unset = UNSET
    """ Description of the action shown to the user. """
    icon: str | Unset = "launch"
    """
            The icon to show for the action. You can browse the available icons at:
            https://fonts.google.com/icons?icon.set=Material+Icons. Note that you
            have to give the icon name in snake_case. In addition, the following
            extra icons are available:

             - `github`: @material-ui/icons/GitHub
             """
    type_: Literal["north"] | Unset = "north"
    """ Set as `north` to get this action type. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        filepath = self.filepath

        tool_name = self.tool_name

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        icon = self.icon

        type_ = self.type_

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "filepath": filepath,
                "tool_name": tool_name,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if icon is not UNSET:
            field_dict["icon"] = icon
        if type_ is not UNSET:
            field_dict["type"] = type_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        filepath = d.pop("filepath")

        tool_name = d.pop("tool_name")

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        icon = d.pop("icon", UNSET)

        type_ = cast(Literal["north"] | Unset, d.pop("type", UNSET))
        if type_ != "north" and not isinstance(type_, Unset):
            raise ValueError(f"type must match const 'north', got '{type_}'")

        row_action_north = cls(
            filepath=filepath,
            tool_name=tool_name,
            description=description,
            icon=icon,
            type_=type_,
        )

        row_action_north.additional_properties = d
        return row_action_north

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
