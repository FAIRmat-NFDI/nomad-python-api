from typing import Literal, cast

StreamNotificationsSource = Literal["all", "system", "user"]

STREAM_NOTIFICATIONS_SOURCE_VALUES: set[StreamNotificationsSource] = {
    "all",
    "system",
    "user",
}


def check_stream_notifications_source(value: str) -> StreamNotificationsSource:
    if value in STREAM_NOTIFICATIONS_SOURCE_VALUES:
        return cast(StreamNotificationsSource, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {STREAM_NOTIFICATIONS_SOURCE_VALUES!r}"
    )
