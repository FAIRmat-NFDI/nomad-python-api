from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_suggestions_response_get_suggestions_suggestions_post import (
    GetSuggestionsResponseGetSuggestionsSuggestionsPost,
)
from ...models.http_validation_error import HTTPValidationError
from ...models.suggestions_request import SuggestionsRequest
from ...types import Response


def _get_kwargs(
    *,
    body: SuggestionsRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/suggestions",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = GetSuggestionsResponseGetSuggestionsSuggestionsPost.from_dict(
            response.json()
        )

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
) -> Response[
    GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: SuggestionsRequest,
) -> Response[
    GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError
]:
    """Get a list of suggestions for the given quantity names and input.

    Args:
        body (SuggestionsRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError]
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
    body: SuggestionsRequest,
) -> GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError | None:
    """Get a list of suggestions for the given quantity names and input.

    Args:
        body (SuggestionsRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: SuggestionsRequest,
) -> Response[
    GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError
]:
    """Get a list of suggestions for the given quantity names and input.

    Args:
        body (SuggestionsRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: SuggestionsRequest,
) -> GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError | None:
    """Get a list of suggestions for the given quantity names and input.

    Args:
        body (SuggestionsRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSuggestionsResponseGetSuggestionsSuggestionsPost | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
