from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_validation_error import HTTPValidationError
from ...models.list_ownership_transfers_direction_type_0 import (
    ListOwnershipTransfersDirectionType0,
)
from ...models.ownership_transfer_response import OwnershipTransferResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    direction: ListOwnershipTransfersDirectionType0 | None | Unset = "all",
    resource_type: str | Unset = "upload",
    resource_id: None | str | Unset = UNSET,
    state: None | str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_direction: None | str | Unset
    if isinstance(direction, Unset):
        json_direction = UNSET
    elif isinstance(direction, str):
        json_direction = direction
    else:
        json_direction = direction
    params["direction"] = json_direction

    params["resource_type"] = resource_type

    json_resource_id: None | str | Unset
    if isinstance(resource_id, Unset):
        json_resource_id = UNSET
    else:
        json_resource_id = resource_id
    params["resource_id"] = json_resource_id

    json_state: None | str | Unset
    if isinstance(state, Unset):
        json_state = UNSET
    else:
        json_state = state
    params["state"] = json_state

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/ownership-transfers",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPValidationError | OwnershipTransferResponse | None:
    if response.status_code == 200:
        response_200 = OwnershipTransferResponse.from_dict(response.json())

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
) -> Response[HTTPValidationError | OwnershipTransferResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    direction: ListOwnershipTransfersDirectionType0 | None | Unset = "all",
    resource_type: str | Unset = "upload",
    resource_id: None | str | Unset = UNSET,
    state: None | str | Unset = UNSET,
) -> Response[HTTPValidationError | OwnershipTransferResponse]:
    """List transfer resources for the current user.

    Args:
        direction (ListOwnershipTransfersDirectionType0 | None | Unset): Optional transfer
            direction filter. Default: 'all'.
        resource_type (str | Unset): Transfer resource type. Default: 'upload'.
        resource_id (None | str | Unset): Optional transfer resource id filter.
        state (None | str | Unset): Optional transfer state filter.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | OwnershipTransferResponse]
    """

    kwargs = _get_kwargs(
        direction=direction,
        resource_type=resource_type,
        resource_id=resource_id,
        state=state,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    direction: ListOwnershipTransfersDirectionType0 | None | Unset = "all",
    resource_type: str | Unset = "upload",
    resource_id: None | str | Unset = UNSET,
    state: None | str | Unset = UNSET,
) -> HTTPValidationError | OwnershipTransferResponse | None:
    """List transfer resources for the current user.

    Args:
        direction (ListOwnershipTransfersDirectionType0 | None | Unset): Optional transfer
            direction filter. Default: 'all'.
        resource_type (str | Unset): Transfer resource type. Default: 'upload'.
        resource_id (None | str | Unset): Optional transfer resource id filter.
        state (None | str | Unset): Optional transfer state filter.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | OwnershipTransferResponse
    """

    return sync_detailed(
        client=client,
        direction=direction,
        resource_type=resource_type,
        resource_id=resource_id,
        state=state,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    direction: ListOwnershipTransfersDirectionType0 | None | Unset = "all",
    resource_type: str | Unset = "upload",
    resource_id: None | str | Unset = UNSET,
    state: None | str | Unset = UNSET,
) -> Response[HTTPValidationError | OwnershipTransferResponse]:
    """List transfer resources for the current user.

    Args:
        direction (ListOwnershipTransfersDirectionType0 | None | Unset): Optional transfer
            direction filter. Default: 'all'.
        resource_type (str | Unset): Transfer resource type. Default: 'upload'.
        resource_id (None | str | Unset): Optional transfer resource id filter.
        state (None | str | Unset): Optional transfer state filter.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | OwnershipTransferResponse]
    """

    kwargs = _get_kwargs(
        direction=direction,
        resource_type=resource_type,
        resource_id=resource_id,
        state=state,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    direction: ListOwnershipTransfersDirectionType0 | None | Unset = "all",
    resource_type: str | Unset = "upload",
    resource_id: None | str | Unset = UNSET,
    state: None | str | Unset = UNSET,
) -> HTTPValidationError | OwnershipTransferResponse | None:
    """List transfer resources for the current user.

    Args:
        direction (ListOwnershipTransfersDirectionType0 | None | Unset): Optional transfer
            direction filter. Default: 'all'.
        resource_type (str | Unset): Transfer resource type. Default: 'upload'.
        resource_id (None | str | Unset): Optional transfer resource id filter.
        state (None | str | Unset): Optional transfer state filter.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | OwnershipTransferResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            direction=direction,
            resource_type=resource_type,
            resource_id=resource_id,
            state=state,
        )
    ).parsed
