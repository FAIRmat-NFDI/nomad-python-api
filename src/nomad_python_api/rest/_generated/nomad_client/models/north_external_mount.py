from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.read_mode import ReadMode, check_read_mode
from ..types import UNSET, Unset

T = TypeVar("T", bound="NORTHExternalMount")


@_attrs_define
class NORTHExternalMount:
    bind: str
    host_path: str
    mode: ReadMode | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        bind = self.bind

        host_path = self.host_path

        mode: str | Unset = UNSET
        if not isinstance(self.mode, Unset):
            mode = self.mode

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "bind": bind,
                "host_path": host_path,
            }
        )
        if mode is not UNSET:
            field_dict["mode"] = mode

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        bind = d.pop("bind")

        host_path = d.pop("host_path")

        _mode = d.pop("mode", UNSET)
        mode: ReadMode | Unset
        if isinstance(_mode, Unset):
            mode = UNSET
        else:
            mode = check_read_mode(_mode)

        north_external_mount = cls(
            bind=bind,
            host_path=host_path,
            mode=mode,
        )

        north_external_mount.additional_properties = d
        return north_external_mount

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
