import datetime
from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.direction import Direction
from ...models.http_validation_error import HTTPValidationError
from ...models.list_pat_endpoint_order_by import (
    ListPatEndpointOrderBy,
)
from ...models.list_pat_endpoint_state_type_0 import (
    ListPatEndpointStateType0,
)
from ...models.pat_query_response import PATQueryResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    search: None | str | Unset = UNSET,
    revoked: bool | None | Unset = UNSET,
    state: ListPatEndpointStateType0 | None | Unset = UNSET,
    created_after: datetime.datetime | None | Unset = UNSET,
    created_before: datetime.datetime | None | Unset = UNSET,
    last_used_after: datetime.datetime | None | Unset = UNSET,
    last_used_before: datetime.datetime | None | Unset = UNSET,
    expires_after: datetime.datetime | None | Unset = UNSET,
    expires_before: datetime.datetime | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: ListPatEndpointOrderBy | Unset = "created_desc",
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_search: None | str | Unset
    if isinstance(search, Unset):
        json_search = UNSET
    else:
        json_search = search
    params["search"] = json_search

    json_revoked: bool | None | Unset
    if isinstance(revoked, Unset):
        json_revoked = UNSET
    else:
        json_revoked = revoked
    params["revoked"] = json_revoked

    json_state: None | str | Unset
    if isinstance(state, Unset):
        json_state = UNSET
    elif isinstance(state, str):
        json_state = state
    else:
        json_state = state
    params["state"] = json_state

    json_created_after: None | str | Unset
    if isinstance(created_after, Unset):
        json_created_after = UNSET
    elif isinstance(created_after, datetime.datetime):
        json_created_after = created_after.isoformat()
    else:
        json_created_after = created_after
    params["created_after"] = json_created_after

    json_created_before: None | str | Unset
    if isinstance(created_before, Unset):
        json_created_before = UNSET
    elif isinstance(created_before, datetime.datetime):
        json_created_before = created_before.isoformat()
    else:
        json_created_before = created_before
    params["created_before"] = json_created_before

    json_last_used_after: None | str | Unset
    if isinstance(last_used_after, Unset):
        json_last_used_after = UNSET
    elif isinstance(last_used_after, datetime.datetime):
        json_last_used_after = last_used_after.isoformat()
    else:
        json_last_used_after = last_used_after
    params["last_used_after"] = json_last_used_after

    json_last_used_before: None | str | Unset
    if isinstance(last_used_before, Unset):
        json_last_used_before = UNSET
    elif isinstance(last_used_before, datetime.datetime):
        json_last_used_before = last_used_before.isoformat()
    else:
        json_last_used_before = last_used_before
    params["last_used_before"] = json_last_used_before

    json_expires_after: None | str | Unset
    if isinstance(expires_after, Unset):
        json_expires_after = UNSET
    elif isinstance(expires_after, datetime.datetime):
        json_expires_after = expires_after.isoformat()
    else:
        json_expires_after = expires_after
    params["expires_after"] = json_expires_after

    json_expires_before: None | str | Unset
    if isinstance(expires_before, Unset):
        json_expires_before = UNSET
    elif isinstance(expires_before, datetime.datetime):
        json_expires_before = expires_before.isoformat()
    else:
        json_expires_before = expires_before
    params["expires_before"] = json_expires_before

    json_page_size: int | None | Unset
    if isinstance(page_size, Unset):
        json_page_size = UNSET
    else:
        json_page_size = page_size
    params["page_size"] = json_page_size

    json_order_by: str | Unset = UNSET
    if not isinstance(order_by, Unset):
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
        "url": "/auth/pats",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPValidationError | PATQueryResponse | None:
    if response.status_code == 200:
        response_200 = PATQueryResponse.from_dict(response.json())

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
) -> Response[HTTPValidationError | PATQueryResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    search: None | str | Unset = UNSET,
    revoked: bool | None | Unset = UNSET,
    state: ListPatEndpointStateType0 | None | Unset = UNSET,
    created_after: datetime.datetime | None | Unset = UNSET,
    created_before: datetime.datetime | None | Unset = UNSET,
    last_used_after: datetime.datetime | None | Unset = UNSET,
    last_used_before: datetime.datetime | None | Unset = UNSET,
    expires_after: datetime.datetime | None | Unset = UNSET,
    expires_before: datetime.datetime | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: ListPatEndpointOrderBy | Unset = "created_desc",
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[HTTPValidationError | PATQueryResponse]:
    """List personal access tokens

     Retrieves a paginated list of PATs.

    Args:
        search (None | str | Unset): Search by token name (case-insensitive)
        revoked (bool | None | Unset): Filter by explicitly revoked status
        state (ListPatEndpointStateType0 | None | Unset): Filter by active/inactive state
        created_after (datetime.datetime | None | Unset):
        created_before (datetime.datetime | None | Unset):
        last_used_after (datetime.datetime | None | Unset):
        last_used_before (datetime.datetime | None | Unset):
        expires_after (datetime.datetime | None | Unset):
        expires_before (datetime.datetime | None | Unset):
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (ListPatEndpointOrderBy | Unset): Order the results. Defaults to created_desc
            (newest first). Default: 'created_desc'.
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
        page (int | None | Unset): For simple, index-based pagination, this should contain the
            number of the
            requested page (1-based). When provided in a request, this attribute can be
            used instead of `page_after_value` to jump to a particular results page.

            However, you can only retrieve up to the 10.000th entry with a page number.
            Only one, `page`, `page_offset` or `page_after_value`, can be used.
        page_offset (int | None | Unset): Return the page that follows the given number of
            entries. Overwrites
            `page` and `page_after_value`.

            However, you can only retrieve up to the 10.000th entry.
            Only one, `page`, `page_offset` or `page_after_value`, can be used.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | PATQueryResponse]
    """

    kwargs = _get_kwargs(
        search=search,
        revoked=revoked,
        state=state,
        created_after=created_after,
        created_before=created_before,
        last_used_after=last_used_after,
        last_used_before=last_used_before,
        expires_after=expires_after,
        expires_before=expires_before,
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
    search: None | str | Unset = UNSET,
    revoked: bool | None | Unset = UNSET,
    state: ListPatEndpointStateType0 | None | Unset = UNSET,
    created_after: datetime.datetime | None | Unset = UNSET,
    created_before: datetime.datetime | None | Unset = UNSET,
    last_used_after: datetime.datetime | None | Unset = UNSET,
    last_used_before: datetime.datetime | None | Unset = UNSET,
    expires_after: datetime.datetime | None | Unset = UNSET,
    expires_before: datetime.datetime | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: ListPatEndpointOrderBy | Unset = "created_desc",
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> HTTPValidationError | PATQueryResponse | None:
    """List personal access tokens

     Retrieves a paginated list of PATs.

    Args:
        search (None | str | Unset): Search by token name (case-insensitive)
        revoked (bool | None | Unset): Filter by explicitly revoked status
        state (ListPatEndpointStateType0 | None | Unset): Filter by active/inactive state
        created_after (datetime.datetime | None | Unset):
        created_before (datetime.datetime | None | Unset):
        last_used_after (datetime.datetime | None | Unset):
        last_used_before (datetime.datetime | None | Unset):
        expires_after (datetime.datetime | None | Unset):
        expires_before (datetime.datetime | None | Unset):
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (ListPatEndpointOrderBy | Unset): Order the results. Defaults to created_desc
            (newest first). Default: 'created_desc'.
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
        page (int | None | Unset): For simple, index-based pagination, this should contain the
            number of the
            requested page (1-based). When provided in a request, this attribute can be
            used instead of `page_after_value` to jump to a particular results page.

            However, you can only retrieve up to the 10.000th entry with a page number.
            Only one, `page`, `page_offset` or `page_after_value`, can be used.
        page_offset (int | None | Unset): Return the page that follows the given number of
            entries. Overwrites
            `page` and `page_after_value`.

            However, you can only retrieve up to the 10.000th entry.
            Only one, `page`, `page_offset` or `page_after_value`, can be used.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | PATQueryResponse
    """

    return sync_detailed(
        client=client,
        search=search,
        revoked=revoked,
        state=state,
        created_after=created_after,
        created_before=created_before,
        last_used_after=last_used_after,
        last_used_before=last_used_before,
        expires_after=expires_after,
        expires_before=expires_before,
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
    search: None | str | Unset = UNSET,
    revoked: bool | None | Unset = UNSET,
    state: ListPatEndpointStateType0 | None | Unset = UNSET,
    created_after: datetime.datetime | None | Unset = UNSET,
    created_before: datetime.datetime | None | Unset = UNSET,
    last_used_after: datetime.datetime | None | Unset = UNSET,
    last_used_before: datetime.datetime | None | Unset = UNSET,
    expires_after: datetime.datetime | None | Unset = UNSET,
    expires_before: datetime.datetime | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: ListPatEndpointOrderBy | Unset = "created_desc",
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[HTTPValidationError | PATQueryResponse]:
    """List personal access tokens

     Retrieves a paginated list of PATs.

    Args:
        search (None | str | Unset): Search by token name (case-insensitive)
        revoked (bool | None | Unset): Filter by explicitly revoked status
        state (ListPatEndpointStateType0 | None | Unset): Filter by active/inactive state
        created_after (datetime.datetime | None | Unset):
        created_before (datetime.datetime | None | Unset):
        last_used_after (datetime.datetime | None | Unset):
        last_used_before (datetime.datetime | None | Unset):
        expires_after (datetime.datetime | None | Unset):
        expires_before (datetime.datetime | None | Unset):
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (ListPatEndpointOrderBy | Unset): Order the results. Defaults to created_desc
            (newest first). Default: 'created_desc'.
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
        page (int | None | Unset): For simple, index-based pagination, this should contain the
            number of the
            requested page (1-based). When provided in a request, this attribute can be
            used instead of `page_after_value` to jump to a particular results page.

            However, you can only retrieve up to the 10.000th entry with a page number.
            Only one, `page`, `page_offset` or `page_after_value`, can be used.
        page_offset (int | None | Unset): Return the page that follows the given number of
            entries. Overwrites
            `page` and `page_after_value`.

            However, you can only retrieve up to the 10.000th entry.
            Only one, `page`, `page_offset` or `page_after_value`, can be used.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | PATQueryResponse]
    """

    kwargs = _get_kwargs(
        search=search,
        revoked=revoked,
        state=state,
        created_after=created_after,
        created_before=created_before,
        last_used_after=last_used_after,
        last_used_before=last_used_before,
        expires_after=expires_after,
        expires_before=expires_before,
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
    search: None | str | Unset = UNSET,
    revoked: bool | None | Unset = UNSET,
    state: ListPatEndpointStateType0 | None | Unset = UNSET,
    created_after: datetime.datetime | None | Unset = UNSET,
    created_before: datetime.datetime | None | Unset = UNSET,
    last_used_after: datetime.datetime | None | Unset = UNSET,
    last_used_before: datetime.datetime | None | Unset = UNSET,
    expires_after: datetime.datetime | None | Unset = UNSET,
    expires_before: datetime.datetime | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: ListPatEndpointOrderBy | Unset = "created_desc",
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> HTTPValidationError | PATQueryResponse | None:
    """List personal access tokens

     Retrieves a paginated list of PATs.

    Args:
        search (None | str | Unset): Search by token name (case-insensitive)
        revoked (bool | None | Unset): Filter by explicitly revoked status
        state (ListPatEndpointStateType0 | None | Unset): Filter by active/inactive state
        created_after (datetime.datetime | None | Unset):
        created_before (datetime.datetime | None | Unset):
        last_used_after (datetime.datetime | None | Unset):
        last_used_before (datetime.datetime | None | Unset):
        expires_after (datetime.datetime | None | Unset):
        expires_before (datetime.datetime | None | Unset):
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (ListPatEndpointOrderBy | Unset): Order the results. Defaults to created_desc
            (newest first). Default: 'created_desc'.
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
        page (int | None | Unset): For simple, index-based pagination, this should contain the
            number of the
            requested page (1-based). When provided in a request, this attribute can be
            used instead of `page_after_value` to jump to a particular results page.

            However, you can only retrieve up to the 10.000th entry with a page number.
            Only one, `page`, `page_offset` or `page_after_value`, can be used.
        page_offset (int | None | Unset): Return the page that follows the given number of
            entries. Overwrites
            `page` and `page_after_value`.

            However, you can only retrieve up to the 10.000th entry.
            Only one, `page`, `page_offset` or `page_after_value`, can be used.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | PATQueryResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            search=search,
            revoked=revoked,
            state=state,
            created_after=created_after,
            created_before=created_before,
            last_used_after=last_used_after,
            last_used_before=last_used_before,
            expires_after=expires_after,
            expires_before=expires_before,
            page_size=page_size,
            order_by=order_by,
            order=order,
            page_after_value=page_after_value,
            page=page,
            page_offset=page_offset,
        )
    ).parsed
