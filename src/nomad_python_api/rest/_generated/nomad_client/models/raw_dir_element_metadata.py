from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="RawDirElementMetadata")


@_attrs_define
class RawDirElementMetadata:
    """Metadata about an directory *element*, i.e. a file or a directory"""

    is_file: bool
    name: str
    entry_id: None | str | Unset = UNSET
    """ If this is a mainfile: the ID of the corresponding entry. """
    parser_name: None | str | Unset = UNSET
    """ If this is a mainfile: the name of the matched parser. """
    size: int | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        is_file = self.is_file

        name = self.name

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

        size: int | None | Unset
        if isinstance(self.size, Unset):
            size = UNSET
        else:
            size = self.size

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "is_file": is_file,
                "name": name,
            }
        )
        if entry_id is not UNSET:
            field_dict["entry_id"] = entry_id
        if parser_name is not UNSET:
            field_dict["parser_name"] = parser_name
        if size is not UNSET:
            field_dict["size"] = size

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        is_file = d.pop("is_file")

        name = d.pop("name")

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

        def _parse_size(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        size = _parse_size(d.pop("size", UNSET))

        raw_dir_element_metadata = cls(
            is_file=is_file,
            name=name,
            entry_id=entry_id,
            parser_name=parser_name,
            size=size,
        )

        raw_dir_element_metadata.additional_properties = d
        return raw_dir_element_metadata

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
