from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.widget_box_plot import WidgetBoxPlot
    from ..models.widget_histogram import WidgetHistogram
    from ..models.widget_periodic_table import WidgetPeriodicTable
    from ..models.widget_periodic_table_deprecated import WidgetPeriodicTableDeprecated
    from ..models.widget_scatter_plot import WidgetScatterPlot
    from ..models.widget_scatter_plot_deprecated import WidgetScatterPlotDeprecated
    from ..models.widget_terms import WidgetTerms


T = TypeVar("T", bound="Dashboard")


@_attrs_define
class Dashboard:
    """Dashboard configuration."""

    widgets: list[
        WidgetBoxPlot
        | WidgetHistogram
        | WidgetPeriodicTable
        | WidgetPeriodicTableDeprecated
        | WidgetScatterPlot
        | WidgetScatterPlotDeprecated
        | WidgetTerms
    ]
    """ List of widgets contained in the dashboard. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.widget_box_plot import WidgetBoxPlot
        from ..models.widget_histogram import WidgetHistogram
        from ..models.widget_periodic_table import WidgetPeriodicTable
        from ..models.widget_scatter_plot import WidgetScatterPlot
        from ..models.widget_scatter_plot_deprecated import WidgetScatterPlotDeprecated
        from ..models.widget_terms import WidgetTerms

        widgets = []
        for widgets_item_data in self.widgets:
            widgets_item: dict[str, Any]
            if isinstance(widgets_item_data, WidgetTerms):
                widgets_item = widgets_item_data.to_dict()
            elif isinstance(widgets_item_data, WidgetHistogram):
                widgets_item = widgets_item_data.to_dict()
            elif isinstance(widgets_item_data, WidgetScatterPlot):
                widgets_item = widgets_item_data.to_dict()
            elif isinstance(widgets_item_data, WidgetScatterPlotDeprecated):
                widgets_item = widgets_item_data.to_dict()
            elif isinstance(widgets_item_data, WidgetBoxPlot):
                widgets_item = widgets_item_data.to_dict()
            elif isinstance(widgets_item_data, WidgetPeriodicTable):
                widgets_item = widgets_item_data.to_dict()
            else:
                widgets_item = widgets_item_data.to_dict()

            widgets.append(widgets_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "widgets": widgets,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.widget_box_plot import WidgetBoxPlot
        from ..models.widget_histogram import WidgetHistogram
        from ..models.widget_periodic_table import WidgetPeriodicTable
        from ..models.widget_periodic_table_deprecated import (
            WidgetPeriodicTableDeprecated,
        )
        from ..models.widget_scatter_plot import WidgetScatterPlot
        from ..models.widget_scatter_plot_deprecated import WidgetScatterPlotDeprecated
        from ..models.widget_terms import WidgetTerms

        d = dict(src_dict)
        widgets = []
        _widgets = d.pop("widgets")
        for widgets_item_data in _widgets:

            def _parse_widgets_item(
                data: object,
            ) -> (
                WidgetBoxPlot
                | WidgetHistogram
                | WidgetPeriodicTable
                | WidgetPeriodicTableDeprecated
                | WidgetScatterPlot
                | WidgetScatterPlotDeprecated
                | WidgetTerms
            ):
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    widgets_item_type_0 = WidgetTerms.from_dict(data)

                    return widgets_item_type_0
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    widgets_item_type_1 = WidgetHistogram.from_dict(data)

                    return widgets_item_type_1
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    widgets_item_type_2 = WidgetScatterPlot.from_dict(data)

                    return widgets_item_type_2
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    widgets_item_type_3 = WidgetScatterPlotDeprecated.from_dict(data)

                    return widgets_item_type_3
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    widgets_item_type_4 = WidgetBoxPlot.from_dict(data)

                    return widgets_item_type_4
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    widgets_item_type_5 = WidgetPeriodicTable.from_dict(data)

                    return widgets_item_type_5
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                if not isinstance(data, dict):
                    raise TypeError()
                widgets_item_type_6 = WidgetPeriodicTableDeprecated.from_dict(data)

                return widgets_item_type_6

            widgets_item = _parse_widgets_item(widgets_item_data)

            widgets.append(widgets_item)

        dashboard = cls(
            widgets=widgets,
        )

        dashboard.additional_properties = d
        return dashboard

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
