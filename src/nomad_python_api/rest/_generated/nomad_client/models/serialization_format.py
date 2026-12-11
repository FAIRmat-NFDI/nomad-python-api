from typing import Literal, cast

SerializationFormat = Literal["jsonschema", "metainfo"]

SERIALIZATION_FORMAT_VALUES: set[SerializationFormat] = {
    "jsonschema",
    "metainfo",
}


def check_serialization_format(value: str) -> SerializationFormat:
    if value in SERIALIZATION_FORMAT_VALUES:
        return cast(SerializationFormat, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {SERIALIZATION_FORMAT_VALUES!r}"
    )
