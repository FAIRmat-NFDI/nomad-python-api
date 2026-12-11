from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.raw_dir_response import RawDirResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    upload_id: str,
    path: str,
    *,
    include_entry_info: bool | Unset = False,
    page_size: int | None | Unset = 10,
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["include_entry_info"] = include_entry_info

    json_page_size: int | None | Unset
    if isinstance(page_size, Unset):
        json_page_size = UNSET
    else:
        json_page_size = page_size
    params["page_size"] = json_page_size

    json_page_after_value: None | str | Unset
    if isinstance(page_after_value, Unset):
        json_page_after_value = UNSET
    else:
        json_page_after_value = page_after_value
    params["page_after_value"] = json_page_after_value

    json_page: int | None | Unset
    if isinstance(page, Unset):
        json_page = UNSET
    else:
        json_page = page
    params["page"] = json_page

    json_page_offset: int | None | Unset
    if isinstance(page_offset, Unset):
        json_page_offset = UNSET
    else:
        json_page_offset = page_offset
    params["page_offset"] = json_page_offset

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/uploads/{upload_id}/rawdir/{path}".format(
            upload_id=quote(str(upload_id), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | RawDirResponse | None:
    if response.status_code == 200:
        response_200 = RawDirResponse.from_dict(response.json())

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
) -> Response[HTTPExceptionModel | HTTPValidationError | RawDirResponse]:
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
    include_entry_info: bool | Unset = False,
    page_size: int | None | Unset = 10,
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | RawDirResponse]:
    """Get the metadata for the raw file or folder located at the specified path in the specified upload.

     For the upload specified by `upload_id`, gets the raw file or directory metadata
    located at the given `path`. The response will either contain a `file_metadata` or
    `directory_metadata` key. For files, basic data about the file is returned, such as its
    name and size. For directories, the response includes a list of elements
    (files and folders) in the directory. For directories, the result is paginated.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        include_entry_info (bool | Unset): If the fields `entry_id` and `parser_name` should be
            populated for all
            encountered mainfiles. Default: False.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        page_after_value (None | str | Unset): This attribute defines the position after which the
            page begins, and is used
            to navigate through the total list of results.

            When requesting the first page, no value should be provided for
            `page_after_value`. Each response will contain a value `next_page_after_value`,
            which can be used to obtain the next page (by setting `page_after_value` in
            your next request to this value).

            The field is encoded as a string, and the format of `page_after_value` and
            `next_page_after_value` depends on which API method is used.

            Some API functions additionally allows a simplified navigation, by specifying
            the page number in the key `page`. It is however always possible to use
            `page_after_value` and `next_page_after_value` to iterate through the results.
        page (int | None | Unset): The number of the page (1-based). When provided in a request,
            this attribute
            can be used instead of `page_after_value` to jump to a particular results page.

            **NOTE #1**: the option to request pages by submitting the `page` number is
            limited. There are api calls where this attribute cannot be used for indexing,
            or where it can only be used partially. **If you want to just iterate through
            all the results, always use the `page_after_value` and `next_page_after_value`!**

            **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used.
        page_offset (int | None | Unset): The number of skipped entries. When provided in a
            request, this attribute
            can be used instead of `page_after_value` to jump to a particular results page.

            **NOTE #1**: the option to request pages by submitting the `page_offset` number is
            limited. There are api calls where this attribute cannot be used for indexing,
            or where it can only be used partially. **If you want to just iterate through
            all the results, always use the `page_after_value` and `next_page_after_value`!**

            **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | RawDirResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        path=path,
        include_entry_info=include_entry_info,
        page_size=page_size,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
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
    include_entry_info: bool | Unset = False,
    page_size: int | None | Unset = 10,
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | RawDirResponse | None:
    """Get the metadata for the raw file or folder located at the specified path in the specified upload.

     For the upload specified by `upload_id`, gets the raw file or directory metadata
    located at the given `path`. The response will either contain a `file_metadata` or
    `directory_metadata` key. For files, basic data about the file is returned, such as its
    name and size. For directories, the response includes a list of elements
    (files and folders) in the directory. For directories, the result is paginated.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        include_entry_info (bool | Unset): If the fields `entry_id` and `parser_name` should be
            populated for all
            encountered mainfiles. Default: False.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        page_after_value (None | str | Unset): This attribute defines the position after which the
            page begins, and is used
            to navigate through the total list of results.

            When requesting the first page, no value should be provided for
            `page_after_value`. Each response will contain a value `next_page_after_value`,
            which can be used to obtain the next page (by setting `page_after_value` in
            your next request to this value).

            The field is encoded as a string, and the format of `page_after_value` and
            `next_page_after_value` depends on which API method is used.

            Some API functions additionally allows a simplified navigation, by specifying
            the page number in the key `page`. It is however always possible to use
            `page_after_value` and `next_page_after_value` to iterate through the results.
        page (int | None | Unset): The number of the page (1-based). When provided in a request,
            this attribute
            can be used instead of `page_after_value` to jump to a particular results page.

            **NOTE #1**: the option to request pages by submitting the `page` number is
            limited. There are api calls where this attribute cannot be used for indexing,
            or where it can only be used partially. **If you want to just iterate through
            all the results, always use the `page_after_value` and `next_page_after_value`!**

            **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used.
        page_offset (int | None | Unset): The number of skipped entries. When provided in a
            request, this attribute
            can be used instead of `page_after_value` to jump to a particular results page.

            **NOTE #1**: the option to request pages by submitting the `page_offset` number is
            limited. There are api calls where this attribute cannot be used for indexing,
            or where it can only be used partially. **If you want to just iterate through
            all the results, always use the `page_after_value` and `next_page_after_value`!**

            **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | RawDirResponse
    """

    return sync_detailed(
        upload_id=upload_id,
        path=path,
        client=client,
        include_entry_info=include_entry_info,
        page_size=page_size,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    include_entry_info: bool | Unset = False,
    page_size: int | None | Unset = 10,
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | RawDirResponse]:
    """Get the metadata for the raw file or folder located at the specified path in the specified upload.

     For the upload specified by `upload_id`, gets the raw file or directory metadata
    located at the given `path`. The response will either contain a `file_metadata` or
    `directory_metadata` key. For files, basic data about the file is returned, such as its
    name and size. For directories, the response includes a list of elements
    (files and folders) in the directory. For directories, the result is paginated.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        include_entry_info (bool | Unset): If the fields `entry_id` and `parser_name` should be
            populated for all
            encountered mainfiles. Default: False.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        page_after_value (None | str | Unset): This attribute defines the position after which the
            page begins, and is used
            to navigate through the total list of results.

            When requesting the first page, no value should be provided for
            `page_after_value`. Each response will contain a value `next_page_after_value`,
            which can be used to obtain the next page (by setting `page_after_value` in
            your next request to this value).

            The field is encoded as a string, and the format of `page_after_value` and
            `next_page_after_value` depends on which API method is used.

            Some API functions additionally allows a simplified navigation, by specifying
            the page number in the key `page`. It is however always possible to use
            `page_after_value` and `next_page_after_value` to iterate through the results.
        page (int | None | Unset): The number of the page (1-based). When provided in a request,
            this attribute
            can be used instead of `page_after_value` to jump to a particular results page.

            **NOTE #1**: the option to request pages by submitting the `page` number is
            limited. There are api calls where this attribute cannot be used for indexing,
            or where it can only be used partially. **If you want to just iterate through
            all the results, always use the `page_after_value` and `next_page_after_value`!**

            **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used.
        page_offset (int | None | Unset): The number of skipped entries. When provided in a
            request, this attribute
            can be used instead of `page_after_value` to jump to a particular results page.

            **NOTE #1**: the option to request pages by submitting the `page_offset` number is
            limited. There are api calls where this attribute cannot be used for indexing,
            or where it can only be used partially. **If you want to just iterate through
            all the results, always use the `page_after_value` and `next_page_after_value`!**

            **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | RawDirResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        path=path,
        include_entry_info=include_entry_info,
        page_size=page_size,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    include_entry_info: bool | Unset = False,
    page_size: int | None | Unset = 10,
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | RawDirResponse | None:
    """Get the metadata for the raw file or folder located at the specified path in the specified upload.

     For the upload specified by `upload_id`, gets the raw file or directory metadata
    located at the given `path`. The response will either contain a `file_metadata` or
    `directory_metadata` key. For files, basic data about the file is returned, such as its
    name and size. For directories, the response includes a list of elements
    (files and folders) in the directory. For directories, the result is paginated.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        include_entry_info (bool | Unset): If the fields `entry_id` and `parser_name` should be
            populated for all
            encountered mainfiles. Default: False.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        page_after_value (None | str | Unset): This attribute defines the position after which the
            page begins, and is used
            to navigate through the total list of results.

            When requesting the first page, no value should be provided for
            `page_after_value`. Each response will contain a value `next_page_after_value`,
            which can be used to obtain the next page (by setting `page_after_value` in
            your next request to this value).

            The field is encoded as a string, and the format of `page_after_value` and
            `next_page_after_value` depends on which API method is used.

            Some API functions additionally allows a simplified navigation, by specifying
            the page number in the key `page`. It is however always possible to use
            `page_after_value` and `next_page_after_value` to iterate through the results.
        page (int | None | Unset): The number of the page (1-based). When provided in a request,
            this attribute
            can be used instead of `page_after_value` to jump to a particular results page.

            **NOTE #1**: the option to request pages by submitting the `page` number is
            limited. There are api calls where this attribute cannot be used for indexing,
            or where it can only be used partially. **If you want to just iterate through
            all the results, always use the `page_after_value` and `next_page_after_value`!**

            **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used.
        page_offset (int | None | Unset): The number of skipped entries. When provided in a
            request, this attribute
            can be used instead of `page_after_value` to jump to a particular results page.

            **NOTE #1**: the option to request pages by submitting the `page_offset` number is
            limited. There are api calls where this attribute cannot be used for indexing,
            or where it can only be used partially. **If you want to just iterate through
            all the results, always use the `page_after_value` and `next_page_after_value`!**

            **NOTE #2**: Only one, `page`, `page_offset` or `page_after_value`, can be used.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | RawDirResponse
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            path=path,
            client=client,
            include_entry_info=include_entry_info,
            page_size=page_size,
            page_after_value=page_after_value,
            page=page,
            page_offset=page_offset,
        )
    ).parsed
