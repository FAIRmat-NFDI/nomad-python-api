from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="SearchQuantityQuery")


@_attrs_define
class SearchQuantityQuery:
    aggregatable: bool | None | Unset = UNSET
    """ Whether the search quantity is aggregatable. """
    dtype: list[str] | None | str | Unset = UNSET
    """ The data type of the search quantity. """
    input_: None | str | Unset = UNSET
    """ The input used for filtering down the returned search quantitities """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        aggregatable: bool | None | Unset
        if isinstance(self.aggregatable, Unset):
            aggregatable = UNSET
        else:
            aggregatable = self.aggregatable

        dtype: list[str] | None | str | Unset
        if isinstance(self.dtype, Unset):
            dtype = UNSET
        elif isinstance(self.dtype, list):
            dtype = self.dtype

        else:
            dtype = self.dtype

        input_: None | str | Unset
        if isinstance(self.input_, Unset):
            input_ = UNSET
        else:
            input_ = self.input_

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if aggregatable is not UNSET:
            field_dict["aggregatable"] = aggregatable
        if dtype is not UNSET:
            field_dict["dtype"] = dtype
        if input_ is not UNSET:
            field_dict["input"] = input_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_aggregatable(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        aggregatable = _parse_aggregatable(d.pop("aggregatable", UNSET))

        def _parse_dtype(data: object) -> list[str] | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                dtype_type_1 = cast(list[str], data)

                return dtype_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | str | Unset, data)

        dtype = _parse_dtype(d.pop("dtype", UNSET))

        def _parse_input_(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        input_ = _parse_input_(d.pop("input", UNSET))

        search_quantity_query = cls(
            aggregatable=aggregatable,
            dtype=dtype,
            input_=input_,
        )

        search_quantity_query.additional_properties = d
        return search_quantity_query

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
