from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="UploadCommandExamplesResponse")


@_attrs_define
class UploadCommandExamplesResponse:
    upload_command: str
    upload_command_form: str
    upload_command_with_name: str
    upload_progress_command: str
    upload_tar_command: str
    upload_url: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        upload_command = self.upload_command

        upload_command_form = self.upload_command_form

        upload_command_with_name = self.upload_command_with_name

        upload_progress_command = self.upload_progress_command

        upload_tar_command = self.upload_tar_command

        upload_url = self.upload_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "upload_command": upload_command,
                "upload_command_form": upload_command_form,
                "upload_command_with_name": upload_command_with_name,
                "upload_progress_command": upload_progress_command,
                "upload_tar_command": upload_tar_command,
                "upload_url": upload_url,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        upload_command = d.pop("upload_command")

        upload_command_form = d.pop("upload_command_form")

        upload_command_with_name = d.pop("upload_command_with_name")

        upload_progress_command = d.pop("upload_progress_command")

        upload_tar_command = d.pop("upload_tar_command")

        upload_url = d.pop("upload_url")

        upload_command_examples_response = cls(
            upload_command=upload_command,
            upload_command_form=upload_command_form,
            upload_command_with_name=upload_command_with_name,
            upload_progress_command=upload_progress_command,
            upload_tar_command=upload_tar_command,
            upload_url=upload_url,
        )

        upload_command_examples_response.additional_properties = d
        return upload_command_examples_response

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
