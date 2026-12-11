from typing import Literal, cast

Owner = Literal["admin", "all", "public", "shared", "staging", "user", "visible"]

OWNER_VALUES: set[Owner] = {
    "admin",
    "all",
    "public",
    "shared",
    "staging",
    "user",
    "visible",
}


def check_owner(value: str) -> Owner:
    if value in OWNER_VALUES:
        return cast(Owner, value)
    raise TypeError(f"Unexpected value {value!r}. Expected one of {OWNER_VALUES!r}")
