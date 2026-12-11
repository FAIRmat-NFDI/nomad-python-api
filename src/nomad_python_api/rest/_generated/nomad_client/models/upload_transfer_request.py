from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="UploadTransferRequest")


@_attrs_define
class UploadTransferRequest:
    auth_token: str
    """ Token used to authenticate the upload transfer in the target deployment. You can use the /auth/token API
    endpoint in the target depoyment to retrieve the token. Provide the plain token, do not include the "Bearer" """
    embargo_length: int | None | Unset = UNSET
    """
                    If provided, updates the embargo length of the upload. The value should
                    be between 0 and 36 months. 0 means no embargo. """
    include_archive_files: bool | Unset = True
    """ If archive files (i.e. parsed entries data) should be included in the transferred bundle. """
    include_datasets: bool | Unset = True
    """ If dataset references should be included in the transferred bundle. """
    include_raw_files: bool | Unset = True
    """ If raw files should be included in the transferred bundle. """
    include_schemas: bool | Unset = False
    """ If schema snapshots should be included in the transferred bundle. """
    target_deployment_url: str | Unset = UNSET
    """ If not provided, the transfer will target the central nomad deployment. The url must end with /api """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        auth_token = self.auth_token

        embargo_length: int | None | Unset
        if isinstance(self.embargo_length, Unset):
            embargo_length = UNSET
        else:
            embargo_length = self.embargo_length

        include_archive_files = self.include_archive_files

        include_datasets = self.include_datasets

        include_raw_files = self.include_raw_files

        include_schemas = self.include_schemas

        target_deployment_url = self.target_deployment_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "auth_token": auth_token,
            }
        )
        if embargo_length is not UNSET:
            field_dict["embargo_length"] = embargo_length
        if include_archive_files is not UNSET:
            field_dict["include_archive_files"] = include_archive_files
        if include_datasets is not UNSET:
            field_dict["include_datasets"] = include_datasets
        if include_raw_files is not UNSET:
            field_dict["include_raw_files"] = include_raw_files
        if include_schemas is not UNSET:
            field_dict["include_schemas"] = include_schemas
        if target_deployment_url is not UNSET:
            field_dict["target_deployment_url"] = target_deployment_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        auth_token = d.pop("auth_token")

        def _parse_embargo_length(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        embargo_length = _parse_embargo_length(d.pop("embargo_length", UNSET))

        include_archive_files = d.pop("include_archive_files", UNSET)

        include_datasets = d.pop("include_datasets", UNSET)

        include_raw_files = d.pop("include_raw_files", UNSET)

        include_schemas = d.pop("include_schemas", UNSET)

        target_deployment_url = d.pop("target_deployment_url", UNSET)

        upload_transfer_request = cls(
            auth_token=auth_token,
            embargo_length=embargo_length,
            include_archive_files=include_archive_files,
            include_datasets=include_datasets,
            include_raw_files=include_raw_files,
            include_schemas=include_schemas,
            target_deployment_url=target_deployment_url,
        )

        upload_transfer_request.additional_properties = d
        return upload_transfer_request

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
