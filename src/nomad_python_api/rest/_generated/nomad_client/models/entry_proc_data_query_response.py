from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.entry_proc_data import EntryProcData
    from ..models.pagination_response import PaginationResponse
    from ..models.upload_proc_data import UploadProcData


T = TypeVar("T", bound="EntryProcDataQueryResponse")


@_attrs_define
class EntryProcDataQueryResponse:
    pagination: PaginationResponse
    data: list[EntryProcData] | None | Unset = UNSET
    """ The entries data as a list. Each item is a dictionary with the data for one entry. """
    processing_failed: int | None | Unset = UNSET
    """ Number of entries that failed to process. """
    processing_successful: int | None | Unset = UNSET
    """ Number of entries that has been processed successfully. """
    upload: None | Unset | UploadProcData = UNSET
    """ The upload processing data of the upload. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.upload_proc_data import UploadProcData

        pagination = self.pagination.to_dict()

        data: list[dict[str, Any]] | None | Unset
        if isinstance(self.data, Unset):
            data = UNSET
        elif isinstance(self.data, list):
            data = []
            for data_type_0_item_data in self.data:
                data_type_0_item = data_type_0_item_data.to_dict()
                data.append(data_type_0_item)

        else:
            data = self.data

        processing_failed: int | None | Unset
        if isinstance(self.processing_failed, Unset):
            processing_failed = UNSET
        else:
            processing_failed = self.processing_failed

        processing_successful: int | None | Unset
        if isinstance(self.processing_successful, Unset):
            processing_successful = UNSET
        else:
            processing_successful = self.processing_successful

        upload: dict[str, Any] | None | Unset
        if isinstance(self.upload, Unset):
            upload = UNSET
        elif isinstance(self.upload, UploadProcData):
            upload = self.upload.to_dict()
        else:
            upload = self.upload

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "pagination": pagination,
            }
        )
        if data is not UNSET:
            field_dict["data"] = data
        if processing_failed is not UNSET:
            field_dict["processing_failed"] = processing_failed
        if processing_successful is not UNSET:
            field_dict["processing_successful"] = processing_successful
        if upload is not UNSET:
            field_dict["upload"] = upload

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.entry_proc_data import EntryProcData
        from ..models.pagination_response import PaginationResponse
        from ..models.upload_proc_data import UploadProcData

        d = dict(src_dict)
        pagination = PaginationResponse.from_dict(d.pop("pagination"))

        def _parse_data(data: object) -> list[EntryProcData] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                data_type_0 = []
                _data_type_0 = data
                for data_type_0_item_data in _data_type_0:
                    data_type_0_item = EntryProcData.from_dict(data_type_0_item_data)

                    data_type_0.append(data_type_0_item)

                return data_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryProcData] | None | Unset, data)

        data = _parse_data(d.pop("data", UNSET))

        def _parse_processing_failed(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        processing_failed = _parse_processing_failed(d.pop("processing_failed", UNSET))

        def _parse_processing_successful(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        processing_successful = _parse_processing_successful(
            d.pop("processing_successful", UNSET)
        )

        def _parse_upload(data: object) -> None | Unset | UploadProcData:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                upload_type_0 = UploadProcData.from_dict(data)

                return upload_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Unset | UploadProcData, data)

        upload = _parse_upload(d.pop("upload", UNSET))

        entry_proc_data_query_response = cls(
            pagination=pagination,
            data=data,
            processing_failed=processing_failed,
            processing_successful=processing_successful,
            upload=upload,
        )

        entry_proc_data_query_response.additional_properties = d
        return entry_proc_data_query_response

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
