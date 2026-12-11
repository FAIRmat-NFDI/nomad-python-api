from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.data_type import DataType, check_data_type
from ..types import UNSET, Unset

T = TypeVar("T", bound="SearchQuantity")


@_attrs_define
class SearchQuantity:
    quantity: str
    """ Name of the search quantity. """
    quantity_normalized: str
    """ The name of the quantity normalized for queries. """
    aggregatable: bool | Unset = False
    """ Whether the search quantity is aggregatable. """
    aliases: list[str] | None | Unset = UNSET
    """ Aliases for the search quantity. """
    description: None | str | Unset = UNSET
    """ Description of the search quantity. """
    dtype: DataType | None | Unset = UNSET
    """ Type of the search quantity. """
    dynamic: bool | Unset = False
    """ Whether the search quantity is dynamic. """
    nested: bool | Unset = False
    """ Whether the search quantity is inside a nested object. """
    repeats: bool | Unset = False
    """ Whether the search quantity repeats. """
    shape: list[str] | None | str | Unset = UNSET
    """ Shape of the search quantity. """
    unit: None | str | Unset = UNSET
    """ Unit of the search quantity. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        quantity = self.quantity

        quantity_normalized = self.quantity_normalized

        aggregatable = self.aggregatable

        aliases: list[str] | None | Unset
        if isinstance(self.aliases, Unset):
            aliases = UNSET
        elif isinstance(self.aliases, list):
            aliases = self.aliases

        else:
            aliases = self.aliases

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        dtype: None | str | Unset
        if isinstance(self.dtype, Unset):
            dtype = UNSET
        elif isinstance(self.dtype, str):
            dtype = self.dtype
        else:
            dtype = self.dtype

        dynamic = self.dynamic

        nested = self.nested

        repeats = self.repeats

        shape: list[str] | None | str | Unset
        if isinstance(self.shape, Unset):
            shape = UNSET
        elif isinstance(self.shape, list):
            shape = self.shape

        else:
            shape = self.shape

        unit: None | str | Unset
        if isinstance(self.unit, Unset):
            unit = UNSET
        else:
            unit = self.unit

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "quantity": quantity,
                "quantity_normalized": quantity_normalized,
            }
        )
        if aggregatable is not UNSET:
            field_dict["aggregatable"] = aggregatable
        if aliases is not UNSET:
            field_dict["aliases"] = aliases
        if description is not UNSET:
            field_dict["description"] = description
        if dtype is not UNSET:
            field_dict["dtype"] = dtype
        if dynamic is not UNSET:
            field_dict["dynamic"] = dynamic
        if nested is not UNSET:
            field_dict["nested"] = nested
        if repeats is not UNSET:
            field_dict["repeats"] = repeats
        if shape is not UNSET:
            field_dict["shape"] = shape
        if unit is not UNSET:
            field_dict["unit"] = unit

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        quantity = d.pop("quantity")

        quantity_normalized = d.pop("quantity_normalized")

        aggregatable = d.pop("aggregatable", UNSET)

        def _parse_aliases(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                aliases_type_0 = cast(list[str], data)

                return aliases_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        aliases = _parse_aliases(d.pop("aliases", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_dtype(data: object) -> DataType | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                dtype_type_0 = check_data_type(data)

                return dtype_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DataType | None | Unset, data)

        dtype = _parse_dtype(d.pop("dtype", UNSET))

        dynamic = d.pop("dynamic", UNSET)

        nested = d.pop("nested", UNSET)

        repeats = d.pop("repeats", UNSET)

        def _parse_shape(data: object) -> list[str] | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                shape_type_1 = cast(list[str], data)

                return shape_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | str | Unset, data)

        shape = _parse_shape(d.pop("shape", UNSET))

        def _parse_unit(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        unit = _parse_unit(d.pop("unit", UNSET))

        search_quantity = cls(
            quantity=quantity,
            quantity_normalized=quantity_normalized,
            aggregatable=aggregatable,
            aliases=aliases,
            description=description,
            dtype=dtype,
            dynamic=dynamic,
            nested=nested,
            repeats=repeats,
            shape=shape,
            unit=unit,
        )

        search_quantity.additional_properties = d
        return search_quantity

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
