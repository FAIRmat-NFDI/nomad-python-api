from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.action_summary_record_signal_input_requests_item import (
        ActionSummaryRecordSignalInputRequestsItem,
    )


T = TypeVar("T", bound="ActionSummaryRecord")


@_attrs_define
class ActionSummaryRecord:
    action_id: str
    action_instance_id: str
    created_at: datetime.datetime
    status: str
    updated_at: datetime.datetime
    signal_input_requests: list[ActionSummaryRecordSignalInputRequestsItem] | Unset = (
        UNSET
    )
    upload_id: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        action_id = self.action_id

        action_instance_id = self.action_instance_id

        created_at = self.created_at.isoformat()

        status = self.status

        updated_at = self.updated_at.isoformat()

        signal_input_requests: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.signal_input_requests, Unset):
            signal_input_requests = []
            for signal_input_requests_item_data in self.signal_input_requests:
                signal_input_requests_item = signal_input_requests_item_data.to_dict()
                signal_input_requests.append(signal_input_requests_item)

        upload_id: None | str | Unset
        if isinstance(self.upload_id, Unset):
            upload_id = UNSET
        else:
            upload_id = self.upload_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "action_id": action_id,
                "action_instance_id": action_instance_id,
                "created_at": created_at,
                "status": status,
                "updated_at": updated_at,
            }
        )
        if signal_input_requests is not UNSET:
            field_dict["signal_input_requests"] = signal_input_requests
        if upload_id is not UNSET:
            field_dict["upload_id"] = upload_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.action_summary_record_signal_input_requests_item import (
            ActionSummaryRecordSignalInputRequestsItem,
        )

        d = dict(src_dict)
        action_id = d.pop("action_id")

        action_instance_id = d.pop("action_instance_id")

        created_at = isoparse(d.pop("created_at"))

        status = d.pop("status")

        updated_at = isoparse(d.pop("updated_at"))

        _signal_input_requests = d.pop("signal_input_requests", UNSET)
        signal_input_requests: (
            list[ActionSummaryRecordSignalInputRequestsItem] | Unset
        ) = UNSET
        if _signal_input_requests is not UNSET:
            signal_input_requests = []
            for signal_input_requests_item_data in _signal_input_requests:
                signal_input_requests_item = (
                    ActionSummaryRecordSignalInputRequestsItem.from_dict(
                        signal_input_requests_item_data
                    )
                )

                signal_input_requests.append(signal_input_requests_item)

        def _parse_upload_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_id = _parse_upload_id(d.pop("upload_id", UNSET))

        action_summary_record = cls(
            action_id=action_id,
            action_instance_id=action_instance_id,
            created_at=created_at,
            status=status,
            updated_at=updated_at,
            signal_input_requests=signal_input_requests,
            upload_id=upload_id,
        )

        action_summary_record.additional_properties = d
        return action_summary_record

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
