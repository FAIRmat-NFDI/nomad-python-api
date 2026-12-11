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
    from ..models.axis import Axis
    from ..models.markers import Markers
    from ..models.widget_box_plot_layout import WidgetBoxPlotLayout


T = TypeVar("T", bound="WidgetBoxPlot")


@_attrs_define
class WidgetBoxPlot:
    """Box plot widget configuration."""

    layout: WidgetBoxPlotLayout
    """
            Defines widget size and grid positioning for different breakpoints. The
            following breakpoints are supported: `sm`, `md`, `lg`, `xl` and `xxl`.
         """
    type_: Literal["box_plot"]
    """ Set as `box_plot` to get this type. """
    y: Axis
    """ Configuration for a plot axis with limited scaling options. """
    autorange: bool | Unset = True
    """ Whether to automatically set the range according to the data limits. """
    description: None | str | Unset = UNSET
    """
            Optional description of the widget and the data it is showing. Can contain
            markdown notation. If populated, an icon is shown next to the title that can be
            clicked to show the description.
             """
    group_by: None | str | Unset = UNSET
    """
            Optional quantity used to group data into separate boxes along the x-axis. The
            groups will be ordered by the number of points matching each group in a descending
            order.
             """
    group_by_size: int | Unset = 10
    """
            Maximum number of groups to request when `group_by` is set. Note that the returned
            number of groups may be smaller because any group which does not contain the
            y-value still count in this limit, but are not returned to avoid visualization of
            empty groups.
             """
    markers: Markers | None | Unset = UNSET
    """ Configures the information source and display options for the markers. """
    sample_size: int | Unset = 1000
    """
            Maximum number of samples to fetch. Notice that the actual number of data points
            may be more or less, depending on how many entries exist and how many of the
            requested values each entry contains.
             """
    show_points: bool | Unset = True
    """ Whether to show individual data points. """
    subgroup_by: None | str | Unset = UNSET
    """
            Optional quantity used to subgroup the groups into separate boxes along the
            x-axis. The subgroups will be ordered by the number of points matching each group
            in a descending order.
             """
    subgroup_by_size: None | str | Unset = UNSET
    """
            Maximum number of subgroups to request when `subgroup_by` is set. Note that the
            returned number of subgroups may be smaller because any subgroup which does not
            contain the y-value still count in this limit, but are not returned to avoid
            visualization of empty groups.
             """
    title: None | str | Unset = UNSET
    """ Custom widget title. If not specified, a widget-specific default title is used. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.markers import Markers

        layout = self.layout.to_dict()

        type_ = self.type_

        y = self.y.to_dict()

        autorange = self.autorange

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        group_by: None | str | Unset
        if isinstance(self.group_by, Unset):
            group_by = UNSET
        else:
            group_by = self.group_by

        group_by_size = self.group_by_size

        markers: dict[str, Any] | None | Unset
        if isinstance(self.markers, Unset):
            markers = UNSET
        elif isinstance(self.markers, Markers):
            markers = self.markers.to_dict()
        else:
            markers = self.markers

        sample_size = self.sample_size

        show_points = self.show_points

        subgroup_by: None | str | Unset
        if isinstance(self.subgroup_by, Unset):
            subgroup_by = UNSET
        else:
            subgroup_by = self.subgroup_by

        subgroup_by_size: None | str | Unset
        if isinstance(self.subgroup_by_size, Unset):
            subgroup_by_size = UNSET
        else:
            subgroup_by_size = self.subgroup_by_size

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
                "y": y,
            }
        )
        if autorange is not UNSET:
            field_dict["autorange"] = autorange
        if description is not UNSET:
            field_dict["description"] = description
        if group_by is not UNSET:
            field_dict["group_by"] = group_by
        if group_by_size is not UNSET:
            field_dict["group_by_size"] = group_by_size
        if markers is not UNSET:
            field_dict["markers"] = markers
        if sample_size is not UNSET:
            field_dict["sample_size"] = sample_size
        if show_points is not UNSET:
            field_dict["show_points"] = show_points
        if subgroup_by is not UNSET:
            field_dict["subgroup_by"] = subgroup_by
        if subgroup_by_size is not UNSET:
            field_dict["subgroup_by_size"] = subgroup_by_size
        if title is not UNSET:
            field_dict["title"] = title

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.axis import Axis
        from ..models.markers import Markers
        from ..models.widget_box_plot_layout import WidgetBoxPlotLayout

        d = dict(src_dict)
        layout = WidgetBoxPlotLayout.from_dict(d.pop("layout"))

        type_ = cast(Literal["box_plot"], d.pop("type"))
        if type_ != "box_plot":
            raise ValueError(f"type must match const 'box_plot', got '{type_}'")

        y = Axis.from_dict(d.pop("y"))

        autorange = d.pop("autorange", UNSET)

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_group_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        group_by = _parse_group_by(d.pop("group_by", UNSET))

        group_by_size = d.pop("group_by_size", UNSET)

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

        show_points = d.pop("show_points", UNSET)

        def _parse_subgroup_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        subgroup_by = _parse_subgroup_by(d.pop("subgroup_by", UNSET))

        def _parse_subgroup_by_size(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        subgroup_by_size = _parse_subgroup_by_size(d.pop("subgroup_by_size", UNSET))

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        widget_box_plot = cls(
            layout=layout,
            type_=type_,
            y=y,
            autorange=autorange,
            description=description,
            group_by=group_by,
            group_by_size=group_by_size,
            markers=markers,
            sample_size=sample_size,
            show_points=show_points,
            subgroup_by=subgroup_by,
            subgroup_by_size=subgroup_by_size,
            title=title,
        )

        widget_box_plot.additional_properties = d
        return widget_box_plot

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
