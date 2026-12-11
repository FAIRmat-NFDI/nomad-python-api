from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.action_asset_purpose import ActionAssetPurpose, check_action_asset_purpose
from ..types import UNSET, Unset

T = TypeVar("T", bound="ActionAssetCloneRequest")


@_attrs_define
class ActionAssetCloneRequest:
    purpose: ActionAssetPurpose
    action_id: None | str | Unset = UNSET
    action_instance_id: None | str | Unset = UNSET
    signal_fn_name: None | str | Unset = UNSET
    source_action_instance_id: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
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

        signal_fn_name: None | str | Unset
        if isinstance(self.signal_fn_name, Unset):
            signal_fn_name = UNSET
        else:
            signal_fn_name = self.signal_fn_name

        source_action_instance_id: None | str | Unset
        if isinstance(self.source_action_instance_id, Unset):
            source_action_instance_id = UNSET
        else:
            source_action_instance_id = self.source_action_instance_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "purpose": purpose,
            }
        )
        if action_id is not UNSET:
            field_dict["action_id"] = action_id
        if action_instance_id is not UNSET:
            field_dict["action_instance_id"] = action_instance_id
        if signal_fn_name is not UNSET:
            field_dict["signal_fn_name"] = signal_fn_name
        if source_action_instance_id is not UNSET:
            field_dict["source_action_instance_id"] = source_action_instance_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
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

        def _parse_signal_fn_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        signal_fn_name = _parse_signal_fn_name(d.pop("signal_fn_name", UNSET))

        def _parse_source_action_instance_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        source_action_instance_id = _parse_source_action_instance_id(
            d.pop("source_action_instance_id", UNSET)
        )

        action_asset_clone_request = cls(
            purpose=purpose,
            action_id=action_id,
            action_instance_id=action_instance_id,
            signal_fn_name=signal_fn_name,
            source_action_instance_id=source_action_instance_id,
        )

        action_asset_clone_request.additional_properties = d
        return action_asset_clone_request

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
