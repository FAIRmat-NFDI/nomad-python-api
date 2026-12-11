from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.upload_proc_data_response import UploadProcDataResponse
from ...models.upload_transfer_request import UploadTransferRequest
from ...types import Response


def _get_kwargs(
    upload_id: str,
    *,
    body: UploadTransferRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/uploads/{upload_id}/action/transfer".format(
            upload_id=quote(str(upload_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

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
    *,
    client: AuthenticatedClient,
    body: UploadTransferRequest,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Transfer upload to another NOMAD deployment.

     Start a transfer of an upload to another NOMAD deployment.
    By default the transfer will target the central nomad deployment if no `target_deployment_url` is
    provided.
    `auth_token` is required to authenticate the transfer process in the target deploment (custom OASIS
    or central NOMAD).

    Args:
        upload_id (str): The unique id of the upload to transfer.
        body (UploadTransferRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    body: UploadTransferRequest,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Transfer upload to another NOMAD deployment.

     Start a transfer of an upload to another NOMAD deployment.
    By default the transfer will target the central nomad deployment if no `target_deployment_url` is
    provided.
    `auth_token` is required to authenticate the transfer process in the target deploment (custom OASIS
    or central NOMAD).

    Args:
        upload_id (str): The unique id of the upload to transfer.
        body (UploadTransferRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse
    """

    return sync_detailed(
        upload_id=upload_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    body: UploadTransferRequest,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Transfer upload to another NOMAD deployment.

     Start a transfer of an upload to another NOMAD deployment.
    By default the transfer will target the central nomad deployment if no `target_deployment_url` is
    provided.
    `auth_token` is required to authenticate the transfer process in the target deploment (custom OASIS
    or central NOMAD).

    Args:
        upload_id (str): The unique id of the upload to transfer.
        body (UploadTransferRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    body: UploadTransferRequest,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Transfer upload to another NOMAD deployment.

     Start a transfer of an upload to another NOMAD deployment.
    By default the transfer will target the central nomad deployment if no `target_deployment_url` is
    provided.
    `auth_token` is required to authenticate the transfer process in the target deploment (custom OASIS
    or central NOMAD).

    Args:
        upload_id (str): The unique id of the upload to transfer.
        body (UploadTransferRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            client=client,
            body=body,
        )
    ).parsed
