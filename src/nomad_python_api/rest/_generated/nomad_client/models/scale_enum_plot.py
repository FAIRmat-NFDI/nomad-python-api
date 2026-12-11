from typing import Literal, cast

ScaleEnumPlot = Literal["linear", "log"]

SCALE_ENUM_PLOT_VALUES: set[ScaleEnumPlot] = {
    "linear",
    "log",
}


def check_scale_enum_plot(value: str) -> ScaleEnumPlot:
    if value in SCALE_ENUM_PLOT_VALUES:
        return cast(ScaleEnumPlot, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {SCALE_ENUM_PLOT_VALUES!r}"
    )
