from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.pagination_response import PaginationResponse
    from ..models.upload_proc_data import UploadProcData
    from ..models.upload_proc_data_query import UploadProcDataQuery


T = TypeVar("T", bound="UploadProcDataQueryResponse")


@_attrs_define
class UploadProcDataQueryResponse:
    pagination: PaginationResponse
    query: UploadProcDataQuery
    data: list[UploadProcData] | None | Unset = UNSET
    """ The upload data as a list. Each item is a dictionary with the data for each
    upload. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        pagination = self.pagination.to_dict()

        query = self.query.to_dict()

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

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "pagination": pagination,
                "query": query,
            }
        )
        if data is not UNSET:
            field_dict["data"] = data

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.pagination_response import PaginationResponse
        from ..models.upload_proc_data import UploadProcData
        from ..models.upload_proc_data_query import UploadProcDataQuery

        d = dict(src_dict)
        pagination = PaginationResponse.from_dict(d.pop("pagination"))

        query = UploadProcDataQuery.from_dict(d.pop("query"))

        def _parse_data(data: object) -> list[UploadProcData] | None | Unset:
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
                    data_type_0_item = UploadProcData.from_dict(data_type_0_item_data)

                    data_type_0.append(data_type_0_item)

                return data_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[UploadProcData] | None | Unset, data)

        data = _parse_data(d.pop("data", UNSET))

        upload_proc_data_query_response = cls(
            pagination=pagination,
            query=query,
            data=data,
        )

        upload_proc_data_query_response.additional_properties = d
        return upload_proc_data_query_response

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
