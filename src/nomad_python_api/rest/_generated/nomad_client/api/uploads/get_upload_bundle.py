from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.upload_transfer_format import (
    UploadTransferFormat,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    upload_id: str,
    *,
    format_: UploadTransferFormat | Unset = UNSET,
    include_raw_files: bool | None | Unset = True,
    include_archive_files: bool | None | Unset = True,
    include_datasets: bool | None | Unset = True,
    include_schemas: bool | None | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_format_: str | Unset = UNSET
    if not isinstance(format_, Unset):
        json_format_ = format_

    params["format"] = json_format_

    json_include_raw_files: bool | None | Unset
    if isinstance(include_raw_files, Unset):
        json_include_raw_files = UNSET
    else:
        json_include_raw_files = include_raw_files
    params["include_raw_files"] = json_include_raw_files

    json_include_archive_files: bool | None | Unset
    if isinstance(include_archive_files, Unset):
        json_include_archive_files = UNSET
    else:
        json_include_archive_files = include_archive_files
    params["include_archive_files"] = json_include_archive_files

    json_include_datasets: bool | None | Unset
    if isinstance(include_datasets, Unset):
        json_include_datasets = UNSET
    else:
        json_include_datasets = include_datasets
    params["include_datasets"] = json_include_datasets

    json_include_schemas: bool | None | Unset
    if isinstance(include_schemas, Unset):
        json_include_schemas = UNSET
    else:
        json_include_schemas = include_schemas
    params["include_schemas"] = json_include_schemas

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/uploads/{upload_id}/bundle".format(
            upload_id=quote(str(upload_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = cast(Any, None)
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
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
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
    format_: UploadTransferFormat | Unset = UNSET,
    include_raw_files: bool | None | Unset = True,
    include_archive_files: bool | None | Unset = True,
    include_datasets: bool | None | Unset = True,
    include_schemas: bool | None | Unset = False,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Gets an *upload bundle* for the specified upload.

     Get an *upload bundle* for the specified upload. An upload bundle is a file bundle which
    can be used to export and import uploads between different NOMAD deployments.

    Args:
        upload_id (str): The unique id of the upload.
        format_ (UploadTransferFormat | Unset):
        include_raw_files (bool | None | Unset): If raw files should be included in the bundle.
            Default: True.
        include_archive_files (bool | None | Unset): If archive files (i.e. parsed entries data)
            should be included in the bundle. Default: True.
        include_datasets (bool | None | Unset): If dataset references should be included in the
            bundle. Default: True.
        include_schemas (bool | None | Unset): If schemas should be included in the bundle.
            Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        format_=format_,
        include_raw_files=include_raw_files,
        include_archive_files=include_archive_files,
        include_datasets=include_datasets,
        include_schemas=include_schemas,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    format_: UploadTransferFormat | Unset = UNSET,
    include_raw_files: bool | None | Unset = True,
    include_archive_files: bool | None | Unset = True,
    include_datasets: bool | None | Unset = True,
    include_schemas: bool | None | Unset = False,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Gets an *upload bundle* for the specified upload.

     Get an *upload bundle* for the specified upload. An upload bundle is a file bundle which
    can be used to export and import uploads between different NOMAD deployments.

    Args:
        upload_id (str): The unique id of the upload.
        format_ (UploadTransferFormat | Unset):
        include_raw_files (bool | None | Unset): If raw files should be included in the bundle.
            Default: True.
        include_archive_files (bool | None | Unset): If archive files (i.e. parsed entries data)
            should be included in the bundle. Default: True.
        include_datasets (bool | None | Unset): If dataset references should be included in the
            bundle. Default: True.
        include_schemas (bool | None | Unset): If schemas should be included in the bundle.
            Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        upload_id=upload_id,
        client=client,
        format_=format_,
        include_raw_files=include_raw_files,
        include_archive_files=include_archive_files,
        include_datasets=include_datasets,
        include_schemas=include_schemas,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    format_: UploadTransferFormat | Unset = UNSET,
    include_raw_files: bool | None | Unset = True,
    include_archive_files: bool | None | Unset = True,
    include_datasets: bool | None | Unset = True,
    include_schemas: bool | None | Unset = False,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Gets an *upload bundle* for the specified upload.

     Get an *upload bundle* for the specified upload. An upload bundle is a file bundle which
    can be used to export and import uploads between different NOMAD deployments.

    Args:
        upload_id (str): The unique id of the upload.
        format_ (UploadTransferFormat | Unset):
        include_raw_files (bool | None | Unset): If raw files should be included in the bundle.
            Default: True.
        include_archive_files (bool | None | Unset): If archive files (i.e. parsed entries data)
            should be included in the bundle. Default: True.
        include_datasets (bool | None | Unset): If dataset references should be included in the
            bundle. Default: True.
        include_schemas (bool | None | Unset): If schemas should be included in the bundle.
            Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        format_=format_,
        include_raw_files=include_raw_files,
        include_archive_files=include_archive_files,
        include_datasets=include_datasets,
        include_schemas=include_schemas,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    format_: UploadTransferFormat | Unset = UNSET,
    include_raw_files: bool | None | Unset = True,
    include_archive_files: bool | None | Unset = True,
    include_datasets: bool | None | Unset = True,
    include_schemas: bool | None | Unset = False,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Gets an *upload bundle* for the specified upload.

     Get an *upload bundle* for the specified upload. An upload bundle is a file bundle which
    can be used to export and import uploads between different NOMAD deployments.

    Args:
        upload_id (str): The unique id of the upload.
        format_ (UploadTransferFormat | Unset):
        include_raw_files (bool | None | Unset): If raw files should be included in the bundle.
            Default: True.
        include_archive_files (bool | None | Unset): If archive files (i.e. parsed entries data)
            should be included in the bundle. Default: True.
        include_datasets (bool | None | Unset): If dataset references should be included in the
            bundle. Default: True.
        include_schemas (bool | None | Unset): If schemas should be included in the bundle.
            Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            client=client,
            format_=format_,
            include_raw_files=include_raw_files,
            include_archive_files=include_archive_files,
            include_datasets=include_datasets,
            include_schemas=include_schemas,
        )
    ).parsed
