from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_validation_error import HTTPValidationError
from ...types import Response


def _get_kwargs(
    *,
    body: Any,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/graph/query",
    }

    _kwargs["json"] = body

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = response.json()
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
    body: Any,
) -> Response[Any | HTTPValidationError]:
    """Query the database with a graph style API.

     Use a GraphQL style query to query the database and fetch the desired data.
        The query is a JSON object that describes the data to be fetched, similar to a GraphQL query.
        This allows for flexible queries, including nested data structures, and avoids over-/under-
    fetching.
        One can compose complex queries (navigating from one node to another in the graph) and retrieve
    data in a single request.
        Please refer to the documentation for more details on how to structure the query.

    Args:
        body (Any):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPValidationError]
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
    body: Any,
) -> Any | HTTPValidationError | None:
    """Query the database with a graph style API.

     Use a GraphQL style query to query the database and fetch the desired data.
        The query is a JSON object that describes the data to be fetched, similar to a GraphQL query.
        This allows for flexible queries, including nested data structures, and avoids over-/under-
    fetching.
        One can compose complex queries (navigating from one node to another in the graph) and retrieve
    data in a single request.
        Please refer to the documentation for more details on how to structure the query.

    Args:
        body (Any):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPValidationError
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: Any,
) -> Response[Any | HTTPValidationError]:
    """Query the database with a graph style API.

     Use a GraphQL style query to query the database and fetch the desired data.
        The query is a JSON object that describes the data to be fetched, similar to a GraphQL query.
        This allows for flexible queries, including nested data structures, and avoids over-/under-
    fetching.
        One can compose complex queries (navigating from one node to another in the graph) and retrieve
    data in a single request.
        Please refer to the documentation for more details on how to structure the query.

    Args:
        body (Any):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: Any,
) -> Any | HTTPValidationError | None:
    """Query the database with a graph style API.

     Use a GraphQL style query to query the database and fetch the desired data.
        The query is a JSON object that describes the data to be fetched, similar to a GraphQL query.
        This allows for flexible queries, including nested data structures, and avoids over-/under-
    fetching.
        One can compose complex queries (navigating from one node to another in the graph) and retrieve
    data in a single request.
        Please refer to the documentation for more details on how to structure the query.

    Args:
        body (Any):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
