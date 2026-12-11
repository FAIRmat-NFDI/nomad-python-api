from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.tool_model import ToolModel


T = TypeVar("T", bound="ToolResponseModel")


@_attrs_define
class ToolResponseModel:
    data: ToolModel
    tool: str
    username: str
    upload_id_is_mounted: bool | None | Unset = UNSET
    upload_mount_dir: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = self.data.to_dict()

        tool = self.tool

        username = self.username

        upload_id_is_mounted: bool | None | Unset
        if isinstance(self.upload_id_is_mounted, Unset):
            upload_id_is_mounted = UNSET
        else:
            upload_id_is_mounted = self.upload_id_is_mounted

        upload_mount_dir: None | str | Unset
        if isinstance(self.upload_mount_dir, Unset):
            upload_mount_dir = UNSET
        else:
            upload_mount_dir = self.upload_mount_dir

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "data": data,
                "tool": tool,
                "username": username,
            }
        )
        if upload_id_is_mounted is not UNSET:
            field_dict["upload_id_is_mounted"] = upload_id_is_mounted
        if upload_mount_dir is not UNSET:
            field_dict["upload_mount_dir"] = upload_mount_dir

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.tool_model import ToolModel

        d = dict(src_dict)
        data = ToolModel.from_dict(d.pop("data"))

        tool = d.pop("tool")

        username = d.pop("username")

        def _parse_upload_id_is_mounted(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        upload_id_is_mounted = _parse_upload_id_is_mounted(
            d.pop("upload_id_is_mounted", UNSET)
        )

        def _parse_upload_mount_dir(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_mount_dir = _parse_upload_mount_dir(d.pop("upload_mount_dir", UNSET))

        tool_response_model = cls(
            data=data,
            tool=tool,
            username=username,
            upload_id_is_mounted=upload_id_is_mounted,
            upload_mount_dir=upload_mount_dir,
        )

        tool_response_model.additional_properties = d
        return tool_response_model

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
