from typing import Literal, cast

ActionAssetPurpose = Literal["action_signal", "action_start"]

ACTION_ASSET_PURPOSE_VALUES: set[ActionAssetPurpose] = {
    "action_signal",
    "action_start",
}


def check_action_asset_purpose(value: str) -> ActionAssetPurpose:
    if value in ACTION_ASSET_PURPOSE_VALUES:
        return cast(ActionAssetPurpose, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {ACTION_ASSET_PURPOSE_VALUES!r}"
    )
