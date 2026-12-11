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
    *,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_compress: bool | None | Unset
    if isinstance(compress, Unset):
        json_compress = UNSET
    else:
        json_compress = compress
    params["compress"] = json_compress

    json_glob_pattern: None | str | Unset
    if isinstance(glob_pattern, Unset):
        json_glob_pattern = UNSET
    else:
        json_glob_pattern = glob_pattern
    params["glob_pattern"] = json_glob_pattern

    json_re_pattern: None | str | Unset
    if isinstance(re_pattern, Unset):
        json_re_pattern = UNSET
    else:
        json_re_pattern = re_pattern
    params["re_pattern"] = json_re_pattern

    json_include_files: list[str] | None | Unset
    if isinstance(include_files, Unset):
        json_include_files = UNSET
    elif isinstance(include_files, list):
        json_include_files = include_files

    else:
        json_include_files = include_files
    params["include_files"] = json_include_files

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/entries/{entry_id}/raw".format(
            entry_id=quote(str(entry_id), safe=""),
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
    *,
    client: AuthenticatedClient,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Get the raw data of an entry by its id

     Streams a .zip file with the raw files from the requested entry.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve raw data from.
        compress (bool | None | Unset): By default the returned zip file is not compressed. This
            allows to enable compression.
            Compression will reduce the rate at which data is provided, often below
            the rate of the compression. Therefore, compression is only sensible if the
            network connection is limited. Default: False.
        glob_pattern (None | str | Unset): An optional *glob* (or unix style path) pattern that is
            used to filter the
            returned files. Only files matching the pattern are returned. The pattern is only
            applied to the end of the full path. Internally
            [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used.
        re_pattern (None | str | Unset): An optional regexp that is used to filter the returned
            files. Only files matching
            the pattern are returned. The pattern is applied in search mode to the full
            path of the files. With `$` and `^` you can control if you want to match the
            whole path.

            A re pattern will replace a given glob pattern.
        include_files (list[str] | None | Unset): Optional list of file names. Only files with
            these names are included in the
            results. This will overwrite any given glob or re pattern.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        compress=compress,
        glob_pattern=glob_pattern,
        re_pattern=re_pattern,
        include_files=include_files,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Get the raw data of an entry by its id

     Streams a .zip file with the raw files from the requested entry.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve raw data from.
        compress (bool | None | Unset): By default the returned zip file is not compressed. This
            allows to enable compression.
            Compression will reduce the rate at which data is provided, often below
            the rate of the compression. Therefore, compression is only sensible if the
            network connection is limited. Default: False.
        glob_pattern (None | str | Unset): An optional *glob* (or unix style path) pattern that is
            used to filter the
            returned files. Only files matching the pattern are returned. The pattern is only
            applied to the end of the full path. Internally
            [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used.
        re_pattern (None | str | Unset): An optional regexp that is used to filter the returned
            files. Only files matching
            the pattern are returned. The pattern is applied in search mode to the full
            path of the files. With `$` and `^` you can control if you want to match the
            whole path.

            A re pattern will replace a given glob pattern.
        include_files (list[str] | None | Unset): Optional list of file names. Only files with
            these names are included in the
            results. This will overwrite any given glob or re pattern.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        entry_id=entry_id,
        client=client,
        compress=compress,
        glob_pattern=glob_pattern,
        re_pattern=re_pattern,
        include_files=include_files,
    ).parsed


async def asyncio_detailed(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Get the raw data of an entry by its id

     Streams a .zip file with the raw files from the requested entry.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve raw data from.
        compress (bool | None | Unset): By default the returned zip file is not compressed. This
            allows to enable compression.
            Compression will reduce the rate at which data is provided, often below
            the rate of the compression. Therefore, compression is only sensible if the
            network connection is limited. Default: False.
        glob_pattern (None | str | Unset): An optional *glob* (or unix style path) pattern that is
            used to filter the
            returned files. Only files matching the pattern are returned. The pattern is only
            applied to the end of the full path. Internally
            [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used.
        re_pattern (None | str | Unset): An optional regexp that is used to filter the returned
            files. Only files matching
            the pattern are returned. The pattern is applied in search mode to the full
            path of the files. With `$` and `^` you can control if you want to match the
            whole path.

            A re pattern will replace a given glob pattern.
        include_files (list[str] | None | Unset): Optional list of file names. Only files with
            these names are included in the
            results. This will overwrite any given glob or re pattern.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        compress=compress,
        glob_pattern=glob_pattern,
        re_pattern=re_pattern,
        include_files=include_files,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Get the raw data of an entry by its id

     Streams a .zip file with the raw files from the requested entry.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve raw data from.
        compress (bool | None | Unset): By default the returned zip file is not compressed. This
            allows to enable compression.
            Compression will reduce the rate at which data is provided, often below
            the rate of the compression. Therefore, compression is only sensible if the
            network connection is limited. Default: False.
        glob_pattern (None | str | Unset): An optional *glob* (or unix style path) pattern that is
            used to filter the
            returned files. Only files matching the pattern are returned. The pattern is only
            applied to the end of the full path. Internally
            [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used.
        re_pattern (None | str | Unset): An optional regexp that is used to filter the returned
            files. Only files matching
            the pattern are returned. The pattern is applied in search mode to the full
            path of the files. With `$` and `^` you can control if you want to match the
            whole path.

            A re pattern will replace a given glob pattern.
        include_files (list[str] | None | Unset): Optional list of file names. Only files with
            these names are included in the
            results. This will overwrite any given glob or re pattern.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            entry_id=entry_id,
            client=client,
            compress=compress,
            glob_pattern=glob_pattern,
            re_pattern=re_pattern,
            include_files=include_files,
        )
    ).parsed
