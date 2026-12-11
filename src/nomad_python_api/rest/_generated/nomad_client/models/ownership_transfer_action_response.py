from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.ownership_transfer_action_response_result_type_0 import (
        OwnershipTransferActionResponseResultType0,
    )


T = TypeVar("T", bound="OwnershipTransferActionResponse")


@_attrs_define
class OwnershipTransferActionResponse:
    resource_type: str
    transfer_id: str
    resource_id: None | str | Unset = UNSET
    result: None | OwnershipTransferActionResponseResultType0 | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.ownership_transfer_action_response_result_type_0 import (
            OwnershipTransferActionResponseResultType0,
        )

        resource_type = self.resource_type

        transfer_id = self.transfer_id

        resource_id: None | str | Unset
        if isinstance(self.resource_id, Unset):
            resource_id = UNSET
        else:
            resource_id = self.resource_id

        result: dict[str, Any] | None | Unset
        if isinstance(self.result, Unset):
            result = UNSET
        elif isinstance(self.result, OwnershipTransferActionResponseResultType0):
            result = self.result.to_dict()
        else:
            result = self.result

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "resource_type": resource_type,
                "transfer_id": transfer_id,
            }
        )
        if resource_id is not UNSET:
            field_dict["resource_id"] = resource_id
        if result is not UNSET:
            field_dict["result"] = result

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.ownership_transfer_action_response_result_type_0 import (
            OwnershipTransferActionResponseResultType0,
        )

        d = dict(src_dict)
        resource_type = d.pop("resource_type")

        transfer_id = d.pop("transfer_id")

        def _parse_resource_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        resource_id = _parse_resource_id(d.pop("resource_id", UNSET))

        def _parse_result(
            data: object,
        ) -> None | OwnershipTransferActionResponseResultType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                result_type_0 = OwnershipTransferActionResponseResultType0.from_dict(
                    data
                )

                return result_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | OwnershipTransferActionResponseResultType0 | Unset, data)

        result = _parse_result(d.pop("result", UNSET))

        ownership_transfer_action_response = cls(
            resource_type=resource_type,
            transfer_id=transfer_id,
            resource_id=resource_id,
            result=result,
        )

        ownership_transfer_action_response.additional_properties = d
        return ownership_transfer_action_response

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
