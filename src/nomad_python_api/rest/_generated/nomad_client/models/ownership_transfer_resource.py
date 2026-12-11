from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="OwnershipTransferResource")


@_attrs_define
class OwnershipTransferResource:
    requested_at: str
    resource_id: str
    resource_type: str
    source_user_id: str
    target_user_id: str
    transfer_id: str
    updated_at: str
    actor_user_id: None | str | Unset = UNSET
    resource_name: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        requested_at = self.requested_at

        resource_id = self.resource_id

        resource_type = self.resource_type

        source_user_id = self.source_user_id

        target_user_id = self.target_user_id

        transfer_id = self.transfer_id

        updated_at = self.updated_at

        actor_user_id: None | str | Unset
        if isinstance(self.actor_user_id, Unset):
            actor_user_id = UNSET
        else:
            actor_user_id = self.actor_user_id

        resource_name: None | str | Unset
        if isinstance(self.resource_name, Unset):
            resource_name = UNSET
        else:
            resource_name = self.resource_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "requested_at": requested_at,
                "resource_id": resource_id,
                "resource_type": resource_type,
                "source_user_id": source_user_id,
                "target_user_id": target_user_id,
                "transfer_id": transfer_id,
                "updated_at": updated_at,
            }
        )
        if actor_user_id is not UNSET:
            field_dict["actor_user_id"] = actor_user_id
        if resource_name is not UNSET:
            field_dict["resource_name"] = resource_name

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        requested_at = d.pop("requested_at")

        resource_id = d.pop("resource_id")

        resource_type = d.pop("resource_type")

        source_user_id = d.pop("source_user_id")

        target_user_id = d.pop("target_user_id")

        transfer_id = d.pop("transfer_id")

        updated_at = d.pop("updated_at")

        def _parse_actor_user_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        actor_user_id = _parse_actor_user_id(d.pop("actor_user_id", UNSET))

        def _parse_resource_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        resource_name = _parse_resource_name(d.pop("resource_name", UNSET))

        ownership_transfer_resource = cls(
            requested_at=requested_at,
            resource_id=resource_id,
            resource_type=resource_type,
            source_user_id=source_user_id,
            target_user_id=target_user_id,
            transfer_id=transfer_id,
            updated_at=updated_at,
            actor_user_id=actor_user_id,
            resource_name=resource_name,
        )

        ownership_transfer_resource.additional_properties = d
        return ownership_transfer_resource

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
