from typing import Literal, cast

OwnershipTransferRespondRequestAction = Literal["accept", "refuse"]

OWNERSHIP_TRANSFER_RESPOND_REQUEST_ACTION_VALUES: set[
    OwnershipTransferRespondRequestAction
] = {
    "accept",
    "refuse",
}


def check_ownership_transfer_respond_request_action(
    value: str,
) -> OwnershipTransferRespondRequestAction:
    if value in OWNERSHIP_TRANSFER_RESPOND_REQUEST_ACTION_VALUES:
        return cast(OwnershipTransferRespondRequestAction, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {OWNERSHIP_TRANSFER_RESPOND_REQUEST_ACTION_VALUES!r}"
    )
