from typing import Literal, cast

ArchiveChangeAction = Literal["remove", "upsert"]

ARCHIVE_CHANGE_ACTION_VALUES: set[ArchiveChangeAction] = {
    "remove",
    "upsert",
}


def check_archive_change_action(value: str) -> ArchiveChangeAction:
    if value in ARCHIVE_CHANGE_ACTION_VALUES:
        return cast(ArchiveChangeAction, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {ARCHIVE_CHANGE_ACTION_VALUES!r}"
    )
