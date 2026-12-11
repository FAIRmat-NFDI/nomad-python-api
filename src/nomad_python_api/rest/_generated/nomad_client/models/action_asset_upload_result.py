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

from ..models.action_asset_purpose import ActionAssetPurpose, check_action_asset_purpose
from ..types import UNSET, Unset

T = TypeVar("T", bound="ActionAssetUploadResult")


@_attrs_define
class ActionAssetUploadResult:
    field_nomad_type: Literal["action_asset_ref"]
    filename: str
    purpose: ActionAssetPurpose
    action_id: None | str | Unset = UNSET
    action_instance_id: None | str | Unset = UNSET
    media_type: None | str | Unset = UNSET
    sha256: None | str | Unset = UNSET
    signal_fn_name: None | str | Unset = UNSET
    size: int | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        field_nomad_type = self.field_nomad_type

        filename = self.filename

        purpose: str = self.purpose

        action_id: None | str | Unset
        if isinstance(self.action_id, Unset):
            action_id = UNSET
        else:
            action_id = self.action_id

        action_instance_id: None | str | Unset
        if isinstance(self.action_instance_id, Unset):
            action_instance_id = UNSET
        else:
            action_instance_id = self.action_instance_id

        media_type: None | str | Unset
        if isinstance(self.media_type, Unset):
            media_type = UNSET
        else:
            media_type = self.media_type

        sha256: None | str | Unset
        if isinstance(self.sha256, Unset):
            sha256 = UNSET
        else:
            sha256 = self.sha256

        signal_fn_name: None | str | Unset
        if isinstance(self.signal_fn_name, Unset):
            signal_fn_name = UNSET
        else:
            signal_fn_name = self.signal_fn_name

        size: int | None | Unset
        if isinstance(self.size, Unset):
            size = UNSET
        else:
            size = self.size

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "_nomad_type": field_nomad_type,
                "filename": filename,
                "purpose": purpose,
            }
        )
        if action_id is not UNSET:
            field_dict["action_id"] = action_id
        if action_instance_id is not UNSET:
            field_dict["action_instance_id"] = action_instance_id
        if media_type is not UNSET:
            field_dict["media_type"] = media_type
        if sha256 is not UNSET:
            field_dict["sha256"] = sha256
        if signal_fn_name is not UNSET:
            field_dict["signal_fn_name"] = signal_fn_name
        if size is not UNSET:
            field_dict["size"] = size

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        field_nomad_type = cast(Literal["action_asset_ref"], d.pop("_nomad_type"))
        if field_nomad_type != "action_asset_ref":
            raise ValueError(
                f"_nomad_type must match const 'action_asset_ref', got '{field_nomad_type}'"
            )

        filename = d.pop("filename")

        purpose = check_action_asset_purpose(d.pop("purpose"))

        def _parse_action_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        action_id = _parse_action_id(d.pop("action_id", UNSET))

        def _parse_action_instance_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        action_instance_id = _parse_action_instance_id(
            d.pop("action_instance_id", UNSET)
        )

        def _parse_media_type(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        media_type = _parse_media_type(d.pop("media_type", UNSET))

        def _parse_sha256(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        sha256 = _parse_sha256(d.pop("sha256", UNSET))

        def _parse_signal_fn_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        signal_fn_name = _parse_signal_fn_name(d.pop("signal_fn_name", UNSET))

        def _parse_size(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        size = _parse_size(d.pop("size", UNSET))

        action_asset_upload_result = cls(
            field_nomad_type=field_nomad_type,
            filename=filename,
            purpose=purpose,
            action_id=action_id,
            action_instance_id=action_instance_id,
            media_type=media_type,
            sha256=sha256,
            signal_fn_name=signal_fn_name,
            size=size,
        )

        action_asset_upload_result.additional_properties = d
        return action_asset_upload_result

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
