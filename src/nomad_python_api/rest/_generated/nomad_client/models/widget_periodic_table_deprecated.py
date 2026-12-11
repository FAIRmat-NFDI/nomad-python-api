from __future__ import annotations

from collections.abc import Mapping
from typing import (
    TYPE_CHECKING,
    Any,
    Literal,
    TypeVar,
    cast,
)

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.scale_enum import ScaleEnum, check_scale_enum
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.widget_periodic_table_deprecated_layout import (
        WidgetPeriodicTableDeprecatedLayout,
    )


T = TypeVar("T", bound="WidgetPeriodicTableDeprecated")


@_attrs_define
class WidgetPeriodicTableDeprecated:
    """Deprecated copy of WidgetPeriodicTable with a misspelled type."""

    layout: WidgetPeriodicTableDeprecatedLayout
    """
            Defines widget size and grid positioning for different breakpoints. The
            following breakpoints are supported: `sm`, `md`, `lg`, `xl` and `xxl`.
         """
    search_quantity: str
    """ The targeted search quantity. """
    type_: Literal["periodictable"]
    """ Set as `periodictable` to get this widget type. """
    description: None | str | Unset = UNSET
    """
            Optional description of the widget and the data it is showing. Can contain
            markdown notation. If populated, an icon is shown next to the title that can be
            clicked to show the description.
             """
    quantity: None | str | Unset = UNSET
    scale: None | ScaleEnum | Unset = "linear"
    """ Statistics scaling. """
    title: None | str | Unset = UNSET
    """ Custom widget title. If not specified, a widget-specific default title is used. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        layout = self.layout.to_dict()

        search_quantity = self.search_quantity

        type_ = self.type_

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        quantity: None | str | Unset
        if isinstance(self.quantity, Unset):
            quantity = UNSET
        else:
            quantity = self.quantity

        scale: None | str | Unset
        if isinstance(self.scale, Unset):
            scale = UNSET
        elif isinstance(self.scale, str):
            scale = self.scale
        else:
            scale = self.scale

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "layout": layout,
                "search_quantity": search_quantity,
                "type": type_,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if quantity is not UNSET:
            field_dict["quantity"] = quantity
        if scale is not UNSET:
            field_dict["scale"] = scale
        if title is not UNSET:
            field_dict["title"] = title

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.widget_periodic_table_deprecated_layout import (
            WidgetPeriodicTableDeprecatedLayout,
        )

        d = dict(src_dict)
        layout = WidgetPeriodicTableDeprecatedLayout.from_dict(d.pop("layout"))

        search_quantity = d.pop("search_quantity")

        type_ = cast(Literal["periodictable"], d.pop("type"))
        if type_ != "periodictable":
            raise ValueError(f"type must match const 'periodictable', got '{type_}'")

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_quantity(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        quantity = _parse_quantity(d.pop("quantity", UNSET))

        def _parse_scale(data: object) -> None | ScaleEnum | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                scale_type_0 = check_scale_enum(data)

                return scale_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | ScaleEnum | Unset, data)

        scale = _parse_scale(d.pop("scale", UNSET))

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        widget_periodic_table_deprecated = cls(
            layout=layout,
            search_quantity=search_quantity,
            type_=type_,
            description=description,
            quantity=quantity,
            scale=scale,
            title=title,
        )

        widget_periodic_table_deprecated.additional_properties = d
        return widget_periodic_table_deprecated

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
