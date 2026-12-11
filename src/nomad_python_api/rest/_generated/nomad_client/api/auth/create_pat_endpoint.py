from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.pat_create_request import PATCreateRequest
from ...models.pat_creation_response import PATCreationResponse
from ...types import Response


def _get_kwargs(
    *,
    body: PATCreateRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/auth/pats",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | PATCreationResponse | None:
    if response.status_code == 201:
        response_201 = PATCreationResponse.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = HTTPExceptionModel.from_dict(response.json())

        return response_400

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: PATCreateRequest,
) -> Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]:
    """Create a personal access token

     Creates a new PAT.

    **WARNING**: The `raw_token` field in the response is only visible once.

    Raises:
        400 Bad Request: If `expires_in_days` is invalid (e.g., negative).

    Args:
        body (PATCreateRequest): Payload for creating a new token.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]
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
    body: PATCreateRequest,
) -> HTTPExceptionModel | HTTPValidationError | PATCreationResponse | None:
    """Create a personal access token

     Creates a new PAT.

    **WARNING**: The `raw_token` field in the response is only visible once.

    Raises:
        400 Bad Request: If `expires_in_days` is invalid (e.g., negative).

    Args:
        body (PATCreateRequest): Payload for creating a new token.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | PATCreationResponse
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: PATCreateRequest,
) -> Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]:
    """Create a personal access token

     Creates a new PAT.

    **WARNING**: The `raw_token` field in the response is only visible once.

    Raises:
        400 Bad Request: If `expires_in_days` is invalid (e.g., negative).

    Args:
        body (PATCreateRequest): Payload for creating a new token.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: PATCreateRequest,
) -> HTTPExceptionModel | HTTPValidationError | PATCreationResponse | None:
    """Create a personal access token

     Creates a new PAT.

    **WARNING**: The `raw_token` field in the response is only visible once.

    Raises:
        400 Bad Request: If `expires_in_days` is invalid (e.g., negative).

    Args:
        body (PATCreateRequest): Payload for creating a new token.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | PATCreationResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
