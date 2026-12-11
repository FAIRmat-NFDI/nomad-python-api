from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.body_get_token_auth_token_post import BodyGetTokenAuthTokenPost
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.oidc_token import OIDCToken
from ...types import Response


def _get_kwargs(
    *,
    body: BodyGetTokenAuthTokenPost,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/auth/token",
    }

    _kwargs["data"] = body.to_dict()

    headers["Content-Type"] = "application/x-www-form-urlencoded"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | OIDCToken | None:
    if response.status_code == 200:
        response_200 = OIDCToken.from_dict(response.json())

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
) -> Response[HTTPExceptionModel | HTTPValidationError | OIDCToken]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: BodyGetTokenAuthTokenPost,
) -> Response[HTTPExceptionModel | HTTPValidationError | OIDCToken]:
    """Get an OIDC token response

     Implements the OpenID Connect (OIDC) Resource Owner Password Credentials (ROPC) grant flow.

    Clients can obtain a token set by posting a username and password as form data.
    The response includes `access_token`, `id_token`, `refresh_token`, and related metadata.

    The `access_token` must be included in the `Authorization` header for subsequent
    API requests, e.g.:
        Authorization: Bearer <access_token>

    On the OpenAPI dashboard, you can use the *Authorize* button at the top.

    Args:
        body (BodyGetTokenAuthTokenPost):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | OIDCToken]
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
    client: AuthenticatedClient | Client,
    body: BodyGetTokenAuthTokenPost,
) -> HTTPExceptionModel | HTTPValidationError | OIDCToken | None:
    """Get an OIDC token response

     Implements the OpenID Connect (OIDC) Resource Owner Password Credentials (ROPC) grant flow.

    Clients can obtain a token set by posting a username and password as form data.
    The response includes `access_token`, `id_token`, `refresh_token`, and related metadata.

    The `access_token` must be included in the `Authorization` header for subsequent
    API requests, e.g.:
        Authorization: Bearer <access_token>

    On the OpenAPI dashboard, you can use the *Authorize* button at the top.

    Args:
        body (BodyGetTokenAuthTokenPost):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | OIDCToken
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: BodyGetTokenAuthTokenPost,
) -> Response[HTTPExceptionModel | HTTPValidationError | OIDCToken]:
    """Get an OIDC token response

     Implements the OpenID Connect (OIDC) Resource Owner Password Credentials (ROPC) grant flow.

    Clients can obtain a token set by posting a username and password as form data.
    The response includes `access_token`, `id_token`, `refresh_token`, and related metadata.

    The `access_token` must be included in the `Authorization` header for subsequent
    API requests, e.g.:
        Authorization: Bearer <access_token>

    On the OpenAPI dashboard, you can use the *Authorize* button at the top.

    Args:
        body (BodyGetTokenAuthTokenPost):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | OIDCToken]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: BodyGetTokenAuthTokenPost,
) -> HTTPExceptionModel | HTTPValidationError | OIDCToken | None:
    """Get an OIDC token response

     Implements the OpenID Connect (OIDC) Resource Owner Password Credentials (ROPC) grant flow.

    Clients can obtain a token set by posting a username and password as form data.
    The response includes `access_token`, `id_token`, `refresh_token`, and related metadata.

    The `access_token` must be included in the `Authorization` header for subsequent
    API requests, e.g.:
        Authorization: Bearer <access_token>

    On the OpenAPI dashboard, you can use the *Authorize* button at the top.

    Args:
        body (BodyGetTokenAuthTokenPost):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | OIDCToken
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
