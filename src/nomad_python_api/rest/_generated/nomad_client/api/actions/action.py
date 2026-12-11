from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.action_record import ActionRecord
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import Response


def _get_kwargs(
    action_instance_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/actions/{action_instance_id}".format(
            action_instance_id=quote(str(action_instance_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ActionRecord | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = ActionRecord.from_dict(response.json())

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
) -> Response[ActionRecord | HTTPExceptionModel | HTTPValidationError]:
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
) -> Response[ActionRecord | HTTPExceptionModel | HTTPValidationError]:
    """Get a specific action of the authenticated user.

     Gets a specific action for the authenticated user.

    Args:
        action_instance_id: The ID of the action instance.
        user: The authenticated user.

    Returns:
        The action.

    Args:
        action_instance_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ActionRecord | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        action_instance_id=action_instance_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
) -> ActionRecord | HTTPExceptionModel | HTTPValidationError | None:
    """Get a specific action of the authenticated user.

     Gets a specific action for the authenticated user.

    Args:
        action_instance_id: The ID of the action instance.
        user: The authenticated user.

    Returns:
        The action.

    Args:
        action_instance_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ActionRecord | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        action_instance_id=action_instance_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
) -> Response[ActionRecord | HTTPExceptionModel | HTTPValidationError]:
    """Get a specific action of the authenticated user.

     Gets a specific action for the authenticated user.

    Args:
        action_instance_id: The ID of the action instance.
        user: The authenticated user.

    Returns:
        The action.

    Args:
        action_instance_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ActionRecord | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        action_instance_id=action_instance_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
) -> ActionRecord | HTTPExceptionModel | HTTPValidationError | None:
    """Get a specific action of the authenticated user.

     Gets a specific action for the authenticated user.

    Args:
        action_instance_id: The ID of the action instance.
        user: The authenticated user.

    Returns:
        The action.

    Args:
        action_instance_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ActionRecord | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            action_instance_id=action_instance_id,
            client=client,
        )
    ).parsed
