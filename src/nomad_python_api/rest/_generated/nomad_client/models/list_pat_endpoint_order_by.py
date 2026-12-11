from typing import Literal, cast

ListPatEndpointOrderBy = Literal[
    "created_asc",
    "created_desc",
    "expires_asc",
    "expires_desc",
    "last_used_asc",
    "last_used_desc",
    "name_asc",
    "name_desc",
]

LIST_PAT_ENDPOINT_ORDER_BY_VALUES: set[ListPatEndpointOrderBy] = {
    "created_asc",
    "created_desc",
    "expires_asc",
    "expires_desc",
    "last_used_asc",
    "last_used_desc",
    "name_asc",
    "name_desc",
}


def check_list_pat_endpoint_order_by(value: str) -> ListPatEndpointOrderBy:
    if value in LIST_PAT_ENDPOINT_ORDER_BY_VALUES:
        return cast(ListPatEndpointOrderBy, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {LIST_PAT_ENDPOINT_ORDER_BY_VALUES!r}"
    )
