from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CodeResponse")


@_attrs_define
class CodeResponse:
    curl: str
    requests: str
    nomad_lab: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        curl = self.curl

        requests = self.requests

        nomad_lab: None | str | Unset
        if isinstance(self.nomad_lab, Unset):
            nomad_lab = UNSET
        else:
            nomad_lab = self.nomad_lab

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "curl": curl,
                "requests": requests,
            }
        )
        if nomad_lab is not UNSET:
            field_dict["nomad_lab"] = nomad_lab

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        curl = d.pop("curl")

        requests = d.pop("requests")

        def _parse_nomad_lab(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        nomad_lab = _parse_nomad_lab(d.pop("nomad_lab", UNSET))

        code_response = cls(
            curl=curl,
            requests=requests,
            nomad_lab=nomad_lab,
        )

        code_response.additional_properties = d
        return code_response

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
