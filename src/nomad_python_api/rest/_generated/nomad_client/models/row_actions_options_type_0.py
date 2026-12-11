from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.row_action_north import RowActionNorth
    from ..models.row_action_url import RowActionURL


T = TypeVar("T", bound="RowActionsOptionsType0")


@_attrs_define
class RowActionsOptionsType0:
    additional_properties: dict[str, RowActionNorth | RowActionURL] = _attrs_field(
        init=False, factory=dict
    )

    def to_dict(self) -> dict[str, Any]:
        from ..models.row_action_north import RowActionNorth

        field_dict: dict[str, Any] = {}
        for prop_name, prop in self.additional_properties.items():
            if isinstance(prop, RowActionNorth):
                field_dict[prop_name] = prop.to_dict()
            else:
                field_dict[prop_name] = prop.to_dict()

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.row_action_north import RowActionNorth
        from ..models.row_action_url import RowActionURL

        d = dict(src_dict)
        row_actions_options_type_0 = cls()

        additional_properties = {}
        for prop_name, prop_dict in d.items():

            def _parse_additional_property(
                data: object,
            ) -> RowActionNorth | RowActionURL:
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    additional_property_type_0 = RowActionNorth.from_dict(data)

                    return additional_property_type_0
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                if not isinstance(data, dict):
                    raise TypeError()
                additional_property_type_1 = RowActionURL.from_dict(data)

                return additional_property_type_1

            additional_property = _parse_additional_property(prop_dict)

            additional_properties[prop_name] = additional_property

        row_actions_options_type_0.additional_properties = additional_properties
        return row_actions_options_type_0

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> RowActionNorth | RowActionURL:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: RowActionNorth | RowActionURL) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
