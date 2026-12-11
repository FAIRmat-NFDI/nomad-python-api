from typing import Literal, cast

BreakpointEnum = Literal["lg", "md", "sm", "xl", "xxl"]

BREAKPOINT_ENUM_VALUES: set[BreakpointEnum] = {
    "lg",
    "md",
    "sm",
    "xl",
    "xxl",
}


def check_breakpoint_enum(value: str) -> BreakpointEnum:
    if value in BREAKPOINT_ENUM_VALUES:
        return cast(BreakpointEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {BREAKPOINT_ENUM_VALUES!r}"
    )
