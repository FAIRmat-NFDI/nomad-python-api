from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_validation_error import HTTPValidationError
from ...models.users import Users
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    prefix: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    username: list[str] | None | Unset = UNSET,
    email: list[str] | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_prefix: None | str | Unset
    if isinstance(prefix, Unset):
        json_prefix = UNSET
    else:
        json_prefix = prefix
    params["prefix"] = json_prefix

    json_user_id: list[str] | None | Unset
    if isinstance(user_id, Unset):
        json_user_id = UNSET
    elif isinstance(user_id, list):
        json_user_id = user_id

    else:
        json_user_id = user_id
    params["user_id"] = json_user_id

    json_username: list[str] | None | Unset
    if isinstance(username, Unset):
        json_username = UNSET
    elif isinstance(username, list):
        json_username = username

    else:
        json_username = username
    params["username"] = json_username

    json_email: list[str] | None | Unset
    if isinstance(email, Unset):
        json_email = UNSET
    elif isinstance(email, list):
        json_email = email

    else:
        json_email = email
    params["email"] = json_email

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/users",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPValidationError | Users | None:
    if response.status_code == 200:
        response_200 = Users.from_dict(response.json())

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
) -> Response[HTTPValidationError | Users]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    prefix: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    username: list[str] | None | Unset = UNSET,
    email: list[str] | None | Unset = UNSET,
) -> Response[HTTPValidationError | Users]:
    """Get existing users

     Get existing users for given criteria

    Args:
        prefix (None | str | Unset): Search the user with the given prefix.
        user_id (list[str] | None | Unset): To get the user(s) by their user_id(s).
        username (list[str] | None | Unset): To get the user(s) by their username(s).
        email (list[str] | None | Unset): To get the user(s) by their email(s).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | Users]
    """

    kwargs = _get_kwargs(
        prefix=prefix,
        user_id=user_id,
        username=username,
        email=email,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    prefix: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    username: list[str] | None | Unset = UNSET,
    email: list[str] | None | Unset = UNSET,
) -> HTTPValidationError | Users | None:
    """Get existing users

     Get existing users for given criteria

    Args:
        prefix (None | str | Unset): Search the user with the given prefix.
        user_id (list[str] | None | Unset): To get the user(s) by their user_id(s).
        username (list[str] | None | Unset): To get the user(s) by their username(s).
        email (list[str] | None | Unset): To get the user(s) by their email(s).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | Users
    """

    return sync_detailed(
        client=client,
        prefix=prefix,
        user_id=user_id,
        username=username,
        email=email,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    prefix: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    username: list[str] | None | Unset = UNSET,
    email: list[str] | None | Unset = UNSET,
) -> Response[HTTPValidationError | Users]:
    """Get existing users

     Get existing users for given criteria

    Args:
        prefix (None | str | Unset): Search the user with the given prefix.
        user_id (list[str] | None | Unset): To get the user(s) by their user_id(s).
        username (list[str] | None | Unset): To get the user(s) by their username(s).
        email (list[str] | None | Unset): To get the user(s) by their email(s).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | Users]
    """

    kwargs = _get_kwargs(
        prefix=prefix,
        user_id=user_id,
        username=username,
        email=email,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    prefix: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    username: list[str] | None | Unset = UNSET,
    email: list[str] | None | Unset = UNSET,
) -> HTTPValidationError | Users | None:
    """Get existing users

     Get existing users for given criteria

    Args:
        prefix (None | str | Unset): Search the user with the given prefix.
        user_id (list[str] | None | Unset): To get the user(s) by their user_id(s).
        username (list[str] | None | Unset): To get the user(s) by their username(s).
        email (list[str] | None | Unset): To get the user(s) by their email(s).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | Users
    """

    return (
        await asyncio_detailed(
            client=client,
            prefix=prefix,
            user_id=user_id,
            username=username,
            email=email,
        )
    ).parsed
