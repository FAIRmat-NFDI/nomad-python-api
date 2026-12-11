from typing import Literal, cast

ToolStateEnum = Literal["running", "starting", "stopped", "stopping"]

TOOL_STATE_ENUM_VALUES: set[ToolStateEnum] = {
    "running",
    "starting",
    "stopped",
    "stopping",
}


def check_tool_state_enum(value: str) -> ToolStateEnum:
    if value in TOOL_STATE_ENUM_VALUES:
        return cast(ToolStateEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {TOOL_STATE_ENUM_VALUES!r}"
    )
