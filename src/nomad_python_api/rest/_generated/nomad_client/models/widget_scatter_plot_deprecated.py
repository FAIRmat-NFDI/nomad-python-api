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
    from ..models.axis_limited_scale import AxisLimitedScale
    from ..models.markers import Markers
    from ..models.widget_scatter_plot_deprecated_layout import (
        WidgetScatterPlotDeprecatedLayout,
    )


T = TypeVar("T", bound="WidgetScatterPlotDeprecated")


@_attrs_define
class WidgetScatterPlotDeprecated:
    """Deprecated copy of WidgetScatterPlot with a misspelled type."""

    layout: WidgetScatterPlotDeprecatedLayout
    """
            Defines widget size and grid positioning for different breakpoints. The
            following breakpoints are supported: `sm`, `md`, `lg`, `xl` and `xxl`.
         """
    type_: Literal["scatterplot"]
    """ Set as `scatterplot` to get this type. """
    x: AxisLimitedScale | str
    """ Configures the information source and display options for the x-axis. """
    y: AxisLimitedScale | str
    """ Configures the information source and display options for the y-axis. """
    autorange: bool | Unset = True
    """ Whether to automatically set the range according to the data limits. """
    color: None | str | Unset = UNSET
    """
            Quantity used for coloring points. Note that this field is deprecated
            and `markers` should be used instead.
             """
    description: None | str | Unset = UNSET
    """
            Optional description of the widget and the data it is showing. Can contain
            markdown notation. If populated, an icon is shown next to the title that can be
            clicked to show the description.
             """
    drag_mode: str | Unset = "zoom"
    """ Action to perform on mouse drag. """
    markers: Markers | None | Unset = UNSET
    """ Configures the information source and display options for the markers. """
    sample_size: int | Unset = 1000
    """
            Maximum number of samples to fetch. Notice that the actual number of data points
            may be more or less, depending on how many entries exist and how many of the
            requested values each entry contains.
             """
    size: int | Unset = 1000
    """
            Maximum number of entries to fetch. Notice that the actual number may be
            more or less, depending on how many entries exist and how many of the
            requested values each entry contains.
             """
    title: None | str | Unset = UNSET
    """ Custom widget title. If not specified, a widget-specific default title is used. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.axis_limited_scale import AxisLimitedScale
        from ..models.markers import Markers

        layout = self.layout.to_dict()

        type_ = self.type_

        x: dict[str, Any] | str
        if isinstance(self.x, AxisLimitedScale):
            x = self.x.to_dict()
        else:
            x = self.x

        y: dict[str, Any] | str
        if isinstance(self.y, AxisLimitedScale):
            y = self.y.to_dict()
        else:
            y = self.y

        autorange = self.autorange

        color: None | str | Unset
        if isinstance(self.color, Unset):
            color = UNSET
        else:
            color = self.color

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        drag_mode = self.drag_mode

        markers: dict[str, Any] | None | Unset
        if isinstance(self.markers, Unset):
            markers = UNSET
        elif isinstance(self.markers, Markers):
            markers = self.markers.to_dict()
        else:
            markers = self.markers

        sample_size = self.sample_size

        size = self.size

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
                "type": type_,
                "x": x,
                "y": y,
            }
        )
        if autorange is not UNSET:
            field_dict["autorange"] = autorange
        if color is not UNSET:
            field_dict["color"] = color
        if description is not UNSET:
            field_dict["description"] = description
        if drag_mode is not UNSET:
            field_dict["drag_mode"] = drag_mode
        if markers is not UNSET:
            field_dict["markers"] = markers
        if sample_size is not UNSET:
            field_dict["sample_size"] = sample_size
        if size is not UNSET:
            field_dict["size"] = size
        if title is not UNSET:
            field_dict["title"] = title

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.axis_limited_scale import AxisLimitedScale
        from ..models.markers import Markers
        from ..models.widget_scatter_plot_deprecated_layout import (
            WidgetScatterPlotDeprecatedLayout,
        )

        d = dict(src_dict)
        layout = WidgetScatterPlotDeprecatedLayout.from_dict(d.pop("layout"))

        type_ = cast(Literal["scatterplot"], d.pop("type"))
        if type_ != "scatterplot":
            raise ValueError(f"type must match const 'scatterplot', got '{type_}'")

        def _parse_x(data: object) -> AxisLimitedScale | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                x_type_0 = AxisLimitedScale.from_dict(data)

                return x_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AxisLimitedScale | str, data)

        x = _parse_x(d.pop("x"))

        def _parse_y(data: object) -> AxisLimitedScale | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                y_type_0 = AxisLimitedScale.from_dict(data)

                return y_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AxisLimitedScale | str, data)

        y = _parse_y(d.pop("y"))

        autorange = d.pop("autorange", UNSET)

        def _parse_color(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        color = _parse_color(d.pop("color", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        drag_mode = d.pop("drag_mode", UNSET)

        def _parse_markers(data: object) -> Markers | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                markers_type_0 = Markers.from_dict(data)

                return markers_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Markers | None | Unset, data)

        markers = _parse_markers(d.pop("markers", UNSET))

        sample_size = d.pop("sample_size", UNSET)

        size = d.pop("size", UNSET)

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        widget_scatter_plot_deprecated = cls(
            layout=layout,
            type_=type_,
            x=x,
            y=y,
            autorange=autorange,
            color=color,
            description=description,
            drag_mode=drag_mode,
            markers=markers,
            sample_size=sample_size,
            size=size,
            title=title,
        )

        widget_scatter_plot_deprecated.additional_properties = d
        return widget_scatter_plot_deprecated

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
