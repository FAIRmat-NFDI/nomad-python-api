from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.direction import Direction
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.upload_proc_data_query_response import UploadProcDataQueryResponse
from ...models.upload_role import UploadRole
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    roles: list[UploadRole] | None | Unset = UNSET,
    include_all: bool | Unset = False,
    upload_id: list[str] | None | Unset = UNSET,
    doi: list[str] | None | Unset = UNSET,
    upload_name: list[str] | None | Unset = UNSET,
    is_processing: bool | None | Unset = UNSET,
    is_published: bool | None | Unset = UNSET,
    process_status: None | str | Unset = UNSET,
    is_owned: bool | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_roles: list[str] | None | Unset
    if isinstance(roles, Unset):
        json_roles = UNSET
    elif isinstance(roles, list):
        json_roles = []
        for roles_type_0_item_data in roles:
            roles_type_0_item: str = roles_type_0_item_data
            json_roles.append(roles_type_0_item)

    else:
        json_roles = roles
    params["roles"] = json_roles

    params["include_all"] = include_all

    json_upload_id: list[str] | None | Unset
    if isinstance(upload_id, Unset):
        json_upload_id = UNSET
    elif isinstance(upload_id, list):
        json_upload_id = upload_id

    else:
        json_upload_id = upload_id
    params["upload_id"] = json_upload_id

    json_doi: list[str] | None | Unset
    if isinstance(doi, Unset):
        json_doi = UNSET
    elif isinstance(doi, list):
        json_doi = doi

    else:
        json_doi = doi
    params["doi"] = json_doi

    json_upload_name: list[str] | None | Unset
    if isinstance(upload_name, Unset):
        json_upload_name = UNSET
    elif isinstance(upload_name, list):
        json_upload_name = upload_name

    else:
        json_upload_name = upload_name
    params["upload_name"] = json_upload_name

    json_is_processing: bool | None | Unset
    if isinstance(is_processing, Unset):
        json_is_processing = UNSET
    else:
        json_is_processing = is_processing
    params["is_processing"] = json_is_processing

    json_is_published: bool | None | Unset
    if isinstance(is_published, Unset):
        json_is_published = UNSET
    else:
        json_is_published = is_published
    params["is_published"] = json_is_published

    json_process_status: None | str | Unset
    if isinstance(process_status, Unset):
        json_process_status = UNSET
    else:
        json_process_status = process_status
    params["process_status"] = json_process_status

    json_is_owned: bool | None | Unset
    if isinstance(is_owned, Unset):
        json_is_owned = UNSET
    else:
        json_is_owned = is_owned
    params["is_owned"] = json_is_owned

    json_page_size: int | None | Unset
    if isinstance(page_size, Unset):
        json_page_size = UNSET
    else:
        json_page_size = page_size
    params["page_size"] = json_page_size

    json_order_by: None | str | Unset
    if isinstance(order_by, Unset):
        json_order_by = UNSET
    else:
        json_order_by = order_by
    params["order_by"] = json_order_by

    json_order: None | str | Unset
    if isinstance(order, Unset):
        json_order = UNSET
    elif isinstance(order, str):
        json_order = order
    else:
        json_order = order
    params["order"] = json_order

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
        "url": "/uploads",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse | None:
    if response.status_code == 200:
        response_200 = UploadProcDataQueryResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = HTTPExceptionModel.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = HTTPExceptionModel.from_dict(response.json())

        return response_401

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    roles: list[UploadRole] | None | Unset = UNSET,
    include_all: bool | Unset = False,
    upload_id: list[str] | None | Unset = UNSET,
    doi: list[str] | None | Unset = UNSET,
    upload_name: list[str] | None | Unset = UNSET,
    is_processing: bool | None | Unset = UNSET,
    is_published: bool | None | Unset = UNSET,
    process_status: None | str | Unset = UNSET,
    is_owned: bool | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse]:
    """List uploads of authenticated user.

     Retrieves metadata about all uploads that match the given query criteria.

    Args:
        roles (list[UploadRole] | None | Unset): Only return uploads where the user has one of the
            given roles.
        include_all (bool | Unset): Include uploads that are shared with all users. Default:
            False.
        upload_id (list[str] | None | Unset): Search for uploads matching the given id. Multiple
            values can be specified.
        doi (list[str] | None | Unset): Search for uploads matching the given doi. Multiple values
            can be specified.
        upload_name (list[str] | None | Unset): Search for uploads by upload_name.

            Implicit exact form:
            - `upload_name=value`

            Explicit form:
            - `upload_name={"value":"name","type":"exact"}`
            - `upload_name={"value":"term","type":"fuzzy"}`

            Multiple values can be specified.
        is_processing (bool | None | Unset): If True, only include currently processing uploads.
            If False, do not include currently processing uploads.
            If unset, include everything.
        is_published (bool | None | Unset): If True: only include published uploads.
            If False: only include unpublished uploads.
            If unset: include everything.
        process_status (None | str | Unset): Search by the process status.
        is_owned (bool | None | Unset): If True: only include owned uploads.
            If False: only include shared uploads.
            If unset: include everything.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (None | str | Unset): The results are ordered by the values of this field. If
            omitted, default
            ordering is applied.
        order (Direction | None | Unset): The ordering direction of the results based on
            `order_by`. Its either
            ascending `asc` or descending `desc`. Default is `asc`. Default: 'asc'.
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
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse]
    """

    kwargs = _get_kwargs(
        roles=roles,
        include_all=include_all,
        upload_id=upload_id,
        doi=doi,
        upload_name=upload_name,
        is_processing=is_processing,
        is_published=is_published,
        process_status=process_status,
        is_owned=is_owned,
        page_size=page_size,
        order_by=order_by,
        order=order,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    roles: list[UploadRole] | None | Unset = UNSET,
    include_all: bool | Unset = False,
    upload_id: list[str] | None | Unset = UNSET,
    doi: list[str] | None | Unset = UNSET,
    upload_name: list[str] | None | Unset = UNSET,
    is_processing: bool | None | Unset = UNSET,
    is_published: bool | None | Unset = UNSET,
    process_status: None | str | Unset = UNSET,
    is_owned: bool | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse | None:
    """List uploads of authenticated user.

     Retrieves metadata about all uploads that match the given query criteria.

    Args:
        roles (list[UploadRole] | None | Unset): Only return uploads where the user has one of the
            given roles.
        include_all (bool | Unset): Include uploads that are shared with all users. Default:
            False.
        upload_id (list[str] | None | Unset): Search for uploads matching the given id. Multiple
            values can be specified.
        doi (list[str] | None | Unset): Search for uploads matching the given doi. Multiple values
            can be specified.
        upload_name (list[str] | None | Unset): Search for uploads by upload_name.

            Implicit exact form:
            - `upload_name=value`

            Explicit form:
            - `upload_name={"value":"name","type":"exact"}`
            - `upload_name={"value":"term","type":"fuzzy"}`

            Multiple values can be specified.
        is_processing (bool | None | Unset): If True, only include currently processing uploads.
            If False, do not include currently processing uploads.
            If unset, include everything.
        is_published (bool | None | Unset): If True: only include published uploads.
            If False: only include unpublished uploads.
            If unset: include everything.
        process_status (None | str | Unset): Search by the process status.
        is_owned (bool | None | Unset): If True: only include owned uploads.
            If False: only include shared uploads.
            If unset: include everything.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (None | str | Unset): The results are ordered by the values of this field. If
            omitted, default
            ordering is applied.
        order (Direction | None | Unset): The ordering direction of the results based on
            `order_by`. Its either
            ascending `asc` or descending `desc`. Default is `asc`. Default: 'asc'.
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
        HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse
    """

    return sync_detailed(
        client=client,
        roles=roles,
        include_all=include_all,
        upload_id=upload_id,
        doi=doi,
        upload_name=upload_name,
        is_processing=is_processing,
        is_published=is_published,
        process_status=process_status,
        is_owned=is_owned,
        page_size=page_size,
        order_by=order_by,
        order=order,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    roles: list[UploadRole] | None | Unset = UNSET,
    include_all: bool | Unset = False,
    upload_id: list[str] | None | Unset = UNSET,
    doi: list[str] | None | Unset = UNSET,
    upload_name: list[str] | None | Unset = UNSET,
    is_processing: bool | None | Unset = UNSET,
    is_published: bool | None | Unset = UNSET,
    process_status: None | str | Unset = UNSET,
    is_owned: bool | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse]:
    """List uploads of authenticated user.

     Retrieves metadata about all uploads that match the given query criteria.

    Args:
        roles (list[UploadRole] | None | Unset): Only return uploads where the user has one of the
            given roles.
        include_all (bool | Unset): Include uploads that are shared with all users. Default:
            False.
        upload_id (list[str] | None | Unset): Search for uploads matching the given id. Multiple
            values can be specified.
        doi (list[str] | None | Unset): Search for uploads matching the given doi. Multiple values
            can be specified.
        upload_name (list[str] | None | Unset): Search for uploads by upload_name.

            Implicit exact form:
            - `upload_name=value`

            Explicit form:
            - `upload_name={"value":"name","type":"exact"}`
            - `upload_name={"value":"term","type":"fuzzy"}`

            Multiple values can be specified.
        is_processing (bool | None | Unset): If True, only include currently processing uploads.
            If False, do not include currently processing uploads.
            If unset, include everything.
        is_published (bool | None | Unset): If True: only include published uploads.
            If False: only include unpublished uploads.
            If unset: include everything.
        process_status (None | str | Unset): Search by the process status.
        is_owned (bool | None | Unset): If True: only include owned uploads.
            If False: only include shared uploads.
            If unset: include everything.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (None | str | Unset): The results are ordered by the values of this field. If
            omitted, default
            ordering is applied.
        order (Direction | None | Unset): The ordering direction of the results based on
            `order_by`. Its either
            ascending `asc` or descending `desc`. Default is `asc`. Default: 'asc'.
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
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse]
    """

    kwargs = _get_kwargs(
        roles=roles,
        include_all=include_all,
        upload_id=upload_id,
        doi=doi,
        upload_name=upload_name,
        is_processing=is_processing,
        is_published=is_published,
        process_status=process_status,
        is_owned=is_owned,
        page_size=page_size,
        order_by=order_by,
        order=order,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    roles: list[UploadRole] | None | Unset = UNSET,
    include_all: bool | Unset = False,
    upload_id: list[str] | None | Unset = UNSET,
    doi: list[str] | None | Unset = UNSET,
    upload_name: list[str] | None | Unset = UNSET,
    is_processing: bool | None | Unset = UNSET,
    is_published: bool | None | Unset = UNSET,
    process_status: None | str | Unset = UNSET,
    is_owned: bool | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse | None:
    """List uploads of authenticated user.

     Retrieves metadata about all uploads that match the given query criteria.

    Args:
        roles (list[UploadRole] | None | Unset): Only return uploads where the user has one of the
            given roles.
        include_all (bool | Unset): Include uploads that are shared with all users. Default:
            False.
        upload_id (list[str] | None | Unset): Search for uploads matching the given id. Multiple
            values can be specified.
        doi (list[str] | None | Unset): Search for uploads matching the given doi. Multiple values
            can be specified.
        upload_name (list[str] | None | Unset): Search for uploads by upload_name.

            Implicit exact form:
            - `upload_name=value`

            Explicit form:
            - `upload_name={"value":"name","type":"exact"}`
            - `upload_name={"value":"term","type":"fuzzy"}`

            Multiple values can be specified.
        is_processing (bool | None | Unset): If True, only include currently processing uploads.
            If False, do not include currently processing uploads.
            If unset, include everything.
        is_published (bool | None | Unset): If True: only include published uploads.
            If False: only include unpublished uploads.
            If unset: include everything.
        process_status (None | str | Unset): Search by the process status.
        is_owned (bool | None | Unset): If True: only include owned uploads.
            If False: only include shared uploads.
            If unset: include everything.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (None | str | Unset): The results are ordered by the values of this field. If
            omitted, default
            ordering is applied.
        order (Direction | None | Unset): The ordering direction of the results based on
            `order_by`. Its either
            ascending `asc` or descending `desc`. Default is `asc`. Default: 'asc'.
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
        HTTPExceptionModel | HTTPValidationError | UploadProcDataQueryResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            roles=roles,
            include_all=include_all,
            upload_id=upload_id,
            doi=doi,
            upload_name=upload_name,
            is_processing=is_processing,
            is_published=is_published,
            process_status=process_status,
            is_owned=is_owned,
            page_size=page_size,
            order_by=order_by,
            order=order,
            page_after_value=page_after_value,
            page=page,
            page_offset=page_offset,
        )
    ).parsed
