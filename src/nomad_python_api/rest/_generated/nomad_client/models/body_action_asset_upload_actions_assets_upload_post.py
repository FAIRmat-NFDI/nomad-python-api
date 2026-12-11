from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..models.action_asset_purpose import ActionAssetPurpose, check_action_asset_purpose
from ..types import UNSET, Unset

T = TypeVar("T", bound="BodyActionAssetUploadActionsAssetsUploadPost")


@_attrs_define
class BodyActionAssetUploadActionsAssetsUploadPost:
    file: str
    purpose: ActionAssetPurpose
    action_id: None | str | Unset = UNSET
    action_instance_id: None | str | Unset = UNSET
    expected_media_type: None | str | Unset = UNSET
    expected_sha256: None | str | Unset = UNSET
    signal_fn_name: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        file = self.file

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

        expected_media_type: None | str | Unset
        if isinstance(self.expected_media_type, Unset):
            expected_media_type = UNSET
        else:
            expected_media_type = self.expected_media_type

        expected_sha256: None | str | Unset
        if isinstance(self.expected_sha256, Unset):
            expected_sha256 = UNSET
        else:
            expected_sha256 = self.expected_sha256

        signal_fn_name: None | str | Unset
        if isinstance(self.signal_fn_name, Unset):
            signal_fn_name = UNSET
        else:
            signal_fn_name = self.signal_fn_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "file": file,
                "purpose": purpose,
            }
        )
        if action_id is not UNSET:
            field_dict["action_id"] = action_id
        if action_instance_id is not UNSET:
            field_dict["action_instance_id"] = action_instance_id
        if expected_media_type is not UNSET:
            field_dict["expected_media_type"] = expected_media_type
        if expected_sha256 is not UNSET:
            field_dict["expected_sha256"] = expected_sha256
        if signal_fn_name is not UNSET:
            field_dict["signal_fn_name"] = signal_fn_name

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(("file", (None, str(self.file).encode(), "text/plain")))

        files.append(("purpose", (None, str(self.purpose).encode(), "text/plain")))

        if not isinstance(self.action_id, Unset):
            if isinstance(self.action_id, str):
                files.append(
                    ("action_id", (None, str(self.action_id).encode(), "text/plain"))
                )
            else:
                files.append(
                    ("action_id", (None, str(self.action_id).encode(), "text/plain"))
                )

        if not isinstance(self.action_instance_id, Unset):
            if isinstance(self.action_instance_id, str):
                files.append(
                    (
                        "action_instance_id",
                        (None, str(self.action_instance_id).encode(), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "action_instance_id",
                        (None, str(self.action_instance_id).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.expected_media_type, Unset):
            if isinstance(self.expected_media_type, str):
                files.append(
                    (
                        "expected_media_type",
                        (None, str(self.expected_media_type).encode(), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "expected_media_type",
                        (None, str(self.expected_media_type).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.expected_sha256, Unset):
            if isinstance(self.expected_sha256, str):
                files.append(
                    (
                        "expected_sha256",
                        (None, str(self.expected_sha256).encode(), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "expected_sha256",
                        (None, str(self.expected_sha256).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.signal_fn_name, Unset):
            if isinstance(self.signal_fn_name, str):
                files.append(
                    (
                        "signal_fn_name",
                        (None, str(self.signal_fn_name).encode(), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "signal_fn_name",
                        (None, str(self.signal_fn_name).encode(), "text/plain"),
                    )
                )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        file = d.pop("file")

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

        def _parse_expected_media_type(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        expected_media_type = _parse_expected_media_type(
            d.pop("expected_media_type", UNSET)
        )

        def _parse_expected_sha256(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        expected_sha256 = _parse_expected_sha256(d.pop("expected_sha256", UNSET))

        def _parse_signal_fn_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        signal_fn_name = _parse_signal_fn_name(d.pop("signal_fn_name", UNSET))

        body_action_asset_upload_actions_assets_upload_post = cls(
            file=file,
            purpose=purpose,
            action_id=action_id,
            action_instance_id=action_instance_id,
            expected_media_type=expected_media_type,
            expected_sha256=expected_sha256,
            signal_fn_name=signal_fn_name,
        )

        body_action_asset_upload_actions_assets_upload_post.additional_properties = d
        return body_action_asset_upload_actions_assets_upload_post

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
