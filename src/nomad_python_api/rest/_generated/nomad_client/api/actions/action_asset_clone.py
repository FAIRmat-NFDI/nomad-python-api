from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.action_asset_clone_request import ActionAssetCloneRequest
from ...models.action_asset_upload_result import ActionAssetUploadResult
from ...models.http_validation_error import HTTPValidationError
from ...types import Response


def _get_kwargs(
    filename: str,
    *,
    body: ActionAssetCloneRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/actions/assets/{filename}/clone".format(
            filename=quote(str(filename), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ActionAssetUploadResult | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = ActionAssetUploadResult.from_dict(response.json())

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
) -> Response[ActionAssetUploadResult | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    filename: str,
    *,
    client: AuthenticatedClient,
    body: ActionAssetCloneRequest,
) -> Response[ActionAssetUploadResult | HTTPValidationError]:
    """Clone an action asset into a new staged asset

    Args:
        filename (str):
        body (ActionAssetCloneRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ActionAssetUploadResult | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        filename=filename,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    filename: str,
    *,
    client: AuthenticatedClient,
    body: ActionAssetCloneRequest,
) -> ActionAssetUploadResult | HTTPValidationError | None:
    """Clone an action asset into a new staged asset

    Args:
        filename (str):
        body (ActionAssetCloneRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ActionAssetUploadResult | HTTPValidationError
    """

    return sync_detailed(
        filename=filename,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    filename: str,
    *,
    client: AuthenticatedClient,
    body: ActionAssetCloneRequest,
) -> Response[ActionAssetUploadResult | HTTPValidationError]:
    """Clone an action asset into a new staged asset

    Args:
        filename (str):
        body (ActionAssetCloneRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ActionAssetUploadResult | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        filename=filename,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    filename: str,
    *,
    client: AuthenticatedClient,
    body: ActionAssetCloneRequest,
) -> ActionAssetUploadResult | HTTPValidationError | None:
    """Clone an action asset into a new staged asset

    Args:
        filename (str):
        body (ActionAssetCloneRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ActionAssetUploadResult | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            filename=filename,
            client=client,
            body=body,
        )
    ).parsed
