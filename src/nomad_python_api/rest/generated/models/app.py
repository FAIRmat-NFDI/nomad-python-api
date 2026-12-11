from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.resource_enum import ResourceEnum, check_resource_enum
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.app_filters_locked_type_0 import AppFiltersLockedType0
    from ..models.column import Column
    from ..models.dashboard import Dashboard
    from ..models.filter_menus import FilterMenus
    from ..models.filters import Filters
    from ..models.menu import Menu
    from ..models.nomad_config_models_ui_pagination import NomadConfigModelsUiPagination
    from ..models.rows import Rows
    from ..models.search_quantities import SearchQuantities
    from ..models.search_syntaxes import SearchSyntaxes


T = TypeVar("T", bound="App")


@_attrs_define
class App:
    """Defines the layout and functionality for an App."""

    category: str
    """ Category used to organize Apps in the explore menu. """
    label: str
    """ Name of the App. """
    path: str
    """ Path used in the browser address bar. """
    breadcrumb: None | str | Unset = UNSET
    """ Name displayed in the breadcrumb, by default the label will be used. """
    columns: list[Column] | None | Unset = UNSET
    """ List of columns for the results table. """
    dashboard: Dashboard | None | Unset = UNSET
    """ Default dashboard layout. """
    description: None | str | Unset = UNSET
    """ Short description of the App. """
    filter_menus: FilterMenus | None | Unset = UNSET
    filters: Filters | None | Unset = UNSET
    filters_locked: AppFiltersLockedType0 | None | Unset = UNSET
    """
            Fixed query object that is applied for this search context. This filter
            will always be active for this context and will not be displayed to the
            user by default.
             """
    menu: Menu | None | Unset = UNSET
    """ Filter menu displayed on the left side of the screen. """
    pagination: NomadConfigModelsUiPagination | Unset = UNSET
    readme: None | str | Unset = UNSET
    """ Longer description of the App that can also use markdown. """
    resource: ResourceEnum | Unset = UNSET
    rows: None | Rows | Unset = UNSET
    """ Controls the display of entry rows in the results table. """
    search_quantities: None | SearchQuantities | Unset = UNSET
    """ Controls the quantities that are available for search in this app. """
    search_syntaxes: None | SearchSyntaxes | Unset = UNSET
    """ Controls which types of search syntax are available. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.app_filters_locked_type_0 import AppFiltersLockedType0
        from ..models.dashboard import Dashboard
        from ..models.filter_menus import FilterMenus
        from ..models.filters import Filters
        from ..models.menu import Menu
        from ..models.rows import Rows
        from ..models.search_quantities import SearchQuantities
        from ..models.search_syntaxes import SearchSyntaxes

        category = self.category

        label = self.label

        path = self.path

        breadcrumb: None | str | Unset
        if isinstance(self.breadcrumb, Unset):
            breadcrumb = UNSET
        else:
            breadcrumb = self.breadcrumb

        columns: list[dict[str, Any]] | None | Unset
        if isinstance(self.columns, Unset):
            columns = UNSET
        elif isinstance(self.columns, list):
            columns = []
            for columns_type_0_item_data in self.columns:
                columns_type_0_item = columns_type_0_item_data.to_dict()
                columns.append(columns_type_0_item)

        else:
            columns = self.columns

        dashboard: dict[str, Any] | None | Unset
        if isinstance(self.dashboard, Unset):
            dashboard = UNSET
        elif isinstance(self.dashboard, Dashboard):
            dashboard = self.dashboard.to_dict()
        else:
            dashboard = self.dashboard

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        filter_menus: dict[str, Any] | None | Unset
        if isinstance(self.filter_menus, Unset):
            filter_menus = UNSET
        elif isinstance(self.filter_menus, FilterMenus):
            filter_menus = self.filter_menus.to_dict()
        else:
            filter_menus = self.filter_menus

        filters: dict[str, Any] | None | Unset
        if isinstance(self.filters, Unset):
            filters = UNSET
        elif isinstance(self.filters, Filters):
            filters = self.filters.to_dict()
        else:
            filters = self.filters

        filters_locked: dict[str, Any] | None | Unset
        if isinstance(self.filters_locked, Unset):
            filters_locked = UNSET
        elif isinstance(self.filters_locked, AppFiltersLockedType0):
            filters_locked = self.filters_locked.to_dict()
        else:
            filters_locked = self.filters_locked

        menu: dict[str, Any] | None | Unset
        if isinstance(self.menu, Unset):
            menu = UNSET
        elif isinstance(self.menu, Menu):
            menu = self.menu.to_dict()
        else:
            menu = self.menu

        pagination: dict[str, Any] | Unset = UNSET
        if not isinstance(self.pagination, Unset):
            pagination = self.pagination.to_dict()

        readme: None | str | Unset
        if isinstance(self.readme, Unset):
            readme = UNSET
        else:
            readme = self.readme

        resource: str | Unset = UNSET
        if not isinstance(self.resource, Unset):
            resource = self.resource

        rows: dict[str, Any] | None | Unset
        if isinstance(self.rows, Unset):
            rows = UNSET
        elif isinstance(self.rows, Rows):
            rows = self.rows.to_dict()
        else:
            rows = self.rows

        search_quantities: dict[str, Any] | None | Unset
        if isinstance(self.search_quantities, Unset):
            search_quantities = UNSET
        elif isinstance(self.search_quantities, SearchQuantities):
            search_quantities = self.search_quantities.to_dict()
        else:
            search_quantities = self.search_quantities

        search_syntaxes: dict[str, Any] | None | Unset
        if isinstance(self.search_syntaxes, Unset):
            search_syntaxes = UNSET
        elif isinstance(self.search_syntaxes, SearchSyntaxes):
            search_syntaxes = self.search_syntaxes.to_dict()
        else:
            search_syntaxes = self.search_syntaxes

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "category": category,
                "label": label,
                "path": path,
            }
        )
        if breadcrumb is not UNSET:
            field_dict["breadcrumb"] = breadcrumb
        if columns is not UNSET:
            field_dict["columns"] = columns
        if dashboard is not UNSET:
            field_dict["dashboard"] = dashboard
        if description is not UNSET:
            field_dict["description"] = description
        if filter_menus is not UNSET:
            field_dict["filter_menus"] = filter_menus
        if filters is not UNSET:
            field_dict["filters"] = filters
        if filters_locked is not UNSET:
            field_dict["filters_locked"] = filters_locked
        if menu is not UNSET:
            field_dict["menu"] = menu
        if pagination is not UNSET:
            field_dict["pagination"] = pagination
        if readme is not UNSET:
            field_dict["readme"] = readme
        if resource is not UNSET:
            field_dict["resource"] = resource
        if rows is not UNSET:
            field_dict["rows"] = rows
        if search_quantities is not UNSET:
            field_dict["search_quantities"] = search_quantities
        if search_syntaxes is not UNSET:
            field_dict["search_syntaxes"] = search_syntaxes

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.app_filters_locked_type_0 import AppFiltersLockedType0
        from ..models.column import Column
        from ..models.dashboard import Dashboard
        from ..models.filter_menus import FilterMenus
        from ..models.filters import Filters
        from ..models.menu import Menu
        from ..models.nomad_config_models_ui_pagination import (
            NomadConfigModelsUiPagination,
        )
        from ..models.rows import Rows
        from ..models.search_quantities import SearchQuantities
        from ..models.search_syntaxes import SearchSyntaxes

        d = dict(src_dict)
        category = d.pop("category")

        label = d.pop("label")

        path = d.pop("path")

        def _parse_breadcrumb(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        breadcrumb = _parse_breadcrumb(d.pop("breadcrumb", UNSET))

        def _parse_columns(data: object) -> list[Column] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                columns_type_0 = []
                _columns_type_0 = data
                for columns_type_0_item_data in _columns_type_0:
                    columns_type_0_item = Column.from_dict(columns_type_0_item_data)

                    columns_type_0.append(columns_type_0_item)

                return columns_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[Column] | None | Unset, data)

        columns = _parse_columns(d.pop("columns", UNSET))

        def _parse_dashboard(data: object) -> Dashboard | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                dashboard_type_0 = Dashboard.from_dict(data)

                return dashboard_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Dashboard | None | Unset, data)

        dashboard = _parse_dashboard(d.pop("dashboard", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_filter_menus(data: object) -> FilterMenus | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                filter_menus_type_0 = FilterMenus.from_dict(data)

                return filter_menus_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(FilterMenus | None | Unset, data)

        filter_menus = _parse_filter_menus(d.pop("filter_menus", UNSET))

        def _parse_filters(data: object) -> Filters | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                filters_type_0 = Filters.from_dict(data)

                return filters_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Filters | None | Unset, data)

        filters = _parse_filters(d.pop("filters", UNSET))

        def _parse_filters_locked(data: object) -> AppFiltersLockedType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                filters_locked_type_0 = AppFiltersLockedType0.from_dict(data)

                return filters_locked_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AppFiltersLockedType0 | None | Unset, data)

        filters_locked = _parse_filters_locked(d.pop("filters_locked", UNSET))

        def _parse_menu(data: object) -> Menu | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                menu_type_0 = Menu.from_dict(data)

                return menu_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Menu | None | Unset, data)

        menu = _parse_menu(d.pop("menu", UNSET))

        _pagination = d.pop("pagination", UNSET)
        pagination: NomadConfigModelsUiPagination | Unset
        if isinstance(_pagination, Unset):
            pagination = UNSET
        else:
            pagination = NomadConfigModelsUiPagination.from_dict(_pagination)

        def _parse_readme(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        readme = _parse_readme(d.pop("readme", UNSET))

        _resource = d.pop("resource", UNSET)
        resource: ResourceEnum | Unset
        if isinstance(_resource, Unset):
            resource = UNSET
        else:
            resource = check_resource_enum(_resource)

        def _parse_rows(data: object) -> None | Rows | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                rows_type_0 = Rows.from_dict(data)

                return rows_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Rows | Unset, data)

        rows = _parse_rows(d.pop("rows", UNSET))

        def _parse_search_quantities(data: object) -> None | SearchQuantities | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                search_quantities_type_0 = SearchQuantities.from_dict(data)

                return search_quantities_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | SearchQuantities | Unset, data)

        search_quantities = _parse_search_quantities(d.pop("search_quantities", UNSET))

        def _parse_search_syntaxes(data: object) -> None | SearchSyntaxes | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                search_syntaxes_type_0 = SearchSyntaxes.from_dict(data)

                return search_syntaxes_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | SearchSyntaxes | Unset, data)

        search_syntaxes = _parse_search_syntaxes(d.pop("search_syntaxes", UNSET))

        app = cls(
            category=category,
            label=label,
            path=path,
            breadcrumb=breadcrumb,
            columns=columns,
            dashboard=dashboard,
            description=description,
            filter_menus=filter_menus,
            filters=filters,
            filters_locked=filters_locked,
            menu=menu,
            pagination=pagination,
            readme=readme,
            resource=resource,
            rows=rows,
            search_quantities=search_quantities,
            search_syntaxes=search_syntaxes,
        )

        app.additional_properties = d
        return app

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
