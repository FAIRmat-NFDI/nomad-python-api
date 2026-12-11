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
    from ..models.axis import Axis
    from ..models.axis_scale import AxisScale
    from ..models.widget_histogram_layout import WidgetHistogramLayout


T = TypeVar("T", bound="WidgetHistogram")


@_attrs_define
class WidgetHistogram:
    """Histogram widget configuration."""

    layout: WidgetHistogramLayout
    """
            Defines widget size and grid positioning for different breakpoints. The
            following breakpoints are supported: `sm`, `md`, `lg`, `xl` and `xxl`.
         """
    type_: Literal["histogram"]
    """ Set as `histogram` to get this widget type. """
    x: Axis | str
    """ Configures the information source and display options for the x-axis. """
    y: AxisScale | str
    """ Configures the information source and display options for the y-axis. """
    autorange: bool | Unset = False
    """ Whether to automatically set the range according to the data limits. """
    description: None | str | Unset = UNSET
    """
            Optional description of the widget and the data it is showing. Can contain
            markdown notation. If populated, an icon is shown next to the title that can be
            clicked to show the description.
             """
    n_bins: int | None | Unset = UNSET
    """
            Maximum number of histogram bins to request. Notice that the returned number of bins
            may be smaller if there are fewer data items available.
             """
    nbins: int | None | Unset = UNSET
    quantity: None | str | Unset = UNSET
    scale: None | ScaleEnum | Unset = UNSET
    show_input: bool | Unset = True
    """ Whether to show text input field. """
    showinput: bool | None | Unset = UNSET
    title: None | str | Unset = UNSET
    """ Custom widget title. If not specified, a widget-specific default title is used. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.axis import Axis
        from ..models.axis_scale import AxisScale

        layout = self.layout.to_dict()

        type_ = self.type_

        x: dict[str, Any] | str
        if isinstance(self.x, Axis):
            x = self.x.to_dict()
        else:
            x = self.x

        y: dict[str, Any] | str
        if isinstance(self.y, AxisScale):
            y = self.y.to_dict()
        else:
            y = self.y

        autorange = self.autorange

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        n_bins: int | None | Unset
        if isinstance(self.n_bins, Unset):
            n_bins = UNSET
        else:
            n_bins = self.n_bins

        nbins: int | None | Unset
        if isinstance(self.nbins, Unset):
            nbins = UNSET
        else:
            nbins = self.nbins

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
                "type": type_,
                "x": x,
                "y": y,
            }
        )
        if autorange is not UNSET:
            field_dict["autorange"] = autorange
        if description is not UNSET:
            field_dict["description"] = description
        if n_bins is not UNSET:
            field_dict["n_bins"] = n_bins
        if nbins is not UNSET:
            field_dict["nbins"] = nbins
        if quantity is not UNSET:
            field_dict["quantity"] = quantity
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
        from ..models.axis import Axis
        from ..models.axis_scale import AxisScale
        from ..models.widget_histogram_layout import WidgetHistogramLayout

        d = dict(src_dict)
        layout = WidgetHistogramLayout.from_dict(d.pop("layout"))

        type_ = cast(Literal["histogram"], d.pop("type"))
        if type_ != "histogram":
            raise ValueError(f"type must match const 'histogram', got '{type_}'")

        def _parse_x(data: object) -> Axis | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                x_type_0 = Axis.from_dict(data)

                return x_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Axis | str, data)

        x = _parse_x(d.pop("x"))

        def _parse_y(data: object) -> AxisScale | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                y_type_0 = AxisScale.from_dict(data)

                return y_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AxisScale | str, data)

        y = _parse_y(d.pop("y"))

        autorange = d.pop("autorange", UNSET)

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_n_bins(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        n_bins = _parse_n_bins(d.pop("n_bins", UNSET))

        def _parse_nbins(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        nbins = _parse_nbins(d.pop("nbins", UNSET))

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

        widget_histogram = cls(
            layout=layout,
            type_=type_,
            x=x,
            y=y,
            autorange=autorange,
            description=description,
            n_bins=n_bins,
            nbins=nbins,
            quantity=quantity,
            scale=scale,
            show_input=show_input,
            showinput=showinput,
            title=title,
        )

        widget_histogram.additional_properties = d
        return widget_histogram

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
