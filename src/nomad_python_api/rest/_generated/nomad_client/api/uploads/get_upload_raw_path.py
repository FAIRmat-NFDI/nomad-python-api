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
    upload_id: str,
    path: str,
    *,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | Unset = False,
    ignore_mime_type: bool | Unset = False,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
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

    params["decompress"] = decompress

    params["ignore_mime_type"] = ignore_mime_type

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
        "url": "/uploads/{upload_id}/raw/{path}".format(
            upload_id=quote(str(upload_id), safe=""),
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
    path: str,
    *,
    client: AuthenticatedClient,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | Unset = False,
    ignore_mime_type: bool | Unset = False,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Download the raw file or folder located at the specified path in the specified upload.

     For the upload specified by `upload_id`, gets the raw file or directory content located
    at the given `path`. The data is zipped if `compress = true`.

    It is possible to download both individual files and directories, but directories can
    only be downloaded if `compress = true`. When downloading a directory, it is also
    possible to specify `re_pattern`, `glob_pattern` or `include_files` to filter the files
    based on the file names.

    When downloading a file, you can specify `decompress` to attempt to decompress the data
    if the file is compressed before streaming it. You can also specify `offset` and `length`
    to download only a segment of the file (*Note:* `offset` and `length` does not work if
    `compress` is set to true).

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        offset (int | None | Unset): When dowloading individual files with `compress = false`,
            this can be
            used to seek to a specified position within the file in question. Default
            is 0, i.e. the start of the file. Default: 0.
        length (int | None | Unset): When dowloading individual files with `compress = false`,
            this can be
            used to specify the number of bytes to read. By default, the value is -1,
            which means that the remainder of the file is streamed. Default: -1.
        decompress (bool | Unset): Set if compressed files should be decompressed before streaming
            the
            content (that is: if there are compressed files *within* the raw files).
            Note, only some compression formats are supported. Default: False.
        ignore_mime_type (bool | Unset): Sets the mime type specified in the response headers to
            `application/octet-stream`
            instead of the actual mime type. Default: False.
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
        upload_id=upload_id,
        path=path,
        offset=offset,
        length=length,
        decompress=decompress,
        ignore_mime_type=ignore_mime_type,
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
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | Unset = False,
    ignore_mime_type: bool | Unset = False,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Download the raw file or folder located at the specified path in the specified upload.

     For the upload specified by `upload_id`, gets the raw file or directory content located
    at the given `path`. The data is zipped if `compress = true`.

    It is possible to download both individual files and directories, but directories can
    only be downloaded if `compress = true`. When downloading a directory, it is also
    possible to specify `re_pattern`, `glob_pattern` or `include_files` to filter the files
    based on the file names.

    When downloading a file, you can specify `decompress` to attempt to decompress the data
    if the file is compressed before streaming it. You can also specify `offset` and `length`
    to download only a segment of the file (*Note:* `offset` and `length` does not work if
    `compress` is set to true).

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        offset (int | None | Unset): When dowloading individual files with `compress = false`,
            this can be
            used to seek to a specified position within the file in question. Default
            is 0, i.e. the start of the file. Default: 0.
        length (int | None | Unset): When dowloading individual files with `compress = false`,
            this can be
            used to specify the number of bytes to read. By default, the value is -1,
            which means that the remainder of the file is streamed. Default: -1.
        decompress (bool | Unset): Set if compressed files should be decompressed before streaming
            the
            content (that is: if there are compressed files *within* the raw files).
            Note, only some compression formats are supported. Default: False.
        ignore_mime_type (bool | Unset): Sets the mime type specified in the response headers to
            `application/octet-stream`
            instead of the actual mime type. Default: False.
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
        upload_id=upload_id,
        path=path,
        client=client,
        offset=offset,
        length=length,
        decompress=decompress,
        ignore_mime_type=ignore_mime_type,
        compress=compress,
        glob_pattern=glob_pattern,
        re_pattern=re_pattern,
        include_files=include_files,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | Unset = False,
    ignore_mime_type: bool | Unset = False,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Download the raw file or folder located at the specified path in the specified upload.

     For the upload specified by `upload_id`, gets the raw file or directory content located
    at the given `path`. The data is zipped if `compress = true`.

    It is possible to download both individual files and directories, but directories can
    only be downloaded if `compress = true`. When downloading a directory, it is also
    possible to specify `re_pattern`, `glob_pattern` or `include_files` to filter the files
    based on the file names.

    When downloading a file, you can specify `decompress` to attempt to decompress the data
    if the file is compressed before streaming it. You can also specify `offset` and `length`
    to download only a segment of the file (*Note:* `offset` and `length` does not work if
    `compress` is set to true).

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        offset (int | None | Unset): When dowloading individual files with `compress = false`,
            this can be
            used to seek to a specified position within the file in question. Default
            is 0, i.e. the start of the file. Default: 0.
        length (int | None | Unset): When dowloading individual files with `compress = false`,
            this can be
            used to specify the number of bytes to read. By default, the value is -1,
            which means that the remainder of the file is streamed. Default: -1.
        decompress (bool | Unset): Set if compressed files should be decompressed before streaming
            the
            content (that is: if there are compressed files *within* the raw files).
            Note, only some compression formats are supported. Default: False.
        ignore_mime_type (bool | Unset): Sets the mime type specified in the response headers to
            `application/octet-stream`
            instead of the actual mime type. Default: False.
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
        upload_id=upload_id,
        path=path,
        offset=offset,
        length=length,
        decompress=decompress,
        ignore_mime_type=ignore_mime_type,
        compress=compress,
        glob_pattern=glob_pattern,
        re_pattern=re_pattern,
        include_files=include_files,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    offset: int | None | Unset = 0,
    length: int | None | Unset = -1,
    decompress: bool | Unset = False,
    ignore_mime_type: bool | Unset = False,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Download the raw file or folder located at the specified path in the specified upload.

     For the upload specified by `upload_id`, gets the raw file or directory content located
    at the given `path`. The data is zipped if `compress = true`.

    It is possible to download both individual files and directories, but directories can
    only be downloaded if `compress = true`. When downloading a directory, it is also
    possible to specify `re_pattern`, `glob_pattern` or `include_files` to filter the files
    based on the file names.

    When downloading a file, you can specify `decompress` to attempt to decompress the data
    if the file is compressed before streaming it. You can also specify `offset` and `length`
    to download only a segment of the file (*Note:* `offset` and `length` does not work if
    `compress` is set to true).

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        offset (int | None | Unset): When dowloading individual files with `compress = false`,
            this can be
            used to seek to a specified position within the file in question. Default
            is 0, i.e. the start of the file. Default: 0.
        length (int | None | Unset): When dowloading individual files with `compress = false`,
            this can be
            used to specify the number of bytes to read. By default, the value is -1,
            which means that the remainder of the file is streamed. Default: -1.
        decompress (bool | Unset): Set if compressed files should be decompressed before streaming
            the
            content (that is: if there are compressed files *within* the raw files).
            Note, only some compression formats are supported. Default: False.
        ignore_mime_type (bool | Unset): Sets the mime type specified in the response headers to
            `application/octet-stream`
            instead of the actual mime type. Default: False.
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
            upload_id=upload_id,
            path=path,
            client=client,
            offset=offset,
            length=length,
            decompress=decompress,
            ignore_mime_type=ignore_mime_type,
            compress=compress,
            glob_pattern=glob_pattern,
            re_pattern=re_pattern,
            include_files=include_files,
        )
    ).parsed
