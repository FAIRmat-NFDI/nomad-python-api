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

from ..models.menu_size_enum import MenuSizeEnum, check_menu_size_enum
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.menu_item_custom_quantities import MenuItemCustomQuantities
    from ..models.menu_item_definitions import MenuItemDefinitions
    from ..models.menu_item_histogram import MenuItemHistogram
    from ..models.menu_item_nested_object import MenuItemNestedObject
    from ..models.menu_item_optimade import MenuItemOptimade
    from ..models.menu_item_periodic_table import MenuItemPeriodicTable
    from ..models.menu_item_terms import MenuItemTerms
    from ..models.menu_item_visibility import MenuItemVisibility


T = TypeVar("T", bound="Menu")


@_attrs_define
class Menu:
    """Defines a menu that is shown on the left side of the search interface.
    Menus have a controllable width, and contains items. Items in the menu are
    displayed on a 12-based grid and you can control the width of each item by
    using the `width` field. You can also nest menus within each other.

    """

    type_: Literal["menu"]
    """ Set as `nested_object` to get this menu item type. """
    indentation: int | None | Unset = 0
    """ Indentation level for the menu. """
    items: (
        list[
            Menu
            | MenuItemCustomQuantities
            | MenuItemDefinitions
            | MenuItemHistogram
            | MenuItemNestedObject
            | MenuItemOptimade
            | MenuItemPeriodicTable
            | MenuItemTerms
            | MenuItemVisibility
        ]
        | None
        | Unset
    ) = UNSET
    """ List of items in the menu. """
    show_header: bool | Unset = True
    """ Whether to show the header. """
    size: MenuSizeEnum | None | str | Unset = "sm"
    """
            Size of the menu. Either use presets as defined by MenuSizeEnum,
            or then provide valid CSS widths.
             """
    title: None | str | Unset = UNSET
    """ Custom item title. """
    width: int | Unset = 12
    """ Width of the item, 12 means maximum width. Note that the menu size can be changed. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.menu_item_custom_quantities import MenuItemCustomQuantities
        from ..models.menu_item_definitions import MenuItemDefinitions
        from ..models.menu_item_histogram import MenuItemHistogram
        from ..models.menu_item_nested_object import MenuItemNestedObject
        from ..models.menu_item_optimade import MenuItemOptimade
        from ..models.menu_item_periodic_table import MenuItemPeriodicTable
        from ..models.menu_item_terms import MenuItemTerms
        from ..models.menu_item_visibility import MenuItemVisibility

        type_ = self.type_

        indentation: int | None | Unset
        if isinstance(self.indentation, Unset):
            indentation = UNSET
        else:
            indentation = self.indentation

        items: list[dict[str, Any]] | None | Unset
        if isinstance(self.items, Unset):
            items = UNSET
        elif isinstance(self.items, list):
            items = []
            for items_type_0_item_data in self.items:
                items_type_0_item: dict[str, Any]
                if isinstance(items_type_0_item_data, MenuItemTerms):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemHistogram):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemPeriodicTable):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemNestedObject):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemVisibility):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemDefinitions):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemOptimade):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemCustomQuantities):
                    items_type_0_item = items_type_0_item_data.to_dict()
                else:
                    items_type_0_item = items_type_0_item_data.to_dict()

                items.append(items_type_0_item)

        else:
            items = self.items

        show_header = self.show_header

        size: None | str | Unset
        if isinstance(self.size, Unset):
            size = UNSET
        elif isinstance(self.size, str):
            size = self.size
        else:
            size = self.size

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
                "type": type_,
            }
        )
        if indentation is not UNSET:
            field_dict["indentation"] = indentation
        if items is not UNSET:
            field_dict["items"] = items
        if show_header is not UNSET:
            field_dict["show_header"] = show_header
        if size is not UNSET:
            field_dict["size"] = size
        if title is not UNSET:
            field_dict["title"] = title
        if width is not UNSET:
            field_dict["width"] = width

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.menu_item_custom_quantities import MenuItemCustomQuantities
        from ..models.menu_item_definitions import MenuItemDefinitions
        from ..models.menu_item_histogram import MenuItemHistogram
        from ..models.menu_item_nested_object import MenuItemNestedObject
        from ..models.menu_item_optimade import MenuItemOptimade
        from ..models.menu_item_periodic_table import MenuItemPeriodicTable
        from ..models.menu_item_terms import MenuItemTerms
        from ..models.menu_item_visibility import MenuItemVisibility

        d = dict(src_dict)
        type_ = cast(Literal["menu"], d.pop("type"))
        if type_ != "menu":
            raise ValueError(f"type must match const 'menu', got '{type_}'")

        def _parse_indentation(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        indentation = _parse_indentation(d.pop("indentation", UNSET))

        def _parse_items(
            data: object,
        ) -> (
            list[
                Menu
                | MenuItemCustomQuantities
                | MenuItemDefinitions
                | MenuItemHistogram
                | MenuItemNestedObject
                | MenuItemOptimade
                | MenuItemPeriodicTable
                | MenuItemTerms
                | MenuItemVisibility
            ]
            | None
            | Unset
        ):
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                items_type_0 = []
                _items_type_0 = data
                for items_type_0_item_data in _items_type_0:

                    def _parse_items_type_0_item(
                        data: object,
                    ) -> (
                        Menu
                        | MenuItemCustomQuantities
                        | MenuItemDefinitions
                        | MenuItemHistogram
                        | MenuItemNestedObject
                        | MenuItemOptimade
                        | MenuItemPeriodicTable
                        | MenuItemTerms
                        | MenuItemVisibility
                    ):
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_0 = MenuItemTerms.from_dict(data)

                            return items_type_0_item_type_0
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_1 = MenuItemHistogram.from_dict(data)

                            return items_type_0_item_type_1
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_2 = MenuItemPeriodicTable.from_dict(
                                data
                            )

                            return items_type_0_item_type_2
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_3 = MenuItemNestedObject.from_dict(
                                data
                            )

                            return items_type_0_item_type_3
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_4 = MenuItemVisibility.from_dict(
                                data
                            )

                            return items_type_0_item_type_4
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_5 = MenuItemDefinitions.from_dict(
                                data
                            )

                            return items_type_0_item_type_5
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_6 = MenuItemOptimade.from_dict(data)

                            return items_type_0_item_type_6
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_7 = (
                                MenuItemCustomQuantities.from_dict(data)
                            )

                            return items_type_0_item_type_7
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        if not isinstance(data, dict):
                            raise TypeError()
                        items_type_0_item_type_8 = Menu.from_dict(data)

                        return items_type_0_item_type_8

                    items_type_0_item = _parse_items_type_0_item(items_type_0_item_data)

                    items_type_0.append(items_type_0_item)

                return items_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                list[
                    Menu
                    | MenuItemCustomQuantities
                    | MenuItemDefinitions
                    | MenuItemHistogram
                    | MenuItemNestedObject
                    | MenuItemOptimade
                    | MenuItemPeriodicTable
                    | MenuItemTerms
                    | MenuItemVisibility
                ]
                | None
                | Unset,
                data,
            )

        items = _parse_items(d.pop("items", UNSET))

        show_header = d.pop("show_header", UNSET)

        def _parse_size(data: object) -> MenuSizeEnum | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                size_type_0 = check_menu_size_enum(data)

                return size_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MenuSizeEnum | None | str | Unset, data)

        size = _parse_size(d.pop("size", UNSET))

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        width = d.pop("width", UNSET)

        menu = cls(
            type_=type_,
            indentation=indentation,
            items=items,
            show_header=show_header,
            size=size,
            title=title,
            width=width,
        )

        menu.additional_properties = d
        return menu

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
