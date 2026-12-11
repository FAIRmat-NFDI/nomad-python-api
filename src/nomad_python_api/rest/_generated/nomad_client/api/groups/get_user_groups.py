from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.direction import Direction
from ...models.http_validation_error import HTTPValidationError
from ...models.user_group_response import UserGroupResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    group_id: list[str] | None | str | Unset = UNSET,
    user_id: None | str | Unset = UNSET,
    search_terms: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_group_id: list[str] | None | str | Unset
    if isinstance(group_id, Unset):
        json_group_id = UNSET
    elif isinstance(group_id, list):
        json_group_id = group_id

    else:
        json_group_id = group_id
    params["group_id"] = json_group_id

    json_user_id: None | str | Unset
    if isinstance(user_id, Unset):
        json_user_id = UNSET
    else:
        json_user_id = user_id
    params["user_id"] = json_user_id

    json_search_terms: None | str | Unset
    if isinstance(search_terms, Unset):
        json_search_terms = UNSET
    else:
        json_search_terms = search_terms
    params["search_terms"] = json_search_terms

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
        "url": "/groups",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPValidationError | UserGroupResponse | None:
    if response.status_code == 200:
        response_200 = UserGroupResponse.from_dict(response.json())

        return response_200

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[HTTPValidationError | UserGroupResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    group_id: list[str] | None | str | Unset = UNSET,
    user_id: None | str | Unset = UNSET,
    search_terms: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[HTTPValidationError | UserGroupResponse]:
    """List user groups.

     Get data about user groups.

    Args:
        group_id (list[str] | None | str | Unset): Search groups by their full id (scalar or
            list).
        user_id (None | str | Unset): Search groups by their members' ids.
        search_terms (None | str | Unset): Search groups by parts of their name.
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
        Response[HTTPValidationError | UserGroupResponse]
    """

    kwargs = _get_kwargs(
        group_id=group_id,
        user_id=user_id,
        search_terms=search_terms,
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
    group_id: list[str] | None | str | Unset = UNSET,
    user_id: None | str | Unset = UNSET,
    search_terms: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> HTTPValidationError | UserGroupResponse | None:
    """List user groups.

     Get data about user groups.

    Args:
        group_id (list[str] | None | str | Unset): Search groups by their full id (scalar or
            list).
        user_id (None | str | Unset): Search groups by their members' ids.
        search_terms (None | str | Unset): Search groups by parts of their name.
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
        HTTPValidationError | UserGroupResponse
    """

    return sync_detailed(
        client=client,
        group_id=group_id,
        user_id=user_id,
        search_terms=search_terms,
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
    group_id: list[str] | None | str | Unset = UNSET,
    user_id: None | str | Unset = UNSET,
    search_terms: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[HTTPValidationError | UserGroupResponse]:
    """List user groups.

     Get data about user groups.

    Args:
        group_id (list[str] | None | str | Unset): Search groups by their full id (scalar or
            list).
        user_id (None | str | Unset): Search groups by their members' ids.
        search_terms (None | str | Unset): Search groups by parts of their name.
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
        Response[HTTPValidationError | UserGroupResponse]
    """

    kwargs = _get_kwargs(
        group_id=group_id,
        user_id=user_id,
        search_terms=search_terms,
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
    group_id: list[str] | None | str | Unset = UNSET,
    user_id: None | str | Unset = UNSET,
    search_terms: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> HTTPValidationError | UserGroupResponse | None:
    """List user groups.

     Get data about user groups.

    Args:
        group_id (list[str] | None | str | Unset): Search groups by their full id (scalar or
            list).
        user_id (None | str | Unset): Search groups by their members' ids.
        search_terms (None | str | Unset): Search groups by parts of their name.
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
        HTTPValidationError | UserGroupResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            group_id=group_id,
            user_id=user_id,
            search_terms=search_terms,
            page_size=page_size,
            order_by=order_by,
            order=order,
            page_after_value=page_after_value,
            page=page,
            page_offset=page_offset,
        )
    ).parsed
