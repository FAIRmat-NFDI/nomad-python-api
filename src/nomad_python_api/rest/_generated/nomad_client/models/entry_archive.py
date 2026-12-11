from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.entry_archive_archive_type_0 import EntryArchiveArchiveType0


T = TypeVar("T", bound="EntryArchive")


@_attrs_define
class EntryArchive:
    archive: EntryArchiveArchiveType0 | None | Unset = UNSET
    entry_id: None | str | Unset = UNSET
    parser_name: None | str | Unset = UNSET
    upload_id: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.entry_archive_archive_type_0 import EntryArchiveArchiveType0

        archive: dict[str, Any] | None | Unset
        if isinstance(self.archive, Unset):
            archive = UNSET
        elif isinstance(self.archive, EntryArchiveArchiveType0):
            archive = self.archive.to_dict()
        else:
            archive = self.archive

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

        upload_id: None | str | Unset
        if isinstance(self.upload_id, Unset):
            upload_id = UNSET
        else:
            upload_id = self.upload_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if archive is not UNSET:
            field_dict["archive"] = archive
        if entry_id is not UNSET:
            field_dict["entry_id"] = entry_id
        if parser_name is not UNSET:
            field_dict["parser_name"] = parser_name
        if upload_id is not UNSET:
            field_dict["upload_id"] = upload_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.entry_archive_archive_type_0 import EntryArchiveArchiveType0

        d = dict(src_dict)

        def _parse_archive(data: object) -> EntryArchiveArchiveType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                archive_type_0 = EntryArchiveArchiveType0.from_dict(data)

                return archive_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryArchiveArchiveType0 | None | Unset, data)

        archive = _parse_archive(d.pop("archive", UNSET))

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

        def _parse_upload_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_id = _parse_upload_id(d.pop("upload_id", UNSET))

        entry_archive = cls(
            archive=archive,
            entry_id=entry_id,
            parser_name=parser_name,
            upload_id=upload_id,
        )

        entry_archive.additional_properties = d
        return entry_archive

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
