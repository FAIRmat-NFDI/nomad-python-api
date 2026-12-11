from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import (
    TYPE_CHECKING,
    Any,
    Literal,
    TypeVar,
    cast,
)

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.action_record_input_data import ActionRecordInputData
    from ..models.action_record_signal_input_requests_item import (
        ActionRecordSignalInputRequestsItem,
    )
    from ..models.action_record_signal_inputs_submitted_item import (
        ActionRecordSignalInputsSubmittedItem,
    )


T = TypeVar("T", bound="ActionRecord")


@_attrs_define
class ActionRecord:
    """API response DTO; repository records live in ``nomad.actions.domain``."""

    action_id: str
    action_instance_id: str
    created_at: datetime.datetime
    status: str
    updated_at: datetime.datetime
    user_id: str
    input_data: ActionRecordInputData | Unset = UNSET
    priority_fairness_key: Literal["user_id"] | None | Unset = UNSET
    priority_key: int | None | Unset = UNSET
    results: Any | Unset = UNSET
    signal_input_requests: list[ActionRecordSignalInputRequestsItem] | Unset = UNSET
    signal_inputs_submitted: list[ActionRecordSignalInputsSubmittedItem] | Unset = UNSET
    upload_id: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        action_id = self.action_id

        action_instance_id = self.action_instance_id

        created_at = self.created_at.isoformat()

        status = self.status

        updated_at = self.updated_at.isoformat()

        user_id = self.user_id

        input_data: dict[str, Any] | Unset = UNSET
        if not isinstance(self.input_data, Unset):
            input_data = self.input_data.to_dict()

        priority_fairness_key: Literal["user_id"] | None | Unset
        if isinstance(self.priority_fairness_key, Unset):
            priority_fairness_key = UNSET
        else:
            priority_fairness_key = self.priority_fairness_key

        priority_key: int | None | Unset
        if isinstance(self.priority_key, Unset):
            priority_key = UNSET
        else:
            priority_key = self.priority_key

        results = self.results

        signal_input_requests: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.signal_input_requests, Unset):
            signal_input_requests = []
            for signal_input_requests_item_data in self.signal_input_requests:
                signal_input_requests_item = signal_input_requests_item_data.to_dict()
                signal_input_requests.append(signal_input_requests_item)

        signal_inputs_submitted: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.signal_inputs_submitted, Unset):
            signal_inputs_submitted = []
            for signal_inputs_submitted_item_data in self.signal_inputs_submitted:
                signal_inputs_submitted_item = (
                    signal_inputs_submitted_item_data.to_dict()
                )
                signal_inputs_submitted.append(signal_inputs_submitted_item)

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
                "user_id": user_id,
            }
        )
        if input_data is not UNSET:
            field_dict["input_data"] = input_data
        if priority_fairness_key is not UNSET:
            field_dict["priority_fairness_key"] = priority_fairness_key
        if priority_key is not UNSET:
            field_dict["priority_key"] = priority_key
        if results is not UNSET:
            field_dict["results"] = results
        if signal_input_requests is not UNSET:
            field_dict["signal_input_requests"] = signal_input_requests
        if signal_inputs_submitted is not UNSET:
            field_dict["signal_inputs_submitted"] = signal_inputs_submitted
        if upload_id is not UNSET:
            field_dict["upload_id"] = upload_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.action_record_input_data import ActionRecordInputData
        from ..models.action_record_signal_input_requests_item import (
            ActionRecordSignalInputRequestsItem,
        )
        from ..models.action_record_signal_inputs_submitted_item import (
            ActionRecordSignalInputsSubmittedItem,
        )

        d = dict(src_dict)
        action_id = d.pop("action_id")

        action_instance_id = d.pop("action_instance_id")

        created_at = isoparse(d.pop("created_at"))

        status = d.pop("status")

        updated_at = isoparse(d.pop("updated_at"))

        user_id = d.pop("user_id")

        _input_data = d.pop("input_data", UNSET)
        input_data: ActionRecordInputData | Unset
        if isinstance(_input_data, Unset):
            input_data = UNSET
        else:
            input_data = ActionRecordInputData.from_dict(_input_data)

        def _parse_priority_fairness_key(
            data: object,
        ) -> Literal["user_id"] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            priority_fairness_key_type_0 = cast(Literal["user_id"], data)
            if priority_fairness_key_type_0 != "user_id":
                raise ValueError(
                    f"priority_fairness_key_type_0 must match const 'user_id', got '{priority_fairness_key_type_0}'"
                )
            return priority_fairness_key_type_0
            return cast(Literal["user_id"] | None | Unset, data)

        priority_fairness_key = _parse_priority_fairness_key(
            d.pop("priority_fairness_key", UNSET)
        )

        def _parse_priority_key(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        priority_key = _parse_priority_key(d.pop("priority_key", UNSET))

        results = d.pop("results", UNSET)

        _signal_input_requests = d.pop("signal_input_requests", UNSET)
        signal_input_requests: list[ActionRecordSignalInputRequestsItem] | Unset = UNSET
        if _signal_input_requests is not UNSET:
            signal_input_requests = []
            for signal_input_requests_item_data in _signal_input_requests:
                signal_input_requests_item = (
                    ActionRecordSignalInputRequestsItem.from_dict(
                        signal_input_requests_item_data
                    )
                )

                signal_input_requests.append(signal_input_requests_item)

        _signal_inputs_submitted = d.pop("signal_inputs_submitted", UNSET)
        signal_inputs_submitted: list[ActionRecordSignalInputsSubmittedItem] | Unset = (
            UNSET
        )
        if _signal_inputs_submitted is not UNSET:
            signal_inputs_submitted = []
            for signal_inputs_submitted_item_data in _signal_inputs_submitted:
                signal_inputs_submitted_item = (
                    ActionRecordSignalInputsSubmittedItem.from_dict(
                        signal_inputs_submitted_item_data
                    )
                )

                signal_inputs_submitted.append(signal_inputs_submitted_item)

        def _parse_upload_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_id = _parse_upload_id(d.pop("upload_id", UNSET))

        action_record = cls(
            action_id=action_id,
            action_instance_id=action_instance_id,
            created_at=created_at,
            status=status,
            updated_at=updated_at,
            user_id=user_id,
            input_data=input_data,
            priority_fairness_key=priority_fairness_key,
            priority_key=priority_key,
            results=results,
            signal_input_requests=signal_input_requests,
            signal_inputs_submitted=signal_inputs_submitted,
            upload_id=upload_id,
        )

        action_record.additional_properties = d
        return action_record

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
