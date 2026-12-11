from typing import Literal, cast

DatasetType = Literal["foreign", "owned"]

DATASET_TYPE_VALUES: set[DatasetType] = {
    "foreign",
    "owned",
}


def check_dataset_type(value: str) -> DatasetType:
    if value in DATASET_TYPE_VALUES:
        return cast(DatasetType, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {DATASET_TYPE_VALUES!r}"
    )
