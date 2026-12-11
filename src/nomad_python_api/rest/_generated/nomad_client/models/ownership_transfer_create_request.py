from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.ownership_transfer_create_request_target_user_type import (
    OwnershipTransferCreateRequestTargetUserType,
    check_ownership_transfer_create_request_target_user_type,
)

T = TypeVar("T", bound="OwnershipTransferCreateRequest")


@_attrs_define
class OwnershipTransferCreateRequest:
    resource_id: str
    """ Transfer resource id. """
    resource_type: str
    """ Transfer resource type, e.g. upload. """
    target_user: str
    """ The target user identifier (user_id, username, or email). """
    target_user_type: OwnershipTransferCreateRequestTargetUserType
    """ Type of identifier provided in target_user. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        resource_id = self.resource_id

        resource_type = self.resource_type

        target_user = self.target_user

        target_user_type: str = self.target_user_type

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "resource_id": resource_id,
                "resource_type": resource_type,
                "target_user": target_user,
                "target_user_type": target_user_type,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        resource_id = d.pop("resource_id")

        resource_type = d.pop("resource_type")

        target_user = d.pop("target_user")

        target_user_type = check_ownership_transfer_create_request_target_user_type(
            d.pop("target_user_type")
        )

        ownership_transfer_create_request = cls(
            resource_id=resource_id,
            resource_type=resource_type,
            target_user=target_user,
            target_user_type=target_user_type,
        )

        ownership_transfer_create_request.additional_properties = d
        return ownership_transfer_create_request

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
