from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.package_definition_response_data_type_0 import (
        PackageDefinitionResponseDataType0,
    )


T = TypeVar("T", bound="PackageDefinitionResponse")


@_attrs_define
class PackageDefinitionResponse:
    data: None | PackageDefinitionResponseDataType0 | Unset = UNSET
    """ The JSON representation of the package. """
    entry_id: None | str | Unset = UNSET
    """ The entry ID of the upload that contains the package. """
    snapshot_package_id: None | str | Unset = UNSET
    """ The sha1 based 40-digit long unique ID for the package. """
    snapshot_section_id: None | str | Unset = UNSET
    """ The section definition ID to be used to retrieve package. """
    snapshot_section_ids: list[Any] | None | Unset = UNSET
    """ A list of section unique IDs defined in this package. """
    upload_id: None | str | Unset = UNSET
    """ The upload ID of the upload that contains the package. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.package_definition_response_data_type_0 import (
            PackageDefinitionResponseDataType0,
        )

        data: dict[str, Any] | None | Unset
        if isinstance(self.data, Unset):
            data = UNSET
        elif isinstance(self.data, PackageDefinitionResponseDataType0):
            data = self.data.to_dict()
        else:
            data = self.data

        entry_id: None | str | Unset
        if isinstance(self.entry_id, Unset):
            entry_id = UNSET
        else:
            entry_id = self.entry_id

        snapshot_package_id: None | str | Unset
        if isinstance(self.snapshot_package_id, Unset):
            snapshot_package_id = UNSET
        else:
            snapshot_package_id = self.snapshot_package_id

        snapshot_section_id: None | str | Unset
        if isinstance(self.snapshot_section_id, Unset):
            snapshot_section_id = UNSET
        else:
            snapshot_section_id = self.snapshot_section_id

        snapshot_section_ids: list[Any] | None | Unset
        if isinstance(self.snapshot_section_ids, Unset):
            snapshot_section_ids = UNSET
        elif isinstance(self.snapshot_section_ids, list):
            snapshot_section_ids = self.snapshot_section_ids

        else:
            snapshot_section_ids = self.snapshot_section_ids

        upload_id: None | str | Unset
        if isinstance(self.upload_id, Unset):
            upload_id = UNSET
        else:
            upload_id = self.upload_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if data is not UNSET:
            field_dict["data"] = data
        if entry_id is not UNSET:
            field_dict["entry_id"] = entry_id
        if snapshot_package_id is not UNSET:
            field_dict["snapshot_package_id"] = snapshot_package_id
        if snapshot_section_id is not UNSET:
            field_dict["snapshot_section_id"] = snapshot_section_id
        if snapshot_section_ids is not UNSET:
            field_dict["snapshot_section_ids"] = snapshot_section_ids
        if upload_id is not UNSET:
            field_dict["upload_id"] = upload_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.package_definition_response_data_type_0 import (
            PackageDefinitionResponseDataType0,
        )

        d = dict(src_dict)

        def _parse_data(
            data: object,
        ) -> None | PackageDefinitionResponseDataType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                data_type_0 = PackageDefinitionResponseDataType0.from_dict(data)

                return data_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PackageDefinitionResponseDataType0 | Unset, data)

        data = _parse_data(d.pop("data", UNSET))

        def _parse_entry_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        entry_id = _parse_entry_id(d.pop("entry_id", UNSET))

        def _parse_snapshot_package_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        snapshot_package_id = _parse_snapshot_package_id(
            d.pop("snapshot_package_id", UNSET)
        )

        def _parse_snapshot_section_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        snapshot_section_id = _parse_snapshot_section_id(
            d.pop("snapshot_section_id", UNSET)
        )

        def _parse_snapshot_section_ids(data: object) -> list[Any] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                snapshot_section_ids_type_0 = cast(list[Any], data)

                return snapshot_section_ids_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[Any] | None | Unset, data)

        snapshot_section_ids = _parse_snapshot_section_ids(
            d.pop("snapshot_section_ids", UNSET)
        )

        def _parse_upload_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        upload_id = _parse_upload_id(d.pop("upload_id", UNSET))

        package_definition_response = cls(
            data=data,
            entry_id=entry_id,
            snapshot_package_id=snapshot_package_id,
            snapshot_section_id=snapshot_section_id,
            snapshot_section_ids=snapshot_section_ids,
            upload_id=upload_id,
        )

        package_definition_response.additional_properties = d
        return package_definition_response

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
