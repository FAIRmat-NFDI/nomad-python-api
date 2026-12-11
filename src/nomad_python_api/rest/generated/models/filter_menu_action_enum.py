from typing import Literal, cast

FilterMenuActionEnum = Literal["checkbox"]

FILTER_MENU_ACTION_ENUM_VALUES: set[FilterMenuActionEnum] = {
    "checkbox",
}


def check_filter_menu_action_enum(value: str) -> FilterMenuActionEnum:
    if value in FILTER_MENU_ACTION_ENUM_VALUES:
        return cast(FilterMenuActionEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {FILTER_MENU_ACTION_ENUM_VALUES!r}"
    )
