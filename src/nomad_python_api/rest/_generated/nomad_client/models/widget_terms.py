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

from ..models.query_mode_enum import QueryModeEnum, check_query_mode_enum
from ..models.scale_enum import ScaleEnum, check_scale_enum
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.widget_terms_layout import WidgetTermsLayout


T = TypeVar("T", bound="WidgetTerms")


@_attrs_define
class WidgetTerms:
    """Terms widget configuration."""

    layout: WidgetTermsLayout
    """
            Defines widget size and grid positioning for different breakpoints. The
            following breakpoints are supported: `sm`, `md`, `lg`, `xl` and `xxl`.
         """
    search_quantity: str
    """ The targeted search quantity. """
    type_: Literal["terms"]
    """ Set as `terms` to get this widget type. """
    description: None | str | Unset = UNSET
    """
            Optional description of the widget and the data it is showing. Can contain
            markdown notation. If populated, an icon is shown next to the title that can be
            clicked to show the description.
             """
    quantity: None | str | Unset = UNSET
    query_mode: None | QueryModeEnum | Unset = UNSET
    """ The query mode to use when multiple terms are selected. """
    scale: ScaleEnum | Unset = UNSET
    show_input: bool | Unset = True
    """ Whether to show text input field. """
    showinput: bool | None | Unset = UNSET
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

        query_mode: None | str | Unset
        if isinstance(self.query_mode, Unset):
            query_mode = UNSET
        elif isinstance(self.query_mode, str):
            query_mode = self.query_mode
        else:
            query_mode = self.query_mode

        scale: str | Unset = UNSET
        if not isinstance(self.scale, Unset):
            scale = self.scale

        show_input = self.show_input

        showinput: bool | None | Unset
        if isinstance(self.showinput, Unset):
            showinput = UNSET
        else:
            showinput = self.showinput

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
        if query_mode is not UNSET:
            field_dict["query_mode"] = query_mode
        if scale is not UNSET:
            field_dict["scale"] = scale
        if show_input is not UNSET:
            field_dict["show_input"] = show_input
        if showinput is not UNSET:
            field_dict["showinput"] = showinput
        if title is not UNSET:
            field_dict["title"] = title

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.widget_terms_layout import WidgetTermsLayout

        d = dict(src_dict)
        layout = WidgetTermsLayout.from_dict(d.pop("layout"))

        search_quantity = d.pop("search_quantity")

        type_ = cast(Literal["terms"], d.pop("type"))
        if type_ != "terms":
            raise ValueError(f"type must match const 'terms', got '{type_}'")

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

        def _parse_query_mode(data: object) -> None | QueryModeEnum | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                query_mode_type_0 = check_query_mode_enum(data)

                return query_mode_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | QueryModeEnum | Unset, data)

        query_mode = _parse_query_mode(d.pop("query_mode", UNSET))

        _scale = d.pop("scale", UNSET)
        scale: ScaleEnum | Unset
        if isinstance(_scale, Unset):
            scale = UNSET
        else:
            scale = check_scale_enum(_scale)

        show_input = d.pop("show_input", UNSET)

        def _parse_showinput(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        showinput = _parse_showinput(d.pop("showinput", UNSET))

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        widget_terms = cls(
            layout=layout,
            search_quantity=search_quantity,
            type_=type_,
            description=description,
            quantity=quantity,
            query_mode=query_mode,
            scale=scale,
            show_input=show_input,
            showinput=showinput,
            title=title,
        )

        widget_terms.additional_properties = d
        return widget_terms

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
