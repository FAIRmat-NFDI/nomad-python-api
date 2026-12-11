from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="NomadConfigModelsUiPagination")


@_attrs_define
class NomadConfigModelsUiPagination:
    order: str | Unset = "desc"
    """ Sorting order. """
    order_by: str | Unset = "upload_create_time"
    """ Field used for sorting. """
    page_size: int | Unset = 20
    """ Number of results on each page. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        order = self.order

        order_by = self.order_by

        page_size = self.page_size

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if order is not UNSET:
            field_dict["order"] = order
        if order_by is not UNSET:
            field_dict["order_by"] = order_by
        if page_size is not UNSET:
            field_dict["page_size"] = page_size

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        order = d.pop("order", UNSET)

        order_by = d.pop("order_by", UNSET)

        page_size = d.pop("page_size", UNSET)

        nomad_config_models_ui_pagination = cls(
            order=order,
            order_by=order_by,
            page_size=page_size,
        )

        nomad_config_models_ui_pagination.additional_properties = d
        return nomad_config_models_ui_pagination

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
