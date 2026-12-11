from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.action_events_topic import ActionEventsTopic
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    action_instance_id: str,
    *,
    from_offset: int | None | Unset = UNSET,
    topic: ActionEventsTopic | Unset = "action",
    last_event_id: None | str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(last_event_id, Unset):
        headers["Last-Event-ID"] = last_event_id

    params: dict[str, Any] = {}

    json_from_offset: int | None | Unset
    if isinstance(from_offset, Unset):
        json_from_offset = UNSET
    else:
        json_from_offset = from_offset
    params["from_offset"] = json_from_offset

    json_topic: str | Unset = UNSET
    if not isinstance(topic, Unset):
        json_topic = topic

    params["topic"] = json_topic

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/actions/{action_instance_id}/events".format(
            action_instance_id=quote(str(action_instance_id), safe=""),
        ),
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = response.json()
        return response_200

    if response.status_code == 401:
        response_401 = HTTPExceptionModel.from_dict(response.json())

        return response_401

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
    from_offset: int | None | Unset = UNSET,
    topic: ActionEventsTopic | Unset = "action",
    last_event_id: None | str | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Stream workflow events

     Subscribes to opt-in Workflow Streams events for action or processing topics.

    Args:
        action_instance_id (str):
        from_offset (int | None | Unset): Temporal stream offset to start from. If omitted, Last-
            Event-ID is used when present, otherwise streaming starts at offset 0.
        topic (ActionEventsTopic | Unset): Event topic to subscribe to. Default: 'action'.
        last_event_id (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        action_instance_id=action_instance_id,
        from_offset=from_offset,
        topic=topic,
        last_event_id=last_event_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
    from_offset: int | None | Unset = UNSET,
    topic: ActionEventsTopic | Unset = "action",
    last_event_id: None | str | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Stream workflow events

     Subscribes to opt-in Workflow Streams events for action or processing topics.

    Args:
        action_instance_id (str):
        from_offset (int | None | Unset): Temporal stream offset to start from. If omitted, Last-
            Event-ID is used when present, otherwise streaming starts at offset 0.
        topic (ActionEventsTopic | Unset): Event topic to subscribe to. Default: 'action'.
        last_event_id (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        action_instance_id=action_instance_id,
        client=client,
        from_offset=from_offset,
        topic=topic,
        last_event_id=last_event_id,
    ).parsed


async def asyncio_detailed(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
    from_offset: int | None | Unset = UNSET,
    topic: ActionEventsTopic | Unset = "action",
    last_event_id: None | str | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Stream workflow events

     Subscribes to opt-in Workflow Streams events for action or processing topics.

    Args:
        action_instance_id (str):
        from_offset (int | None | Unset): Temporal stream offset to start from. If omitted, Last-
            Event-ID is used when present, otherwise streaming starts at offset 0.
        topic (ActionEventsTopic | Unset): Event topic to subscribe to. Default: 'action'.
        last_event_id (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        action_instance_id=action_instance_id,
        from_offset=from_offset,
        topic=topic,
        last_event_id=last_event_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
    from_offset: int | None | Unset = UNSET,
    topic: ActionEventsTopic | Unset = "action",
    last_event_id: None | str | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Stream workflow events

     Subscribes to opt-in Workflow Streams events for action or processing topics.

    Args:
        action_instance_id (str):
        from_offset (int | None | Unset): Temporal stream offset to start from. If omitted, Last-
            Event-ID is used when present, otherwise streaming starts at offset 0.
        topic (ActionEventsTopic | Unset): Event topic to subscribe to. Default: 'action'.
        last_event_id (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            action_instance_id=action_instance_id,
            client=client,
            from_offset=from_offset,
            topic=topic,
            last_event_id=last_event_id,
        )
    ).parsed
