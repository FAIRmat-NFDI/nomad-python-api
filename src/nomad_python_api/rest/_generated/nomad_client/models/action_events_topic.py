from typing import Literal, cast

ActionEventsTopic = Literal["action", "processing"]

ACTION_EVENTS_TOPIC_VALUES: set[ActionEventsTopic] = {
    "action",
    "processing",
}


def check_action_events_topic(value: str) -> ActionEventsTopic:
    if value in ACTION_EVENTS_TOPIC_VALUES:
        return cast(ActionEventsTopic, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {ACTION_EVENTS_TOPIC_VALUES!r}"
    )
