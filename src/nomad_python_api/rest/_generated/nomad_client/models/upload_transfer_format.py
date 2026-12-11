from typing import Literal, cast

UploadTransferFormat = Literal["bundle"]

UPLOAD_TRANSFER_FORMAT_VALUES: set[UploadTransferFormat] = {
    "bundle",
}


def check_upload_transfer_format(value: str) -> UploadTransferFormat:
    if value in UPLOAD_TRANSFER_FORMAT_VALUES:
        return cast(UploadTransferFormat, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {UPLOAD_TRANSFER_FORMAT_VALUES!r}"
    )
