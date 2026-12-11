from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_entry_point_response_get_entry_point_apps_entry_points_app_path_get import (
    GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet,
)
from ...models.http_exception_model import HTTPExceptionModel
from ...types import Response


def _get_kwargs(
    app_path: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/apps/entry-points/{app_path}".format(
            app_path=quote(str(app_path), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet
    | HTTPExceptionModel
    | None
):
    if response.status_code == 200:
        response_200 = (
            GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 404:
        response_404 = HTTPExceptionModel.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = HTTPExceptionModel.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet | HTTPExceptionModel
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    app_path: str,
    *,
    client: AuthenticatedClient,
) -> Response[
    GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet | HTTPExceptionModel
]:
    """Get a specific app

     Entry point for getting information about a specific app

    Args:
        app_path (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet | HTTPExceptionModel]
    """

    kwargs = _get_kwargs(
        app_path=app_path,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    app_path: str,
    *,
    client: AuthenticatedClient,
) -> (
    GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet
    | HTTPExceptionModel
    | None
):
    """Get a specific app

     Entry point for getting information about a specific app

    Args:
        app_path (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet | HTTPExceptionModel
    """

    return sync_detailed(
        app_path=app_path,
        client=client,
    ).parsed


async def asyncio_detailed(
    app_path: str,
    *,
    client: AuthenticatedClient,
) -> Response[
    GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet | HTTPExceptionModel
]:
    """Get a specific app

     Entry point for getting information about a specific app

    Args:
        app_path (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet | HTTPExceptionModel]
    """

    kwargs = _get_kwargs(
        app_path=app_path,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    app_path: str,
    *,
    client: AuthenticatedClient,
) -> (
    GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet
    | HTTPExceptionModel
    | None
):
    """Get a specific app

     Entry point for getting information about a specific app

    Args:
        app_path (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetEntryPointResponseGetEntryPointAppsEntryPointsAppPathGet | HTTPExceptionModel
    """

    return (
        await asyncio_detailed(
            app_path=app_path,
            client=client,
        )
    ).parsed
