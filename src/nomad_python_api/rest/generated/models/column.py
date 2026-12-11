from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.align_enum import AlignEnum, check_align_enum
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.format_ import Format


T = TypeVar("T", bound="Column")


@_attrs_define
class Column:
    """Column show in the search results table. With `quantity` you may target a
    specific part of the data to be shown. Note that the use of JMESPath is
    supported here, and you can e.g. do the following:

     - Show first value from a repeating subsection: `repeating_section[0].quantity`
     - Show slice of values from a repeating subsection: `repeating_section[1:2].quantity`
     - Show all values from a repeating subsection: `repeating_section[*].quantity`
     - Show minimum value from a repeating section: `min(repeating_section[*].quantity)`
     - Show instance that matches a criterion: `repeating_section[?label=='target'].quantity`

    """

    align: AlignEnum | Unset = UNSET
    format_: Format | None | Unset = UNSET
    """ Controls the formatting of the values. """
    label: None | str | Unset = UNSET
    """ Alias for title. """
    quantity: None | str | Unset = UNSET
    search_quantity: None | str | Unset = UNSET
    """
            Path of the targeted quantity. Note that you can most of the features
            JMESPath syntax here to further specify a selection of values. This
            becomes especially useful when dealing with repeated sections or
            statistical values.
             """
    selected: bool | Unset = False
    """ Is this column initially selected to be shown. """
    title: None | str | Unset = UNSET
    """ Label shown in the header. Defaults to the quantity name. """
    unit: None | str | Unset = UNSET
    """
            Unit to convert to when displaying. If not given will be displayed in
            using the default unit in the active unit system.
         """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.format_ import Format

        align: str | Unset = UNSET
        if not isinstance(self.align, Unset):
            align = self.align

        format_: dict[str, Any] | None | Unset
        if isinstance(self.format_, Unset):
            format_ = UNSET
        elif isinstance(self.format_, Format):
            format_ = self.format_.to_dict()
        else:
            format_ = self.format_

        label: None | str | Unset
        if isinstance(self.label, Unset):
            label = UNSET
        else:
            label = self.label

        quantity: None | str | Unset
        if isinstance(self.quantity, Unset):
            quantity = UNSET
        else:
            quantity = self.quantity

        search_quantity: None | str | Unset
        if isinstance(self.search_quantity, Unset):
            search_quantity = UNSET
        else:
            search_quantity = self.search_quantity

        selected = self.selected

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        unit: None | str | Unset
        if isinstance(self.unit, Unset):
            unit = UNSET
        else:
            unit = self.unit

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if align is not UNSET:
            field_dict["align"] = align
        if format_ is not UNSET:
            field_dict["format"] = format_
        if label is not UNSET:
            field_dict["label"] = label
        if quantity is not UNSET:
            field_dict["quantity"] = quantity
        if search_quantity is not UNSET:
            field_dict["search_quantity"] = search_quantity
        if selected is not UNSET:
            field_dict["selected"] = selected
        if title is not UNSET:
            field_dict["title"] = title
        if unit is not UNSET:
            field_dict["unit"] = unit

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.format_ import Format

        d = dict(src_dict)
        _align = d.pop("align", UNSET)
        align: AlignEnum | Unset
        if isinstance(_align, Unset):
            align = UNSET
        else:
            align = check_align_enum(_align)

        def _parse_format_(data: object) -> Format | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                format_type_0 = Format.from_dict(data)

                return format_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Format | None | Unset, data)

        format_ = _parse_format_(d.pop("format", UNSET))

        def _parse_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        label = _parse_label(d.pop("label", UNSET))

        def _parse_quantity(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        quantity = _parse_quantity(d.pop("quantity", UNSET))

        def _parse_search_quantity(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        search_quantity = _parse_search_quantity(d.pop("search_quantity", UNSET))

        selected = d.pop("selected", UNSET)

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        def _parse_unit(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        unit = _parse_unit(d.pop("unit", UNSET))

        column = cls(
            align=align,
            format_=format_,
            label=label,
            quantity=quantity,
            search_quantity=search_quantity,
            selected=selected,
            title=title,
            unit=unit,
        )

        column.additional_properties = d
        return column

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
