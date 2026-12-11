from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    entry_id: str,
    path: str,
    *,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | None | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_offset: int | None | Unset
    if isinstance(offset, Unset):
        json_offset = UNSET
    else:
        json_offset = offset
    params["offset"] = json_offset

    json_length: int | None | Unset
    if isinstance(length, Unset):
        json_length = UNSET
    else:
        json_length = length
    params["length"] = json_length

    json_decompress: bool | None | Unset
    if isinstance(decompress, Unset):
        json_decompress = UNSET
    else:
        json_decompress = decompress
    params["decompress"] = json_decompress

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/entries/{entry_id}/raw/{path}".format(
            entry_id=quote(str(entry_id), safe=""),
            path=quote(str(path), safe=""),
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
    entry_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | None | Unset = False,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Get the raw data of an entry by its id

     Streams the contents of an individual file from the requested entry.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve raw data from.
        path (str): A relative path to a file based on the directory of the entry's mainfile.
        offset (int | None | Unset): Integer offset that marks the start of the contents to
            retrieve. Default
            is the start of the file. Default: 0.
        length (int | None | Unset): The amounts of contents in bytes to stream. By default, the
            remainder of
            the file is streamed. Default: -1.
        decompress (bool | None | Unset): Attempt to decompress the contents, if the file is .gz
            or .xz. Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        path=path,
        offset=offset,
        length=length,
        decompress=decompress,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    entry_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | None | Unset = False,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Get the raw data of an entry by its id

     Streams the contents of an individual file from the requested entry.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve raw data from.
        path (str): A relative path to a file based on the directory of the entry's mainfile.
        offset (int | None | Unset): Integer offset that marks the start of the contents to
            retrieve. Default
            is the start of the file. Default: 0.
        length (int | None | Unset): The amounts of contents in bytes to stream. By default, the
            remainder of
            the file is streamed. Default: -1.
        decompress (bool | None | Unset): Attempt to decompress the contents, if the file is .gz
            or .xz. Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        entry_id=entry_id,
        path=path,
        client=client,
        offset=offset,
        length=length,
        decompress=decompress,
    ).parsed


async def asyncio_detailed(
    entry_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | None | Unset = False,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Get the raw data of an entry by its id

     Streams the contents of an individual file from the requested entry.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve raw data from.
        path (str): A relative path to a file based on the directory of the entry's mainfile.
        offset (int | None | Unset): Integer offset that marks the start of the contents to
            retrieve. Default
            is the start of the file. Default: 0.
        length (int | None | Unset): The amounts of contents in bytes to stream. By default, the
            remainder of
            the file is streamed. Default: -1.
        decompress (bool | None | Unset): Attempt to decompress the contents, if the file is .gz
            or .xz. Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        path=path,
        offset=offset,
        length=length,
        decompress=decompress,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    entry_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | None | Unset = False,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Get the raw data of an entry by its id

     Streams the contents of an individual file from the requested entry.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve raw data from.
        path (str): A relative path to a file based on the directory of the entry's mainfile.
        offset (int | None | Unset): Integer offset that marks the start of the contents to
            retrieve. Default
            is the start of the file. Default: 0.
        length (int | None | Unset): The amounts of contents in bytes to stream. By default, the
            remainder of
            the file is streamed. Default: -1.
        decompress (bool | None | Unset): Attempt to decompress the contents, if the file is .gz
            or .xz. Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            entry_id=entry_id,
            path=path,
            client=client,
            offset=offset,
            length=length,
            decompress=decompress,
        )
    ).parsed
