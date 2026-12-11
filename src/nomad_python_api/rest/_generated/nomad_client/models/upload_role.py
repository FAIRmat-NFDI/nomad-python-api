from typing import Literal, cast

UploadRole = Literal["coauthor", "main_author", "reviewer"]

UPLOAD_ROLE_VALUES: set[UploadRole] = {
    "coauthor",
    "main_author",
    "reviewer",
}


def check_upload_role(value: str) -> UploadRole:
    if value in UPLOAD_ROLE_VALUES:
        return cast(UploadRole, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {UPLOAD_ROLE_VALUES!r}"
    )
