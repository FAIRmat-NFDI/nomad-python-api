from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.info_model import InfoModel
from ...types import Response


def _get_kwargs() -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/info",
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> InfoModel | None:
    if response.status_code == 200:
        response_200 = InfoModel.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[InfoModel]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
) -> Response[InfoModel]:
    """Get information about the nomad backend and its configuration

     Return information about the nomad backend and its configuration.

    The deployment information is computed on demand. The statistics are never
    collected here; they are read from the snapshot written by the Temporal
    server-stats workflow and are omitted if there is no snapshot yet.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[InfoModel]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
) -> InfoModel | None:
    """Get information about the nomad backend and its configuration

     Return information about the nomad backend and its configuration.

    The deployment information is computed on demand. The statistics are never
    collected here; they are read from the snapshot written by the Temporal
    server-stats workflow and are omitted if there is no snapshot yet.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        InfoModel
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
) -> Response[InfoModel]:
    """Get information about the nomad backend and its configuration

     Return information about the nomad backend and its configuration.

    The deployment information is computed on demand. The statistics are never
    collected here; they are read from the snapshot written by the Temporal
    server-stats workflow and are omitted if there is no snapshot yet.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[InfoModel]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
) -> InfoModel | None:
    """Get information about the nomad backend and its configuration

     Return information about the nomad backend and its configuration.

    The deployment information is computed on demand. The statistics are never
    collected here; they are read from the snapshot written by the Temporal
    server-stats workflow and are omitted if there is no snapshot yet.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        InfoModel
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
