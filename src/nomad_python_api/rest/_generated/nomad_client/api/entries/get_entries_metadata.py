from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.direction import Direction
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.metadata_response import MetadataResponse
from ...models.owner import Owner
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_owner: None | str | Unset
    if isinstance(owner, Unset):
        json_owner = UNSET
    elif isinstance(owner, str):
        json_owner = owner
    else:
        json_owner = owner
    params["owner"] = json_owner

    json_json_query: None | str | Unset
    if isinstance(json_query, Unset):
        json_json_query = UNSET
    else:
        json_json_query = json_query
    params["json_query"] = json_json_query

    json_q: list[str] | None | Unset
    if isinstance(q, Unset):
        json_q = UNSET
    elif isinstance(q, list):
        json_q = q

    else:
        json_q = q
    params["q"] = json_q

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

    json_include: list[str] | None | Unset
    if isinstance(include, Unset):
        json_include = UNSET
    elif isinstance(include, list):
        json_include = include

    else:
        json_include = include
    params["include"] = json_include

    json_exclude: list[str] | None | Unset
    if isinstance(exclude, Unset):
        json_exclude = UNSET
    elif isinstance(exclude, list):
        json_exclude = exclude

    else:
        json_exclude = exclude
    params["exclude"] = json_exclude

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/entries",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | MetadataResponse | None:
    if response.status_code == 200:
        response_200 = MetadataResponse.from_dict(response.json())

        return response_200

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
) -> Response[HTTPExceptionModel | HTTPValidationError | MetadataResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | MetadataResponse]:
    """Search entries and retrieve their metadata

     Executes a *query* and returns a *page* of the results with *required* result data.
    This is a version of `/entries/query`. Queries work a little different, because
    we cannot put complex queries into URL parameters.

    In addition to the `q` parameter (see parameter documentation for details), you can use all NOMAD
    search quantities as parameters, e.g. `?atoms=H&atoms=O`. Those quantities can be
    used with additional operators attached to their names, e.g. `?n_atoms__gte=3` for
    all entries with more than 3 atoms. Operators are `all`, `any`, `none`, `gte`,
    `gt`, `lt`, `lte`.

    Args:
        owner (None | Owner | Unset): The `owner` allows to limit the scope of the search based on
            entry ownership.
            This is useful if you only want to search among all publicly downloadable
            entries or only among your own entries, etc.

            These are the possible owner values and their meaning:

            * `admin`: No restriction. Only usable by an admin user.
            * `all`: Published entries (with or without embargo), or entries that belong to you
                or are shared with you.
            * `public`: Published entries without embargo.
            * `shared`: Entries that belong to you or are shared with you.
            * `staging`: Unpublished entries that belong to you or are shared with you.
            * `user`: Entries that belong to you.
            * `visible`: Published entries without embargo, or unpublished entries that belong to
                you or are shared with you. Default: 'public'.
        json_query (None | str | Unset): To pass a query string in the format of JSON e.g.
            '{{"results.material.elements": ["H", "O"]}}'.
        q (list[str] | None | Unset): Since we cannot properly offer forms for all parameters in
            the OpenAPI dashboard,
            you can use the parameter `q` and encode a query parameter like this
            `atoms__H` or `n_atoms__gt__3`. Multiple usage of `q` will combine parameters with
            logical *and*.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (None | str | Unset): The results are ordered by the values of this field. You
            can order
            by any indexed scalar value, or one following two special fields:

             - `_score`: Sorts by relevance score.
             - `_doc`: Use when sorting does not matter, gives the best performance.

            If omitted, default ordering is applied.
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
        include (list[str] | None | Unset): Quantities to include for each result. Only those
            quantities will be
            returned. At least one id quantity (e.g. `entry_id`) will always be included.
        exclude (list[str] | None | Unset): Quantities to exclude for each result. Only all other
            quantities will
            be returned. The entity's id quantity (e.g. `entry_id`) cannot be excluded.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | MetadataResponse]
    """

    kwargs = _get_kwargs(
        owner=owner,
        json_query=json_query,
        q=q,
        page_size=page_size,
        order_by=order_by,
        order=order,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
        include=include,
        exclude=exclude,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | MetadataResponse | None:
    """Search entries and retrieve their metadata

     Executes a *query* and returns a *page* of the results with *required* result data.
    This is a version of `/entries/query`. Queries work a little different, because
    we cannot put complex queries into URL parameters.

    In addition to the `q` parameter (see parameter documentation for details), you can use all NOMAD
    search quantities as parameters, e.g. `?atoms=H&atoms=O`. Those quantities can be
    used with additional operators attached to their names, e.g. `?n_atoms__gte=3` for
    all entries with more than 3 atoms. Operators are `all`, `any`, `none`, `gte`,
    `gt`, `lt`, `lte`.

    Args:
        owner (None | Owner | Unset): The `owner` allows to limit the scope of the search based on
            entry ownership.
            This is useful if you only want to search among all publicly downloadable
            entries or only among your own entries, etc.

            These are the possible owner values and their meaning:

            * `admin`: No restriction. Only usable by an admin user.
            * `all`: Published entries (with or without embargo), or entries that belong to you
                or are shared with you.
            * `public`: Published entries without embargo.
            * `shared`: Entries that belong to you or are shared with you.
            * `staging`: Unpublished entries that belong to you or are shared with you.
            * `user`: Entries that belong to you.
            * `visible`: Published entries without embargo, or unpublished entries that belong to
                you or are shared with you. Default: 'public'.
        json_query (None | str | Unset): To pass a query string in the format of JSON e.g.
            '{{"results.material.elements": ["H", "O"]}}'.
        q (list[str] | None | Unset): Since we cannot properly offer forms for all parameters in
            the OpenAPI dashboard,
            you can use the parameter `q` and encode a query parameter like this
            `atoms__H` or `n_atoms__gt__3`. Multiple usage of `q` will combine parameters with
            logical *and*.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (None | str | Unset): The results are ordered by the values of this field. You
            can order
            by any indexed scalar value, or one following two special fields:

             - `_score`: Sorts by relevance score.
             - `_doc`: Use when sorting does not matter, gives the best performance.

            If omitted, default ordering is applied.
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
        include (list[str] | None | Unset): Quantities to include for each result. Only those
            quantities will be
            returned. At least one id quantity (e.g. `entry_id`) will always be included.
        exclude (list[str] | None | Unset): Quantities to exclude for each result. Only all other
            quantities will
            be returned. The entity's id quantity (e.g. `entry_id`) cannot be excluded.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | MetadataResponse
    """

    return sync_detailed(
        client=client,
        owner=owner,
        json_query=json_query,
        q=q,
        page_size=page_size,
        order_by=order_by,
        order=order,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
        include=include,
        exclude=exclude,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | MetadataResponse]:
    """Search entries and retrieve their metadata

     Executes a *query* and returns a *page* of the results with *required* result data.
    This is a version of `/entries/query`. Queries work a little different, because
    we cannot put complex queries into URL parameters.

    In addition to the `q` parameter (see parameter documentation for details), you can use all NOMAD
    search quantities as parameters, e.g. `?atoms=H&atoms=O`. Those quantities can be
    used with additional operators attached to their names, e.g. `?n_atoms__gte=3` for
    all entries with more than 3 atoms. Operators are `all`, `any`, `none`, `gte`,
    `gt`, `lt`, `lte`.

    Args:
        owner (None | Owner | Unset): The `owner` allows to limit the scope of the search based on
            entry ownership.
            This is useful if you only want to search among all publicly downloadable
            entries or only among your own entries, etc.

            These are the possible owner values and their meaning:

            * `admin`: No restriction. Only usable by an admin user.
            * `all`: Published entries (with or without embargo), or entries that belong to you
                or are shared with you.
            * `public`: Published entries without embargo.
            * `shared`: Entries that belong to you or are shared with you.
            * `staging`: Unpublished entries that belong to you or are shared with you.
            * `user`: Entries that belong to you.
            * `visible`: Published entries without embargo, or unpublished entries that belong to
                you or are shared with you. Default: 'public'.
        json_query (None | str | Unset): To pass a query string in the format of JSON e.g.
            '{{"results.material.elements": ["H", "O"]}}'.
        q (list[str] | None | Unset): Since we cannot properly offer forms for all parameters in
            the OpenAPI dashboard,
            you can use the parameter `q` and encode a query parameter like this
            `atoms__H` or `n_atoms__gt__3`. Multiple usage of `q` will combine parameters with
            logical *and*.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (None | str | Unset): The results are ordered by the values of this field. You
            can order
            by any indexed scalar value, or one following two special fields:

             - `_score`: Sorts by relevance score.
             - `_doc`: Use when sorting does not matter, gives the best performance.

            If omitted, default ordering is applied.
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
        include (list[str] | None | Unset): Quantities to include for each result. Only those
            quantities will be
            returned. At least one id quantity (e.g. `entry_id`) will always be included.
        exclude (list[str] | None | Unset): Quantities to exclude for each result. Only all other
            quantities will
            be returned. The entity's id quantity (e.g. `entry_id`) cannot be excluded.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | MetadataResponse]
    """

    kwargs = _get_kwargs(
        owner=owner,
        json_query=json_query,
        q=q,
        page_size=page_size,
        order_by=order_by,
        order=order,
        page_after_value=page_after_value,
        page=page,
        page_offset=page_offset,
        include=include,
        exclude=exclude,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | MetadataResponse | None:
    """Search entries and retrieve their metadata

     Executes a *query* and returns a *page* of the results with *required* result data.
    This is a version of `/entries/query`. Queries work a little different, because
    we cannot put complex queries into URL parameters.

    In addition to the `q` parameter (see parameter documentation for details), you can use all NOMAD
    search quantities as parameters, e.g. `?atoms=H&atoms=O`. Those quantities can be
    used with additional operators attached to their names, e.g. `?n_atoms__gte=3` for
    all entries with more than 3 atoms. Operators are `all`, `any`, `none`, `gte`,
    `gt`, `lt`, `lte`.

    Args:
        owner (None | Owner | Unset): The `owner` allows to limit the scope of the search based on
            entry ownership.
            This is useful if you only want to search among all publicly downloadable
            entries or only among your own entries, etc.

            These are the possible owner values and their meaning:

            * `admin`: No restriction. Only usable by an admin user.
            * `all`: Published entries (with or without embargo), or entries that belong to you
                or are shared with you.
            * `public`: Published entries without embargo.
            * `shared`: Entries that belong to you or are shared with you.
            * `staging`: Unpublished entries that belong to you or are shared with you.
            * `user`: Entries that belong to you.
            * `visible`: Published entries without embargo, or unpublished entries that belong to
                you or are shared with you. Default: 'public'.
        json_query (None | str | Unset): To pass a query string in the format of JSON e.g.
            '{{"results.material.elements": ["H", "O"]}}'.
        q (list[str] | None | Unset): Since we cannot properly offer forms for all parameters in
            the OpenAPI dashboard,
            you can use the parameter `q` and encode a query parameter like this
            `atoms__H` or `n_atoms__gt__3`. Multiple usage of `q` will combine parameters with
            logical *and*.
        page_size (int | None | Unset): The page size, e.g. the maximum number of items contained
            in one response.
            A `page_size` of 0 will return no results. Default: 10.
        order_by (None | str | Unset): The results are ordered by the values of this field. You
            can order
            by any indexed scalar value, or one following two special fields:

             - `_score`: Sorts by relevance score.
             - `_doc`: Use when sorting does not matter, gives the best performance.

            If omitted, default ordering is applied.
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
        include (list[str] | None | Unset): Quantities to include for each result. Only those
            quantities will be
            returned. At least one id quantity (e.g. `entry_id`) will always be included.
        exclude (list[str] | None | Unset): Quantities to exclude for each result. Only all other
            quantities will
            be returned. The entity's id quantity (e.g. `entry_id`) cannot be excluded.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | MetadataResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            owner=owner,
            json_query=json_query,
            q=q,
            page_size=page_size,
            order_by=order_by,
            order=order,
            page_after_value=page_after_value,
            page=page,
            page_offset=page_offset,
            include=include,
            exclude=exclude,
        )
    ).parsed
