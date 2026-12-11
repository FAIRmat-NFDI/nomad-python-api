from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="UploadProcDataQuery")


@_attrs_define
class UploadProcDataQuery:
    doi: list[str] | None | Unset = UNSET
    """ Search for uploads matching the given doi. Multiple values can be specified. """
    is_owned: bool | None | Unset = UNSET
    """ If True: only include owned uploads.
    If False: only include shared uploads.
    If unset: include everything. """
    is_processing: bool | None | Unset = UNSET
    """ If True, only include currently processing uploads.
    If False, do not include currently processing uploads.
    If unset, include everything. """
    is_published: bool | None | Unset = UNSET
    """ If True: only include published uploads.
    If False: only include unpublished uploads.
    If unset: include everything. """
    process_status: None | str | Unset = UNSET
    """ Search by the process status. """
    upload_id: list[str] | None | Unset = UNSET
    """ Search for uploads matching the given id. Multiple values can be specified. """
    upload_name: list[str] | None | Unset = UNSET
    """ Search for uploads by upload_name.

    Implicit exact form:
    - `upload_name=value`

    Explicit form:
    - `upload_name={"value":"name","type":"exact"}`
    - `upload_name={"value":"term","type":"fuzzy"}`

    Multiple values can be specified. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        doi: list[str] | None | Unset
        if isinstance(self.doi, Unset):
            doi = UNSET
        elif isinstance(self.doi, list):
            doi = self.doi

        else:
            doi = self.doi

        is_owned: bool | None | Unset
        if isinstance(self.is_owned, Unset):
            is_owned = UNSET
        else:
            is_owned = self.is_owned

        is_processing: bool | None | Unset
        if isinstance(self.is_processing, Unset):
            is_processing = UNSET
        else:
            is_processing = self.is_processing

        is_published: bool | None | Unset
        if isinstance(self.is_published, Unset):
            is_published = UNSET
        else:
            is_published = self.is_published

        process_status: None | str | Unset
        if isinstance(self.process_status, Unset):
            process_status = UNSET
        else:
            process_status = self.process_status

        upload_id: list[str] | None | Unset
        if isinstance(self.upload_id, Unset):
            upload_id = UNSET
        elif isinstance(self.upload_id, list):
            upload_id = self.upload_id

        else:
            upload_id = self.upload_id

        upload_name: list[str] | None | Unset
        if isinstance(self.upload_name, Unset):
            upload_name = UNSET
        elif isinstance(self.upload_name, list):
            upload_name = self.upload_name

        else:
            upload_name = self.upload_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if doi is not UNSET:
            field_dict["doi"] = doi
        if is_owned is not UNSET:
            field_dict["is_owned"] = is_owned
        if is_processing is not UNSET:
            field_dict["is_processing"] = is_processing
        if is_published is not UNSET:
            field_dict["is_published"] = is_published
        if process_status is not UNSET:
            field_dict["process_status"] = process_status
        if upload_id is not UNSET:
            field_dict["upload_id"] = upload_id
        if upload_name is not UNSET:
            field_dict["upload_name"] = upload_name

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_doi(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                doi_type_0 = cast(list[str], data)

                return doi_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        doi = _parse_doi(d.pop("doi", UNSET))

        def _parse_is_owned(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        is_owned = _parse_is_owned(d.pop("is_owned", UNSET))

        def _parse_is_processing(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        is_processing = _parse_is_processing(d.pop("is_processing", UNSET))

        def _parse_is_published(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        is_published = _parse_is_published(d.pop("is_published", UNSET))

        def _parse_process_status(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        process_status = _parse_process_status(d.pop("process_status", UNSET))

        def _parse_upload_id(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                upload_id_type_0 = cast(list[str], data)

                return upload_id_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        upload_id = _parse_upload_id(d.pop("upload_id", UNSET))

        def _parse_upload_name(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                upload_name_type_0 = cast(list[str], data)

                return upload_name_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        upload_name = _parse_upload_name(d.pop("upload_name", UNSET))

        upload_proc_data_query = cls(
            doi=doi,
            is_owned=is_owned,
            is_processing=is_processing,
            is_published=is_published,
            process_status=process_status,
            upload_id=upload_id,
            upload_name=upload_name,
        )

        upload_proc_data_query.additional_properties = d
        return upload_proc_data_query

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
