from typing import Literal, cast

OwnershipTransferCreateRequestTargetUserType = Literal["email", "user_id", "username"]

OWNERSHIP_TRANSFER_CREATE_REQUEST_TARGET_USER_TYPE_VALUES: set[
    OwnershipTransferCreateRequestTargetUserType
] = {
    "email",
    "user_id",
    "username",
}


def check_ownership_transfer_create_request_target_user_type(
    value: str,
) -> OwnershipTransferCreateRequestTargetUserType:
    if value in OWNERSHIP_TRANSFER_CREATE_REQUEST_TARGET_USER_TYPE_VALUES:
        return cast(OwnershipTransferCreateRequestTargetUserType, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {OWNERSHIP_TRANSFER_CREATE_REQUEST_TARGET_USER_TYPE_VALUES!r}"
    )
