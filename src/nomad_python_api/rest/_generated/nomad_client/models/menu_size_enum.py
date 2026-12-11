from typing import Literal, cast

MenuSizeEnum = Literal["lg", "md", "sm", "xl", "xs", "xxl"]

MENU_SIZE_ENUM_VALUES: set[MenuSizeEnum] = {
    "lg",
    "md",
    "sm",
    "xl",
    "xs",
    "xxl",
}


def check_menu_size_enum(value: str) -> MenuSizeEnum:
    if value in MENU_SIZE_ENUM_VALUES:
        return cast(MenuSizeEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {MENU_SIZE_ENUM_VALUES!r}"
    )
