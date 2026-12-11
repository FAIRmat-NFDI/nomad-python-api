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

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.menu_item_custom_quantities import MenuItemCustomQuantities
    from ..models.menu_item_definitions import MenuItemDefinitions
    from ..models.menu_item_histogram import MenuItemHistogram
    from ..models.menu_item_optimade import MenuItemOptimade
    from ..models.menu_item_periodic_table import MenuItemPeriodicTable
    from ..models.menu_item_terms import MenuItemTerms
    from ..models.menu_item_visibility import MenuItemVisibility


T = TypeVar("T", bound="MenuItemNestedObject")


@_attrs_define
class MenuItemNestedObject:
    """Menu item that can be used to wrap several subitems into a nested object.
    By wrapping items with this class the query for them is performed as an
    Elasticsearch nested query:
    https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl-nested-query.html.
    Note that you cannot yet use nested queries for search quantities
    originating from custom schemas.

    """

    path: str
    """ Path of the nested object. Typically a section name. """
    type_: Literal["nested_object"]
    """ Set as `nested_object` to get this menu item type. """
    items: (
        list[
            MenuItemCustomQuantities
            | MenuItemDefinitions
            | MenuItemHistogram
            | MenuItemOptimade
            | MenuItemPeriodicTable
            | MenuItemTerms
            | MenuItemVisibility
        ]
        | None
        | Unset
    ) = UNSET
    """ Items that are grouped by this nested object. """
    show_header: bool | Unset = True
    """ Whether to show the header. """
    title: None | str | Unset = UNSET
    """ Custom item title. """
    width: int | Unset = 12
    """ Width of the item, 12 means maximum width. Note that the menu size can be changed. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.menu_item_definitions import MenuItemDefinitions
        from ..models.menu_item_histogram import MenuItemHistogram
        from ..models.menu_item_optimade import MenuItemOptimade
        from ..models.menu_item_periodic_table import MenuItemPeriodicTable
        from ..models.menu_item_terms import MenuItemTerms
        from ..models.menu_item_visibility import MenuItemVisibility

        path = self.path

        type_ = self.type_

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
                elif isinstance(items_type_0_item_data, MenuItemVisibility):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemDefinitions):
                    items_type_0_item = items_type_0_item_data.to_dict()
                elif isinstance(items_type_0_item_data, MenuItemOptimade):
                    items_type_0_item = items_type_0_item_data.to_dict()
                else:
                    items_type_0_item = items_type_0_item_data.to_dict()

                items.append(items_type_0_item)

        else:
            items = self.items

        show_header = self.show_header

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
                "path": path,
                "type": type_,
            }
        )
        if items is not UNSET:
            field_dict["items"] = items
        if show_header is not UNSET:
            field_dict["show_header"] = show_header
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
        from ..models.menu_item_optimade import MenuItemOptimade
        from ..models.menu_item_periodic_table import MenuItemPeriodicTable
        from ..models.menu_item_terms import MenuItemTerms
        from ..models.menu_item_visibility import MenuItemVisibility

        d = dict(src_dict)
        path = d.pop("path")

        type_ = cast(Literal["nested_object"], d.pop("type"))
        if type_ != "nested_object":
            raise ValueError(f"type must match const 'nested_object', got '{type_}'")

        def _parse_items(
            data: object,
        ) -> (
            list[
                MenuItemCustomQuantities
                | MenuItemDefinitions
                | MenuItemHistogram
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
                        MenuItemCustomQuantities
                        | MenuItemDefinitions
                        | MenuItemHistogram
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
                            items_type_0_item_type_3 = MenuItemVisibility.from_dict(
                                data
                            )

                            return items_type_0_item_type_3
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_4 = MenuItemDefinitions.from_dict(
                                data
                            )

                            return items_type_0_item_type_4
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        try:
                            if not isinstance(data, dict):
                                raise TypeError()
                            items_type_0_item_type_5 = MenuItemOptimade.from_dict(data)

                            return items_type_0_item_type_5
                        except (TypeError, ValueError, AttributeError, KeyError):
                            pass
                        if not isinstance(data, dict):
                            raise TypeError()
                        items_type_0_item_type_6 = MenuItemCustomQuantities.from_dict(
                            data
                        )

                        return items_type_0_item_type_6

                    items_type_0_item = _parse_items_type_0_item(items_type_0_item_data)

                    items_type_0.append(items_type_0_item)

                return items_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                list[
                    MenuItemCustomQuantities
                    | MenuItemDefinitions
                    | MenuItemHistogram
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

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        width = d.pop("width", UNSET)

        menu_item_nested_object = cls(
            path=path,
            type_=type_,
            items=items,
            show_header=show_header,
            title=title,
            width=width,
        )

        menu_item_nested_object.additional_properties = d
        return menu_item_nested_object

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
