from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.tool_response_model import ToolResponseModel
from ...types import UNSET, Response, Unset


def _get_kwargs(
    name: str,
    *,
    upload_id: None | str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_upload_id: None | str | Unset
    if isinstance(upload_id, Unset):
        json_upload_id = UNSET
    else:
        json_upload_id = upload_id
    params["upload_id"] = json_upload_id

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/north/{name}".format(
            name=quote(str(name), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | ToolResponseModel | None:
    if response.status_code == 200:
        response_200 = ToolResponseModel.from_dict(response.json())

        return response_200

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
) -> Response[HTTPExceptionModel | HTTPValidationError | ToolResponseModel]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    name: str,
    *,
    client: AuthenticatedClient,
    upload_id: None | str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | ToolResponseModel]:
    """Get information for a specific tool.

    Args:
        name (str):
        upload_id (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | ToolResponseModel]
    """

    kwargs = _get_kwargs(
        name=name,
        upload_id=upload_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    name: str,
    *,
    client: AuthenticatedClient,
    upload_id: None | str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | ToolResponseModel | None:
    """Get information for a specific tool.

    Args:
        name (str):
        upload_id (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | ToolResponseModel
    """

    return sync_detailed(
        name=name,
        client=client,
        upload_id=upload_id,
    ).parsed


async def asyncio_detailed(
    name: str,
    *,
    client: AuthenticatedClient,
    upload_id: None | str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | ToolResponseModel]:
    """Get information for a specific tool.

    Args:
        name (str):
        upload_id (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | ToolResponseModel]
    """

    kwargs = _get_kwargs(
        name=name,
        upload_id=upload_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    name: str,
    *,
    client: AuthenticatedClient,
    upload_id: None | str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | ToolResponseModel | None:
    """Get information for a specific tool.

    Args:
        name (str):
        upload_id (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | ToolResponseModel
    """

    return (
        await asyncio_detailed(
            name=name,
            client=client,
            upload_id=upload_id,
        )
    ).parsed
