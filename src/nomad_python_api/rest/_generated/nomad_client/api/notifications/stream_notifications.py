from http import HTTPStatus
from typing import Any, cast

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_validation_error import HTTPValidationError
from ...models.stream_notifications_source import (
    StreamNotificationsSource,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    source: StreamNotificationsSource | Unset = "all",
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_source: str | Unset = UNSET
    if not isinstance(source, Unset):
        json_source = source

    params["source"] = json_source

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/notifications",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = cast(Any, None)
        return response_200

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    source: StreamNotificationsSource | Unset = "all",
) -> Response[Any | HTTPValidationError]:
    """Stream notifications.

     Opens an authenticated Server-Sent Events (SSE) stream containing the current notifications. Use the
    `source` query parameter to select `all`, `user`, or `system` notifications. Each `notifications`
    event contains a JSON object with a `notifications` array. Records include `id`, `source`, `type`,
    `created_at`, optional `actor_user_id`, and `data`. The `data` object is source-specific; ownership
    transfer records contain `resource_type`, `event`, `resource_id`, and `resource_name`. The server
    emits keep-alive comments while there are no changes and closes the stream when the client
    disconnects.

    Args:
        source (StreamNotificationsSource | Unset): Notification source filter. Defaults to all
            sources. Currently supported: all, system, and user. Default: 'all'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        source=source,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    source: StreamNotificationsSource | Unset = "all",
) -> Any | HTTPValidationError | None:
    """Stream notifications.

     Opens an authenticated Server-Sent Events (SSE) stream containing the current notifications. Use the
    `source` query parameter to select `all`, `user`, or `system` notifications. Each `notifications`
    event contains a JSON object with a `notifications` array. Records include `id`, `source`, `type`,
    `created_at`, optional `actor_user_id`, and `data`. The `data` object is source-specific; ownership
    transfer records contain `resource_type`, `event`, `resource_id`, and `resource_name`. The server
    emits keep-alive comments while there are no changes and closes the stream when the client
    disconnects.

    Args:
        source (StreamNotificationsSource | Unset): Notification source filter. Defaults to all
            sources. Currently supported: all, system, and user. Default: 'all'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPValidationError
    """

    return sync_detailed(
        client=client,
        source=source,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    source: StreamNotificationsSource | Unset = "all",
) -> Response[Any | HTTPValidationError]:
    """Stream notifications.

     Opens an authenticated Server-Sent Events (SSE) stream containing the current notifications. Use the
    `source` query parameter to select `all`, `user`, or `system` notifications. Each `notifications`
    event contains a JSON object with a `notifications` array. Records include `id`, `source`, `type`,
    `created_at`, optional `actor_user_id`, and `data`. The `data` object is source-specific; ownership
    transfer records contain `resource_type`, `event`, `resource_id`, and `resource_name`. The server
    emits keep-alive comments while there are no changes and closes the stream when the client
    disconnects.

    Args:
        source (StreamNotificationsSource | Unset): Notification source filter. Defaults to all
            sources. Currently supported: all, system, and user. Default: 'all'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        source=source,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    source: StreamNotificationsSource | Unset = "all",
) -> Any | HTTPValidationError | None:
    """Stream notifications.

     Opens an authenticated Server-Sent Events (SSE) stream containing the current notifications. Use the
    `source` query parameter to select `all`, `user`, or `system` notifications. Each `notifications`
    event contains a JSON object with a `notifications` array. Records include `id`, `source`, `type`,
    `created_at`, optional `actor_user_id`, and `data`. The `data` object is source-specific; ownership
    transfer records contain `resource_type`, `event`, `resource_id`, and `resource_name`. The server
    emits keep-alive comments while there are no changes and closes the stream when the client
    disconnects.

    Args:
        source (StreamNotificationsSource | Unset): Notification source filter. Defaults to all
            sources. Currently supported: all, system, and user. Default: 'all'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            source=source,
        )
    ).parsed
