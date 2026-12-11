from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.entry_proc_data import EntryProcData
    from ..models.processing_data_archive_type_0 import ProcessingDataArchiveType0


T = TypeVar("T", bound="ProcessingData")


@_attrs_define
class ProcessingData:
    path: str
    upload_id: str
    archive: None | ProcessingDataArchiveType0 | Unset = UNSET
    entry: EntryProcData | None | Unset = UNSET
    entry_id: None | str | Unset = UNSET
    parser_name: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.entry_proc_data import EntryProcData
        from ..models.processing_data_archive_type_0 import ProcessingDataArchiveType0

        path = self.path

        upload_id = self.upload_id

        archive: dict[str, Any] | None | Unset
        if isinstance(self.archive, Unset):
            archive = UNSET
        elif isinstance(self.archive, ProcessingDataArchiveType0):
            archive = self.archive.to_dict()
        else:
            archive = self.archive

        entry: dict[str, Any] | None | Unset
        if isinstance(self.entry, Unset):
            entry = UNSET
        elif isinstance(self.entry, EntryProcData):
            entry = self.entry.to_dict()
        else:
            entry = self.entry

        entry_id: None | str | Unset
        if isinstance(self.entry_id, Unset):
            entry_id = UNSET
        else:
            entry_id = self.entry_id

        parser_name: None | str | Unset
        if isinstance(self.parser_name, Unset):
            parser_name = UNSET
        else:
            parser_name = self.parser_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "path": path,
                "upload_id": upload_id,
            }
        )
        if archive is not UNSET:
            field_dict["archive"] = archive
        if entry is not UNSET:
            field_dict["entry"] = entry
        if entry_id is not UNSET:
            field_dict["entry_id"] = entry_id
        if parser_name is not UNSET:
            field_dict["parser_name"] = parser_name

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.entry_proc_data import EntryProcData
        from ..models.processing_data_archive_type_0 import ProcessingDataArchiveType0

        d = dict(src_dict)
        path = d.pop("path")

        upload_id = d.pop("upload_id")

        def _parse_archive(data: object) -> None | ProcessingDataArchiveType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                archive_type_0 = ProcessingDataArchiveType0.from_dict(data)

                return archive_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | ProcessingDataArchiveType0 | Unset, data)

        archive = _parse_archive(d.pop("archive", UNSET))

        def _parse_entry(data: object) -> EntryProcData | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                entry_type_0 = EntryProcData.from_dict(data)

                return entry_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryProcData | None | Unset, data)

        entry = _parse_entry(d.pop("entry", UNSET))

        def _parse_entry_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        entry_id = _parse_entry_id(d.pop("entry_id", UNSET))

        def _parse_parser_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        parser_name = _parse_parser_name(d.pop("parser_name", UNSET))

        processing_data = cls(
            path=path,
            upload_id=upload_id,
            archive=archive,
            entry=entry,
            entry_id=entry_id,
            parser_name=parser_name,
        )

        processing_data.additional_properties = d
        return processing_data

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
