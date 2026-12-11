from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_validation_error import HTTPValidationError
from ...models.ownership_transfer_action_response import OwnershipTransferActionResponse
from ...models.ownership_transfer_respond_request import OwnershipTransferRespondRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    transfer_id: str,
    *,
    body: OwnershipTransferRespondRequest,
    resource_type: str | Unset = "upload",
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    params["resource_type"] = resource_type

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/ownership-transfers/{transfer_id}/respond".format(
            transfer_id=quote(str(transfer_id), safe=""),
        ),
        "params": params,
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPValidationError | OwnershipTransferActionResponse | None:
    if response.status_code == 200:
        response_200 = OwnershipTransferActionResponse.from_dict(response.json())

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
) -> Response[HTTPValidationError | OwnershipTransferActionResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    transfer_id: str,
    *,
    client: AuthenticatedClient,
    body: OwnershipTransferRespondRequest,
    resource_type: str | Unset = "upload",
) -> Response[HTTPValidationError | OwnershipTransferActionResponse]:
    """Accept or refuse a pending transfer by transfer id.

    Args:
        transfer_id (str): Transfer id.
        resource_type (str | Unset): Transfer resource type. Default: 'upload'.
        body (OwnershipTransferRespondRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | OwnershipTransferActionResponse]
    """

    kwargs = _get_kwargs(
        transfer_id=transfer_id,
        body=body,
        resource_type=resource_type,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    transfer_id: str,
    *,
    client: AuthenticatedClient,
    body: OwnershipTransferRespondRequest,
    resource_type: str | Unset = "upload",
) -> HTTPValidationError | OwnershipTransferActionResponse | None:
    """Accept or refuse a pending transfer by transfer id.

    Args:
        transfer_id (str): Transfer id.
        resource_type (str | Unset): Transfer resource type. Default: 'upload'.
        body (OwnershipTransferRespondRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | OwnershipTransferActionResponse
    """

    return sync_detailed(
        transfer_id=transfer_id,
        client=client,
        body=body,
        resource_type=resource_type,
    ).parsed


async def asyncio_detailed(
    transfer_id: str,
    *,
    client: AuthenticatedClient,
    body: OwnershipTransferRespondRequest,
    resource_type: str | Unset = "upload",
) -> Response[HTTPValidationError | OwnershipTransferActionResponse]:
    """Accept or refuse a pending transfer by transfer id.

    Args:
        transfer_id (str): Transfer id.
        resource_type (str | Unset): Transfer resource type. Default: 'upload'.
        body (OwnershipTransferRespondRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | OwnershipTransferActionResponse]
    """

    kwargs = _get_kwargs(
        transfer_id=transfer_id,
        body=body,
        resource_type=resource_type,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    transfer_id: str,
    *,
    client: AuthenticatedClient,
    body: OwnershipTransferRespondRequest,
    resource_type: str | Unset = "upload",
) -> HTTPValidationError | OwnershipTransferActionResponse | None:
    """Accept or refuse a pending transfer by transfer id.

    Args:
        transfer_id (str): Transfer id.
        resource_type (str | Unset): Transfer resource type. Default: 'upload'.
        body (OwnershipTransferRespondRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | OwnershipTransferActionResponse
    """

    return (
        await asyncio_detailed(
            transfer_id=transfer_id,
            client=client,
            body=body,
            resource_type=resource_type,
        )
    ).parsed
