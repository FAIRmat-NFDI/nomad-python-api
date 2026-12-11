from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CodeInfoModel")


@_attrs_define
class CodeInfoModel:
    code_homepage: None | str | Unset = UNSET
    """ Homepage of the code or input format """
    code_name: None | str | Unset = UNSET
    """ Name of the code or input format """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        code_homepage: None | str | Unset
        if isinstance(self.code_homepage, Unset):
            code_homepage = UNSET
        else:
            code_homepage = self.code_homepage

        code_name: None | str | Unset
        if isinstance(self.code_name, Unset):
            code_name = UNSET
        else:
            code_name = self.code_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if code_homepage is not UNSET:
            field_dict["code_homepage"] = code_homepage
        if code_name is not UNSET:
            field_dict["code_name"] = code_name

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_code_homepage(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        code_homepage = _parse_code_homepage(d.pop("code_homepage", UNSET))

        def _parse_code_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        code_name = _parse_code_name(d.pop("code_name", UNSET))

        code_info_model = cls(
            code_homepage=code_homepage,
            code_name=code_name,
        )

        code_info_model.additional_properties = d
        return code_info_model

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
