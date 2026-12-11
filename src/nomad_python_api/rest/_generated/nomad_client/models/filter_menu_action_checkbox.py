from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.filter_menu_action_enum import (
    FilterMenuActionEnum,
    check_filter_menu_action_enum,
)

T = TypeVar("T", bound="FilterMenuActionCheckbox")


@_attrs_define
class FilterMenuActionCheckbox:
    """Contains definition for checkbox action in the filter menu."""

    label: str
    """ Label to show. """
    quantity: str
    """ Targeted quantity """
    type_: FilterMenuActionEnum
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        label = self.label

        quantity = self.quantity

        type_: str = self.type_

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "label": label,
                "quantity": quantity,
                "type": type_,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        label = d.pop("label")

        quantity = d.pop("quantity")

        type_ = check_filter_menu_action_enum(d.pop("type"))

        filter_menu_action_checkbox = cls(
            label=label,
            quantity=quantity,
            type_=type_,
        )

        filter_menu_action_checkbox.additional_properties = d
        return filter_menu_action_checkbox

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
