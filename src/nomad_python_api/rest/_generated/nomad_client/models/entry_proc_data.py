from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.entry_proc_data_entry_metadata_type_0 import (
        EntryProcDataEntryMetadataType0,
    )


T = TypeVar("T", bound="EntryProcData")


@_attrs_define
class EntryProcData:
    entry_create_time: datetime.datetime
    entry_id: str
    errors: list[str]
    """ A list of error messages that occurred during the last processing """
    mainfile: str
    parser_name: str
    process_running: bool
    """ If a process is running """
    upload_id: str
    warnings: list[str]
    """ A list of warning messages that occurred during the last processing """
    complete_time: datetime.datetime | None | Unset = UNSET
    """ Date and time of the completion of the last process """
    current_process: None | str | Unset = UNSET
    """ Name of the current or last completed process """
    entry_metadata: EntryProcDataEntryMetadataType0 | None | Unset = UNSET
    last_status_message: None | str | Unset = UNSET
    """ A short, human readable message from the current process, with information about what the current process is
    doing, or information about the completion (successful or not) of the last process, if no process is currently
    running. """
    mainfile_key: None | str | Unset = UNSET
    process_status: str | Unset = "READY"
    """ The status of the current or last completed process """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.entry_proc_data_entry_metadata_type_0 import (
            EntryProcDataEntryMetadataType0,
        )

        entry_create_time = self.entry_create_time.isoformat()

        entry_id = self.entry_id

        errors = self.errors

        mainfile = self.mainfile

        parser_name = self.parser_name

        process_running = self.process_running

        upload_id = self.upload_id

        warnings = self.warnings

        complete_time: None | str | Unset
        if isinstance(self.complete_time, Unset):
            complete_time = UNSET
        elif isinstance(self.complete_time, datetime.datetime):
            complete_time = self.complete_time.isoformat()
        else:
            complete_time = self.complete_time

        current_process: None | str | Unset
        if isinstance(self.current_process, Unset):
            current_process = UNSET
        else:
            current_process = self.current_process

        entry_metadata: dict[str, Any] | None | Unset
        if isinstance(self.entry_metadata, Unset):
            entry_metadata = UNSET
        elif isinstance(self.entry_metadata, EntryProcDataEntryMetadataType0):
            entry_metadata = self.entry_metadata.to_dict()
        else:
            entry_metadata = self.entry_metadata

        last_status_message: None | str | Unset
        if isinstance(self.last_status_message, Unset):
            last_status_message = UNSET
        else:
            last_status_message = self.last_status_message

        mainfile_key: None | str | Unset
        if isinstance(self.mainfile_key, Unset):
            mainfile_key = UNSET
        else:
            mainfile_key = self.mainfile_key

        process_status = self.process_status

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "entry_create_time": entry_create_time,
                "entry_id": entry_id,
                "errors": errors,
                "mainfile": mainfile,
                "parser_name": parser_name,
                "process_running": process_running,
                "upload_id": upload_id,
                "warnings": warnings,
            }
        )
        if complete_time is not UNSET:
            field_dict["complete_time"] = complete_time
        if current_process is not UNSET:
            field_dict["current_process"] = current_process
        if entry_metadata is not UNSET:
            field_dict["entry_metadata"] = entry_metadata
        if last_status_message is not UNSET:
            field_dict["last_status_message"] = last_status_message
        if mainfile_key is not UNSET:
            field_dict["mainfile_key"] = mainfile_key
        if process_status is not UNSET:
            field_dict["process_status"] = process_status

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.entry_proc_data_entry_metadata_type_0 import (
            EntryProcDataEntryMetadataType0,
        )

        d = dict(src_dict)
        entry_create_time = isoparse(d.pop("entry_create_time"))

        entry_id = d.pop("entry_id")

        errors = cast(list[str], d.pop("errors"))

        mainfile = d.pop("mainfile")

        parser_name = d.pop("parser_name")

        process_running = d.pop("process_running")

        upload_id = d.pop("upload_id")

        warnings = cast(list[str], d.pop("warnings"))

        def _parse_complete_time(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                complete_time_type_0 = isoparse(data)

                return complete_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        complete_time = _parse_complete_time(d.pop("complete_time", UNSET))

        def _parse_current_process(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        current_process = _parse_current_process(d.pop("current_process", UNSET))

        def _parse_entry_metadata(
            data: object,
        ) -> EntryProcDataEntryMetadataType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                entry_metadata_type_0 = EntryProcDataEntryMetadataType0.from_dict(data)

                return entry_metadata_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryProcDataEntryMetadataType0 | None | Unset, data)

        entry_metadata = _parse_entry_metadata(d.pop("entry_metadata", UNSET))

        def _parse_last_status_message(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        last_status_message = _parse_last_status_message(
            d.pop("last_status_message", UNSET)
        )

        def _parse_mainfile_key(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        mainfile_key = _parse_mainfile_key(d.pop("mainfile_key", UNSET))

        process_status = d.pop("process_status", UNSET)

        entry_proc_data = cls(
            entry_create_time=entry_create_time,
            entry_id=entry_id,
            errors=errors,
            mainfile=mainfile,
            parser_name=parser_name,
            process_running=process_running,
            upload_id=upload_id,
            warnings=warnings,
            complete_time=complete_time,
            current_process=current_process,
            entry_metadata=entry_metadata,
            last_status_message=last_status_message,
            mainfile_key=mainfile_key,
            process_status=process_status,
        )

        entry_proc_data.additional_properties = d
        return entry_proc_data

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
