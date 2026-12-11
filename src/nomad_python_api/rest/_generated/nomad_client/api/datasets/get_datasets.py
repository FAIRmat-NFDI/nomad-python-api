from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.datasets_response import DatasetsResponse
from ...models.direction import Direction
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    dataset_id: None | str | Unset = UNSET,
    dataset_name: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    dataset_type: None | str | Unset = UNSET,
    doi: None | str | Unset = UNSET,
    prefix: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_dataset_id: None | str | Unset
    if isinstance(dataset_id, Unset):
        json_dataset_id = UNSET
    else:
        json_dataset_id = dataset_id
    params["dataset_id"] = json_dataset_id

    json_dataset_name: None | str | Unset
    if isinstance(dataset_name, Unset):
        json_dataset_name = UNSET
    else:
        json_dataset_name = dataset_name
    params["dataset_name"] = json_dataset_name

    json_user_id: list[str] | None | Unset
    if isinstance(user_id, Unset):
        json_user_id = UNSET
    elif isinstance(user_id, list):
        json_user_id = user_id

    else:
        json_user_id = user_id
    params["user_id"] = json_user_id

    json_dataset_type: None | str | Unset
    if isinstance(dataset_type, Unset):
        json_dataset_type = UNSET
    else:
        json_dataset_type = dataset_type
    params["dataset_type"] = json_dataset_type

    json_doi: None | str | Unset
    if isinstance(doi, Unset):
        json_doi = UNSET
    else:
        json_doi = doi
    params["doi"] = json_doi

    json_prefix: None | str | Unset
    if isinstance(prefix, Unset):
        json_prefix = UNSET
    else:
        json_prefix = prefix
    params["prefix"] = json_prefix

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
        "url": "/datasets",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> DatasetsResponse | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = DatasetsResponse.from_dict(response.json())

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
) -> Response[DatasetsResponse | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    dataset_id: None | str | Unset = UNSET,
    dataset_name: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    dataset_type: None | str | Unset = UNSET,
    doi: None | str | Unset = UNSET,
    prefix: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[DatasetsResponse | HTTPValidationError]:
    """Get a list of datasets

     Retrieves all datasets that match the given criteria.

    Args:
        dataset_id (None | str | Unset):
        dataset_name (None | str | Unset):
        user_id (list[str] | None | Unset):
        dataset_type (None | str | Unset):
        doi (None | str | Unset):
        prefix (None | str | Unset):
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
        Response[DatasetsResponse | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        dataset_id=dataset_id,
        dataset_name=dataset_name,
        user_id=user_id,
        dataset_type=dataset_type,
        doi=doi,
        prefix=prefix,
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
    dataset_id: None | str | Unset = UNSET,
    dataset_name: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    dataset_type: None | str | Unset = UNSET,
    doi: None | str | Unset = UNSET,
    prefix: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> DatasetsResponse | HTTPValidationError | None:
    """Get a list of datasets

     Retrieves all datasets that match the given criteria.

    Args:
        dataset_id (None | str | Unset):
        dataset_name (None | str | Unset):
        user_id (list[str] | None | Unset):
        dataset_type (None | str | Unset):
        doi (None | str | Unset):
        prefix (None | str | Unset):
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
        DatasetsResponse | HTTPValidationError
    """

    return sync_detailed(
        client=client,
        dataset_id=dataset_id,
        dataset_name=dataset_name,
        user_id=user_id,
        dataset_type=dataset_type,
        doi=doi,
        prefix=prefix,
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
    dataset_id: None | str | Unset = UNSET,
    dataset_name: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    dataset_type: None | str | Unset = UNSET,
    doi: None | str | Unset = UNSET,
    prefix: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> Response[DatasetsResponse | HTTPValidationError]:
    """Get a list of datasets

     Retrieves all datasets that match the given criteria.

    Args:
        dataset_id (None | str | Unset):
        dataset_name (None | str | Unset):
        user_id (list[str] | None | Unset):
        dataset_type (None | str | Unset):
        doi (None | str | Unset):
        prefix (None | str | Unset):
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
        Response[DatasetsResponse | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        dataset_id=dataset_id,
        dataset_name=dataset_name,
        user_id=user_id,
        dataset_type=dataset_type,
        doi=doi,
        prefix=prefix,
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
    dataset_id: None | str | Unset = UNSET,
    dataset_name: None | str | Unset = UNSET,
    user_id: list[str] | None | Unset = UNSET,
    dataset_type: None | str | Unset = UNSET,
    doi: None | str | Unset = UNSET,
    prefix: None | str | Unset = UNSET,
    page_size: int | None | Unset = 10,
    order_by: None | str | Unset = UNSET,
    order: Direction | None | Unset = "asc",
    page_after_value: None | str | Unset = UNSET,
    page: int | None | Unset = UNSET,
    page_offset: int | None | Unset = UNSET,
) -> DatasetsResponse | HTTPValidationError | None:
    """Get a list of datasets

     Retrieves all datasets that match the given criteria.

    Args:
        dataset_id (None | str | Unset):
        dataset_name (None | str | Unset):
        user_id (list[str] | None | Unset):
        dataset_type (None | str | Unset):
        doi (None | str | Unset):
        prefix (None | str | Unset):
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
        DatasetsResponse | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            dataset_id=dataset_id,
            dataset_name=dataset_name,
            user_id=user_id,
            dataset_type=dataset_type,
            doi=doi,
            prefix=prefix,
            page_size=page_size,
            order_by=order_by,
            order=order,
            page_after_value=page_after_value,
            page=page,
            page_offset=page_offset,
        )
    ).parsed
