from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_validation_error import HTTPValidationError
from ...models.user_group import UserGroup
from ...models.user_group_edit import UserGroupEdit
from ...types import Response


def _get_kwargs(
    *,
    body: UserGroupEdit,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/groups",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPValidationError | UserGroup | None:
    if response.status_code == 201:
        response_201 = UserGroup.from_dict(response.json())

        return response_201

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[HTTPValidationError | UserGroup]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: UserGroupEdit,
) -> Response[HTTPValidationError | UserGroup]:
    """Create user group.

     Create user group.

    Args:
        body (UserGroupEdit): Model for creating or editing user groups.
            To modify members, use the 'members_info' field containing a
            full list of all members with their user_id and role.

            For backward compatibility, the deprecated 'members' field can be used instead.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | UserGroup]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    body: UserGroupEdit,
) -> HTTPValidationError | UserGroup | None:
    """Create user group.

     Create user group.

    Args:
        body (UserGroupEdit): Model for creating or editing user groups.
            To modify members, use the 'members_info' field containing a
            full list of all members with their user_id and role.

            For backward compatibility, the deprecated 'members' field can be used instead.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | UserGroup
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: UserGroupEdit,
) -> Response[HTTPValidationError | UserGroup]:
    """Create user group.

     Create user group.

    Args:
        body (UserGroupEdit): Model for creating or editing user groups.
            To modify members, use the 'members_info' field containing a
            full list of all members with their user_id and role.

            For backward compatibility, the deprecated 'members' field can be used instead.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | UserGroup]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: UserGroupEdit,
) -> HTTPValidationError | UserGroup | None:
    """Create user group.

     Create user group.

    Args:
        body (UserGroupEdit): Model for creating or editing user groups.
            To modify members, use the 'members_info' field containing a
            full list of all members with their user_id and role.

            For backward compatibility, the deprecated 'members' field can be used instead.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | UserGroup
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
