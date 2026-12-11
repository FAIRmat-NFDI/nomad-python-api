from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.entry_raw_dir_file import EntryRawDirFile


T = TypeVar("T", bound="EntryRawDir")


@_attrs_define
class EntryRawDir:
    entry_id: None | str | Unset = UNSET
    files: list[EntryRawDirFile] | None | Unset = UNSET
    mainfile: None | str | Unset = UNSET
    mainfile_key: None | str | Unset = UNSET
    upload_id: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        entry_id: None | str | Unset
        if isinstance(self.entry_id, Unset):
            entry_id = UNSET
        else:
            entry_id = self.entry_id

        files: list[dict[str, Any]] | None | Unset
        if isinstance(self.files, Unset):
            files = UNSET
        elif isinstance(self.files, list):
            files = []
            for files_type_0_item_data in self.files:
                files_type_0_item = files_type_0_item_data.to_dict()
                files.append(files_type_0_item)

        else:
            files = self.files

        mainfile: None | str | Unset
        if isinstance(self.mainfile, Unset):
            mainfile = UNSET
        else:
            mainfile = self.mainfile

        mainfile_key: None | str | Unset
        if isinstance(self.mainfile_key, Unset):
            mainfile_key = UNSET
        else:
            mainfile_key = self.mainfile_key

        upload_id: None | str | Unset
        if isinstance(self.upload_id, Unset):
            upload_id = UNSET
        else:
            upload_id = self.upload_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if entry_id is not UNSET:
            field_dict["entry_id"] = entry_id
        if files is not UNSET:
            field_dict["files"] = files
        if mainfile is not UNSET:
            field_dict["mainfile"] = mainfile
        if mainfile_key is not UNSET:
            field_dict["mainfile_key"] = mainfile_key
        if upload_id is not UNSET:
            field_dict["upload_id"] = upload_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.entry_raw_dir_file import EntryRawDirFile

        d = dict(src_dict)

        def _parse_entry_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        entry_id = _parse_entry_id(d.pop("entry_id", UNSET))

        def _parse_files(data: object) -> list[EntryRawDirFile] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                files_type_0 = []
                _files_type_0 = data
                for files_type_0_item_data in _files_type_0:
                    files_type_0_item = EntryRawDirFile.from_dict(
                        files_type_0_item_data
                    )

                    files_type_0.append(files_type_0_item)

                return files_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryRawDirFile] | None | Unset, data)

        files = _parse_files(d.pop("files", UNSET))

        def _parse_mainfile(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        mainfile = _parse_mainfile(d.pop("mainfile", UNSET))

        def _parse_mainfile_key(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        mainfile_key = _parse_mainfile_key(d.pop("mainfile_key", UNSET))

        def _parse_upload_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_id = _parse_upload_id(d.pop("upload_id", UNSET))

        entry_raw_dir = cls(
            entry_id=entry_id,
            files=files,
            mainfile=mainfile,
            mainfile_key=mainfile_key,
            upload_id=upload_id,
        )

        entry_raw_dir.additional_properties = d
        return entry_raw_dir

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
