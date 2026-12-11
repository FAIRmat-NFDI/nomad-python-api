from typing import Literal, cast

PATQueryStateType0 = Literal["active", "inactive"]

PAT_QUERY_STATE_TYPE_0_VALUES: set[PATQueryStateType0] = {
    "active",
    "inactive",
}


def check_pat_query_state_type_0(value: str) -> PATQueryStateType0:
    if value in PAT_QUERY_STATE_TYPE_0_VALUES:
        return cast(PATQueryStateType0, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {PAT_QUERY_STATE_TYPE_0_VALUES!r}"
    )
