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
    from ..models.menu_item_terms_options_type_2 import MenuItemTermsOptionsType2


T = TypeVar("T", bound="MenuItemTerms")


@_attrs_define
class MenuItemTerms:
    """Menu item that shows a list of text values from e.g. `str` or `MEnum`
    quantities.

    """

    search_quantity: str
    """ The targeted search quantity. """
    type_: Literal["terms"]
    """ Set as `terms` to get this type. """
    n_columns: int | Unset = 1
    """ The number of columns to use when displaying the options. """
    options: bool | int | MenuItemTermsOptionsType2 | None | Unset = UNSET
    """
            Used to control the displayed options:

             - If not specified, sensible default options are shown based on the
               definition. For enum fields all of the defined options are shown,
               whereas for generic string fields the top 5 options are shown.

             - If a number is specified, that many options are dynamically fetched
               in order of occurrence. Set to 0 to completely disable options.

             - If a dictionary of str + MenuItemOption pairs is given, only these
               options will be shown.
             """
    quantity: None | str | Unset = UNSET
    query_mode: None | QueryModeEnum | Unset = UNSET
    """ The query mode to use when multiple terms are selected. """
    scale: ScaleEnum | Unset = UNSET
    show_header: bool | Unset = True
    """ Whether to show the header. """
    show_input: bool | Unset = True
    """ Whether to show text input field. """
    show_statistics: bool | Unset = True
    """ Whether to show statistics for the options. """
    showinput: bool | None | Unset = UNSET
    sort_static: bool | Unset = True
    """
            Whether to sort static options by their occurrence in the data. Options
            are static if they are read from the enum options of the field or if
            they are explicitly given as a dictionary in 'options'.
             """
    title: None | str | Unset = UNSET
    """ Custom item title. """
    width: int | Unset = 12
    """ Width of the item, 12 means maximum width. Note that the menu size can be changed. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.menu_item_terms_options_type_2 import MenuItemTermsOptionsType2

        search_quantity = self.search_quantity

        type_ = self.type_

        n_columns = self.n_columns

        options: bool | dict[str, Any] | int | None | Unset
        if isinstance(self.options, Unset):
            options = UNSET
        elif isinstance(self.options, MenuItemTermsOptionsType2):
            options = self.options.to_dict()
        else:
            options = self.options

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

        show_header = self.show_header

        show_input = self.show_input

        show_statistics = self.show_statistics

        showinput: bool | None | Unset
        if isinstance(self.showinput, Unset):
            showinput = UNSET
        else:
            showinput = self.showinput

        sort_static = self.sort_static

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        width = self.width

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "search_quantity": search_quantity,
                "type": type_,
            }
        )
        if n_columns is not UNSET:
            field_dict["n_columns"] = n_columns
        if options is not UNSET:
            field_dict["options"] = options
        if quantity is not UNSET:
            field_dict["quantity"] = quantity
        if query_mode is not UNSET:
            field_dict["query_mode"] = query_mode
        if scale is not UNSET:
            field_dict["scale"] = scale
        if show_header is not UNSET:
            field_dict["show_header"] = show_header
        if show_input is not UNSET:
            field_dict["show_input"] = show_input
        if show_statistics is not UNSET:
            field_dict["show_statistics"] = show_statistics
        if showinput is not UNSET:
            field_dict["showinput"] = showinput
        if sort_static is not UNSET:
            field_dict["sort_static"] = sort_static
        if title is not UNSET:
            field_dict["title"] = title
        if width is not UNSET:
            field_dict["width"] = width

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.menu_item_terms_options_type_2 import MenuItemTermsOptionsType2

        d = dict(src_dict)
        search_quantity = d.pop("search_quantity")

        type_ = cast(Literal["terms"], d.pop("type"))
        if type_ != "terms":
            raise ValueError(f"type must match const 'terms', got '{type_}'")

        n_columns = d.pop("n_columns", UNSET)

        def _parse_options(
            data: object,
        ) -> bool | int | MenuItemTermsOptionsType2 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                options_type_2 = MenuItemTermsOptionsType2.from_dict(data)

                return options_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(bool | int | MenuItemTermsOptionsType2 | None | Unset, data)

        options = _parse_options(d.pop("options", UNSET))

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

        show_header = d.pop("show_header", UNSET)

        show_input = d.pop("show_input", UNSET)

        show_statistics = d.pop("show_statistics", UNSET)

        def _parse_showinput(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        showinput = _parse_showinput(d.pop("showinput", UNSET))

        sort_static = d.pop("sort_static", UNSET)

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        width = d.pop("width", UNSET)

        menu_item_terms = cls(
            search_quantity=search_quantity,
            type_=type_,
            n_columns=n_columns,
            options=options,
            quantity=quantity,
            query_mode=query_mode,
            scale=scale,
            show_header=show_header,
            show_input=show_input,
            show_statistics=show_statistics,
            showinput=showinput,
            sort_static=sort_static,
            title=title,
            width=width,
        )

        menu_item_terms.additional_properties = d
        return menu_item_terms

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
