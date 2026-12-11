from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.quantity import Quantity


T = TypeVar("T", bound="SuggestionsRequest")


@_attrs_define
class SuggestionsRequest:
    input_: None | str | Unset = UNSET
    """ The input that is used as a basis for returning a suggestion. """
    quantities: list[Quantity] | None | Unset = UNSET
    """ List of quantities for which the suggestions are retrieved. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        input_: None | str | Unset
        if isinstance(self.input_, Unset):
            input_ = UNSET
        else:
            input_ = self.input_

        quantities: list[dict[str, Any]] | None | Unset
        if isinstance(self.quantities, Unset):
            quantities = UNSET
        elif isinstance(self.quantities, list):
            quantities = []
            for quantities_type_0_item_data in self.quantities:
                quantities_type_0_item = quantities_type_0_item_data.to_dict()
                quantities.append(quantities_type_0_item)

        else:
            quantities = self.quantities

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if input_ is not UNSET:
            field_dict["input"] = input_
        if quantities is not UNSET:
            field_dict["quantities"] = quantities

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.quantity import Quantity

        d = dict(src_dict)

        def _parse_input_(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        input_ = _parse_input_(d.pop("input", UNSET))

        def _parse_quantities(data: object) -> list[Quantity] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                quantities_type_0 = []
                _quantities_type_0 = data
                for quantities_type_0_item_data in _quantities_type_0:
                    quantities_type_0_item = Quantity.from_dict(
                        quantities_type_0_item_data
                    )

                    quantities_type_0.append(quantities_type_0_item)

                return quantities_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[Quantity] | None | Unset, data)

        quantities = _parse_quantities(d.pop("quantities", UNSET))

        suggestions_request = cls(
            input_=input_,
            quantities=quantities,
        )

        suggestions_request.additional_properties = d
        return suggestions_request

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
