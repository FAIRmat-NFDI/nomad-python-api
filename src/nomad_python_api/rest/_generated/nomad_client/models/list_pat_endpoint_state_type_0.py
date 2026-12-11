from typing import Literal, cast

ListPatEndpointStateType0 = Literal["active", "inactive"]

LIST_PAT_ENDPOINT_STATE_TYPE_0_VALUES: set[ListPatEndpointStateType0] = {
    "active",
    "inactive",
}


def check_list_pat_endpoint_state_type_0(value: str) -> ListPatEndpointStateType0:
    if value in LIST_PAT_ENDPOINT_STATE_TYPE_0_VALUES:
        return cast(ListPatEndpointStateType0, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {LIST_PAT_ENDPOINT_STATE_TYPE_0_VALUES!r}"
    )
