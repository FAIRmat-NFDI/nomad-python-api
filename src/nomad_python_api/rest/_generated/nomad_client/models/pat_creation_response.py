from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pat_response import PATResponse


T = TypeVar("T", bound="PATCreationResponse")


@_attrs_define
class PATCreationResponse:
    """Returned ONLY upon creation or rotation."""

    pat: PATResponse
    """ Standard representation of a token (safe to return to user). """
    raw_token: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        pat = self.pat.to_dict()

        raw_token = self.raw_token

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "pat": pat,
                "raw_token": raw_token,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.pat_response import PATResponse

        d = dict(src_dict)
        pat = PATResponse.from_dict(d.pop("pat"))

        raw_token = d.pop("raw_token")

        pat_creation_response = cls(
            pat=pat,
            raw_token=raw_token,
        )

        pat_creation_response.additional_properties = d
        return pat_creation_response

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
