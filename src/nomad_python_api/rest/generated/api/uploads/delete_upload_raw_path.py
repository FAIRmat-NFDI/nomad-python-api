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
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(upload_token, Unset):
        headers["Upload-Token"] = upload_token

    params: dict[str, Any] = {}

    params["trigger_processing"] = trigger_processing

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/uploads/{upload_id}/raw/{path}".format(
            upload_id=quote(str(upload_id), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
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
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Delete the raw file or folder located at the specified path in the specified upload.

     Delete file or folder located at the specified path in the specified upload. The upload
    must not be published. This also automatically triggers a reprocessing of the upload.
    Choosing the empty string as `path` deletes all files.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        trigger_processing (bool | Unset): If set to true (default), reprocesses the upload after
            deleting the file/folder. Default: True.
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
        trigger_processing=trigger_processing,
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
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Delete the raw file or folder located at the specified path in the specified upload.

     Delete file or folder located at the specified path in the specified upload. The upload
    must not be published. This also automatically triggers a reprocessing of the upload.
    Choosing the empty string as `path` deletes all files.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        trigger_processing (bool | Unset): If set to true (default), reprocesses the upload after
            deleting the file/folder. Default: True.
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
        trigger_processing=trigger_processing,
        upload_token=upload_token,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Delete the raw file or folder located at the specified path in the specified upload.

     Delete file or folder located at the specified path in the specified upload. The upload
    must not be published. This also automatically triggers a reprocessing of the upload.
    Choosing the empty string as `path` deletes all files.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        trigger_processing (bool | Unset): If set to true (default), reprocesses the upload after
            deleting the file/folder. Default: True.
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
        trigger_processing=trigger_processing,
        upload_token=upload_token,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Delete the raw file or folder located at the specified path in the specified upload.

     Delete file or folder located at the specified path in the specified upload. The upload
    must not be published. This also automatically triggers a reprocessing of the upload.
    Choosing the empty string as `path` deletes all files.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        trigger_processing (bool | Unset): If set to true (default), reprocesses the upload after
            deleting the file/folder. Default: True.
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
            trigger_processing=trigger_processing,
            upload_token=upload_token,
        )
    ).parsed
