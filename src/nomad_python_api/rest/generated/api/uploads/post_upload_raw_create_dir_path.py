from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.upload_proc_data_response import UploadProcDataResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    upload_id: str,
    path: str,
    *,
    upload_token: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(upload_token, Unset):
        headers["Upload-Token"] = upload_token

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/uploads/{upload_id}/raw-create-dir/{path}".format(
            upload_id=quote(str(upload_id), safe=""),
            path=quote(str(path), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    if response.status_code == 200:
        response_200 = UploadProcDataResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = HTTPExceptionModel.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = HTTPExceptionModel.from_dict(response.json())

        return response_401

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
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Create a new empty directory with the specified path in the specified upload.

     Create a new empty directory in the specified upload. The `path` should be the full path
    to the new directory (i.e. ending with the name of the new directory). The api call returns
    immediately (no processing is necessary).

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        upload_token (str | Unset): HMAC-signed upload token.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        path=path,
        upload_token=upload_token,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Create a new empty directory with the specified path in the specified upload.

     Create a new empty directory in the specified upload. The `path` should be the full path
    to the new directory (i.e. ending with the name of the new directory). The api call returns
    immediately (no processing is necessary).

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        upload_token (str | Unset): HMAC-signed upload token.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse
    """

    return sync_detailed(
        upload_id=upload_id,
        path=path,
        client=client,
        upload_token=upload_token,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Create a new empty directory with the specified path in the specified upload.

     Create a new empty directory in the specified upload. The `path` should be the full path
    to the new directory (i.e. ending with the name of the new directory). The api call returns
    immediately (no processing is necessary).

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        upload_token (str | Unset): HMAC-signed upload token.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        path=path,
        upload_token=upload_token,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Create a new empty directory with the specified path in the specified upload.

     Create a new empty directory in the specified upload. The `path` should be the full path
    to the new directory (i.e. ending with the name of the new directory). The api call returns
    immediately (no processing is necessary).

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        upload_token (str | Unset): HMAC-signed upload token.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            path=path,
            client=client,
            upload_token=upload_token,
        )
    ).parsed
