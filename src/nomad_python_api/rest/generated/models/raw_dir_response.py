from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.pagination_response import PaginationResponse
    from ..models.raw_dir_directory_metadata import RawDirDirectoryMetadata
    from ..models.raw_dir_file_metadata import RawDirFileMetadata


T = TypeVar("T", bound="RawDirResponse")


@_attrs_define
class RawDirResponse:
    access: str
    path: str
    directory_metadata: None | RawDirDirectoryMetadata | Unset = UNSET
    file_metadata: None | RawDirFileMetadata | Unset = UNSET
    pagination: None | PaginationResponse | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.pagination_response import PaginationResponse
        from ..models.raw_dir_directory_metadata import RawDirDirectoryMetadata
        from ..models.raw_dir_file_metadata import RawDirFileMetadata

        access = self.access

        path = self.path

        directory_metadata: dict[str, Any] | None | Unset
        if isinstance(self.directory_metadata, Unset):
            directory_metadata = UNSET
        elif isinstance(self.directory_metadata, RawDirDirectoryMetadata):
            directory_metadata = self.directory_metadata.to_dict()
        else:
            directory_metadata = self.directory_metadata

        file_metadata: dict[str, Any] | None | Unset
        if isinstance(self.file_metadata, Unset):
            file_metadata = UNSET
        elif isinstance(self.file_metadata, RawDirFileMetadata):
            file_metadata = self.file_metadata.to_dict()
        else:
            file_metadata = self.file_metadata

        pagination: dict[str, Any] | None | Unset
        if isinstance(self.pagination, Unset):
            pagination = UNSET
        elif isinstance(self.pagination, PaginationResponse):
            pagination = self.pagination.to_dict()
        else:
            pagination = self.pagination

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "access": access,
                "path": path,
            }
        )
        if directory_metadata is not UNSET:
            field_dict["directory_metadata"] = directory_metadata
        if file_metadata is not UNSET:
            field_dict["file_metadata"] = file_metadata
        if pagination is not UNSET:
            field_dict["pagination"] = pagination

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.pagination_response import PaginationResponse
        from ..models.raw_dir_directory_metadata import RawDirDirectoryMetadata
        from ..models.raw_dir_file_metadata import RawDirFileMetadata

        d = dict(src_dict)
        access = d.pop("access")

        path = d.pop("path")

        def _parse_directory_metadata(
            data: object,
        ) -> None | RawDirDirectoryMetadata | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                directory_metadata_type_0 = RawDirDirectoryMetadata.from_dict(data)

                return directory_metadata_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | RawDirDirectoryMetadata | Unset, data)

        directory_metadata = _parse_directory_metadata(
            d.pop("directory_metadata", UNSET)
        )

        def _parse_file_metadata(data: object) -> None | RawDirFileMetadata | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                file_metadata_type_0 = RawDirFileMetadata.from_dict(data)

                return file_metadata_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | RawDirFileMetadata | Unset, data)

        file_metadata = _parse_file_metadata(d.pop("file_metadata", UNSET))

        def _parse_pagination(data: object) -> None | PaginationResponse | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pagination_type_0 = PaginationResponse.from_dict(data)

                return pagination_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PaginationResponse | Unset, data)

        pagination = _parse_pagination(d.pop("pagination", UNSET))

        raw_dir_response = cls(
            access=access,
            path=path,
            directory_metadata=directory_metadata,
            file_metadata=file_metadata,
            pagination=pagination,
        )

        raw_dir_response.additional_properties = d
        return raw_dir_response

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
