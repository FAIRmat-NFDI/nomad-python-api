from typing import Literal, cast

FilterMenuSizeEnum = Literal["l", "m", "s", "xl"]

FILTER_MENU_SIZE_ENUM_VALUES: set[FilterMenuSizeEnum] = {
    "l",
    "m",
    "s",
    "xl",
}


def check_filter_menu_size_enum(value: str) -> FilterMenuSizeEnum:
    if value in FILTER_MENU_SIZE_ENUM_VALUES:
        return cast(FilterMenuSizeEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {FILTER_MENU_SIZE_ENUM_VALUES!r}"
    )
