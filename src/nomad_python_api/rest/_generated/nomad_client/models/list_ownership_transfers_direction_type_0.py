from typing import Literal, cast

ListOwnershipTransfersDirectionType0 = Literal["all", "incoming", "outgoing"]

LIST_OWNERSHIP_TRANSFERS_DIRECTION_TYPE_0_VALUES: set[
    ListOwnershipTransfersDirectionType0
] = {
    "all",
    "incoming",
    "outgoing",
}


def check_list_ownership_transfers_direction_type_0(
    value: str,
) -> ListOwnershipTransfersDirectionType0:
    if value in LIST_OWNERSHIP_TRANSFERS_DIRECTION_TYPE_0_VALUES:
        return cast(ListOwnershipTransfersDirectionType0, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {LIST_OWNERSHIP_TRANSFERS_DIRECTION_TYPE_0_VALUES!r}"
    )
