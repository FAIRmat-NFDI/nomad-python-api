from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.filter_menu_size_enum import (
    FilterMenuSizeEnum,
    check_filter_menu_size_enum,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.filter_menu_actions import FilterMenuActions


T = TypeVar("T", bound="FilterMenu")


@_attrs_define
class FilterMenu:
    """Defines the layout and functionality for a filter menu."""

    actions: FilterMenuActions | None | Unset = UNSET
    label: None | str | Unset = UNSET
    """ Menu label to show in the UI. """
    level: int | None | Unset = 0
    """ Indentation level of the menu. """
    size: FilterMenuSizeEnum | None | Unset = "s"
    """ Width of the menu. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.filter_menu_actions import FilterMenuActions

        actions: dict[str, Any] | None | Unset
        if isinstance(self.actions, Unset):
            actions = UNSET
        elif isinstance(self.actions, FilterMenuActions):
            actions = self.actions.to_dict()
        else:
            actions = self.actions

        label: None | str | Unset
        if isinstance(self.label, Unset):
            label = UNSET
        else:
            label = self.label

        level: int | None | Unset
        if isinstance(self.level, Unset):
            level = UNSET
        else:
            level = self.level

        size: None | str | Unset
        if isinstance(self.size, Unset):
            size = UNSET
        elif isinstance(self.size, str):
            size = self.size
        else:
            size = self.size

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if actions is not UNSET:
            field_dict["actions"] = actions
        if label is not UNSET:
            field_dict["label"] = label
        if level is not UNSET:
            field_dict["level"] = level
        if size is not UNSET:
            field_dict["size"] = size

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.filter_menu_actions import FilterMenuActions

        d = dict(src_dict)

        def _parse_actions(data: object) -> FilterMenuActions | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                actions_type_0 = FilterMenuActions.from_dict(data)

                return actions_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(FilterMenuActions | None | Unset, data)

        actions = _parse_actions(d.pop("actions", UNSET))

        def _parse_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        label = _parse_label(d.pop("label", UNSET))

        def _parse_level(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        level = _parse_level(d.pop("level", UNSET))

        def _parse_size(data: object) -> FilterMenuSizeEnum | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                size_type_0 = check_filter_menu_size_enum(data)

                return size_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(FilterMenuSizeEnum | None | Unset, data)

        size = _parse_size(d.pop("size", UNSET))

        filter_menu = cls(
            actions=actions,
            label=label,
            level=level,
            size=size,
        )

        filter_menu.additional_properties = d
        return filter_menu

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
