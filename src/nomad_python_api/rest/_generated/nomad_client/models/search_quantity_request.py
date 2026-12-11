from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.nomad_app_v1_models_pagination_pagination import (
        NomadAppV1ModelsPaginationPagination,
    )
    from ..models.search_quantity_query import SearchQuantityQuery


T = TypeVar("T", bound="SearchQuantityRequest")


@_attrs_define
class SearchQuantityRequest:
    pagination: NomadAppV1ModelsPaginationPagination
    """ Defines the order, size, and page of results. """
    app_path: None | str | Unset = UNSET
    """ Path of the app in which the search quantities should be searched for. """
    query: SearchQuantityQuery | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        pagination = self.pagination.to_dict()

        app_path: None | str | Unset
        if isinstance(self.app_path, Unset):
            app_path = UNSET
        else:
            app_path = self.app_path

        query: dict[str, Any] | Unset = UNSET
        if not isinstance(self.query, Unset):
            query = self.query.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "pagination": pagination,
            }
        )
        if app_path is not UNSET:
            field_dict["app_path"] = app_path
        if query is not UNSET:
            field_dict["query"] = query

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.nomad_app_v1_models_pagination_pagination import (
            NomadAppV1ModelsPaginationPagination,
        )
        from ..models.search_quantity_query import SearchQuantityQuery

        d = dict(src_dict)
        pagination = NomadAppV1ModelsPaginationPagination.from_dict(d.pop("pagination"))

        def _parse_app_path(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        app_path = _parse_app_path(d.pop("app_path", UNSET))

        _query = d.pop("query", UNSET)
        query: SearchQuantityQuery | Unset
        if isinstance(_query, Unset):
            query = UNSET
        else:
            query = SearchQuantityQuery.from_dict(_query)

        search_quantity_request = cls(
            pagination=pagination,
            app_path=app_path,
            query=query,
        )

        search_quantity_request.additional_properties = d
        return search_quantity_request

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
