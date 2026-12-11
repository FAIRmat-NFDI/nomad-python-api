from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.app import App
from ...models.http_exception_model import HTTPExceptionModel
from ...models.validate_response_validate_apps_validate_post import (
    ValidateResponseValidateAppsValidatePost,
)
from ...types import Response


def _get_kwargs(
    *,
    body: App,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/apps/validate",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | ValidateResponseValidateAppsValidatePost | None:
    if response.status_code == 200:
        response_200 = ValidateResponseValidateAppsValidatePost.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 422:
        response_422 = HTTPExceptionModel.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[HTTPExceptionModel | ValidateResponseValidateAppsValidatePost]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: App,
) -> Response[HTTPExceptionModel | ValidateResponseValidateAppsValidatePost]:
    """Validate an app setup

     Validates the given app configuration and return the validated version together
    with the search quantities that are used in it.

    Args:
        body (App): Defines the layout and functionality for an App.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | ValidateResponseValidateAppsValidatePost]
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
    body: App,
) -> HTTPExceptionModel | ValidateResponseValidateAppsValidatePost | None:
    """Validate an app setup

     Validates the given app configuration and return the validated version together
    with the search quantities that are used in it.

    Args:
        body (App): Defines the layout and functionality for an App.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | ValidateResponseValidateAppsValidatePost
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: App,
) -> Response[HTTPExceptionModel | ValidateResponseValidateAppsValidatePost]:
    """Validate an app setup

     Validates the given app configuration and return the validated version together
    with the search quantities that are used in it.

    Args:
        body (App): Defines the layout and functionality for an App.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | ValidateResponseValidateAppsValidatePost]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: App,
) -> HTTPExceptionModel | ValidateResponseValidateAppsValidatePost | None:
    """Validate an app setup

     Validates the given app configuration and return the validated version together
    with the search quantities that are used in it.

    Args:
        body (App): Defines the layout and functionality for an App.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | ValidateResponseValidateAppsValidatePost
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
