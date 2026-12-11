from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.pat_creation_response import PATCreationResponse
from ...types import Response


def _get_kwargs(
    pat_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/auth/pats/{pat_id}/rotate".format(
            pat_id=quote(str(pat_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | PATCreationResponse | None:
    if response.status_code == 200:
        response_200 = PATCreationResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = HTTPExceptionModel.from_dict(response.json())

        return response_400

    if response.status_code == 404:
        response_404 = HTTPExceptionModel.from_dict(response.json())

        return response_404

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
    pat_id: str,
    *,
    client: AuthenticatedClient,
) -> Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]:
    """Rotate a personal access token

     Rotates an existing PAT.

    This revokes the old token and issues a new one,
    copying the original metadata and calculating
    a new expiration date based on the original token's lifespan.

    Raises:
        400 Bad Request: If the token is expired or revoked (i.e., not active).
        404 Not Found: If the target token does not exist.

    Args:
        pat_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]
    """

    kwargs = _get_kwargs(
        pat_id=pat_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    pat_id: str,
    *,
    client: AuthenticatedClient,
) -> HTTPExceptionModel | HTTPValidationError | PATCreationResponse | None:
    """Rotate a personal access token

     Rotates an existing PAT.

    This revokes the old token and issues a new one,
    copying the original metadata and calculating
    a new expiration date based on the original token's lifespan.

    Raises:
        400 Bad Request: If the token is expired or revoked (i.e., not active).
        404 Not Found: If the target token does not exist.

    Args:
        pat_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | PATCreationResponse
    """

    return sync_detailed(
        pat_id=pat_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    pat_id: str,
    *,
    client: AuthenticatedClient,
) -> Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]:
    """Rotate a personal access token

     Rotates an existing PAT.

    This revokes the old token and issues a new one,
    copying the original metadata and calculating
    a new expiration date based on the original token's lifespan.

    Raises:
        400 Bad Request: If the token is expired or revoked (i.e., not active).
        404 Not Found: If the target token does not exist.

    Args:
        pat_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | PATCreationResponse]
    """

    kwargs = _get_kwargs(
        pat_id=pat_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    pat_id: str,
    *,
    client: AuthenticatedClient,
) -> HTTPExceptionModel | HTTPValidationError | PATCreationResponse | None:
    """Rotate a personal access token

     Rotates an existing PAT.

    This revokes the old token and issues a new one,
    copying the original metadata and calculating
    a new expiration date based on the original token's lifespan.

    Raises:
        400 Bad Request: If the token is expired or revoked (i.e., not active).
        404 Not Found: If the target token does not exist.

    Args:
        pat_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | PATCreationResponse
    """

    return (
        await asyncio_detailed(
            pat_id=pat_id,
            client=client,
        )
    ).parsed
