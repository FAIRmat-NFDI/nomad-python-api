from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.entry_archive_response import EntryArchiveResponse
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    upload_id: str,
    mainfile: str,
    *,
    mainfile_key: None | str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_mainfile_key: None | str | Unset
    if isinstance(mainfile_key, Unset):
        json_mainfile_key = UNSET
    else:
        json_mainfile_key = mainfile_key
    params["mainfile_key"] = json_mainfile_key

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/uploads/{upload_id}/archive/mainfile/{mainfile}".format(
            upload_id=quote(str(upload_id), safe=""),
            mainfile=quote(str(mainfile), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = EntryArchiveResponse.from_dict(response.json())

        return response_200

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
) -> Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    upload_id: str,
    mainfile: str,
    *,
    client: AuthenticatedClient,
    mainfile_key: None | str | Unset = UNSET,
) -> Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]:
    """Get the full archive for the given upload and mainfile path.

     For the upload specified by `upload_id`, gets the full archive of a single entry that
    is identified by the given `mainfile`.

    Args:
        upload_id (str): The unique id of the upload.
        mainfile (str): The mainfile path within the upload's raw files.
        mainfile_key (None | str | Unset): The mainfile_key, for accessing child entries.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        mainfile=mainfile,
        mainfile_key=mainfile_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    upload_id: str,
    mainfile: str,
    *,
    client: AuthenticatedClient,
    mainfile_key: None | str | Unset = UNSET,
) -> EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError | None:
    """Get the full archive for the given upload and mainfile path.

     For the upload specified by `upload_id`, gets the full archive of a single entry that
    is identified by the given `mainfile`.

    Args:
        upload_id (str): The unique id of the upload.
        mainfile (str): The mainfile path within the upload's raw files.
        mainfile_key (None | str | Unset): The mainfile_key, for accessing child entries.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        upload_id=upload_id,
        mainfile=mainfile,
        client=client,
        mainfile_key=mainfile_key,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    mainfile: str,
    *,
    client: AuthenticatedClient,
    mainfile_key: None | str | Unset = UNSET,
) -> Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]:
    """Get the full archive for the given upload and mainfile path.

     For the upload specified by `upload_id`, gets the full archive of a single entry that
    is identified by the given `mainfile`.

    Args:
        upload_id (str): The unique id of the upload.
        mainfile (str): The mainfile path within the upload's raw files.
        mainfile_key (None | str | Unset): The mainfile_key, for accessing child entries.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        mainfile=mainfile,
        mainfile_key=mainfile_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    mainfile: str,
    *,
    client: AuthenticatedClient,
    mainfile_key: None | str | Unset = UNSET,
) -> EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError | None:
    """Get the full archive for the given upload and mainfile path.

     For the upload specified by `upload_id`, gets the full archive of a single entry that
    is identified by the given `mainfile`.

    Args:
        upload_id (str): The unique id of the upload.
        mainfile (str): The mainfile path within the upload's raw files.
        mainfile_key (None | str | Unset): The mainfile_key, for accessing child entries.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            mainfile=mainfile,
            client=client,
            mainfile_key=mainfile_key,
        )
    ).parsed
