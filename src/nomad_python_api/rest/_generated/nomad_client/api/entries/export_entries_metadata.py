from http import HTTPStatus
from typing import Any, cast

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.owner import Owner
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    page_size: int | Unset = 10000,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
    content_type: str | Unset = "application/json",
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(content_type, Unset):
        headers["content-type"] = content_type

    params: dict[str, Any] = {}

    params["page_size"] = page_size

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
        "url": "/entries/export",
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = cast(Any, None)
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
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    page_size: int | Unset = 10000,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
    content_type: str | Unset = "application/json",
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Search entries and download their metadata in selected format

     (**Experimental**) Export metadata entries in a selected format.

    This endpoint allows users to export metadata entries in either JSON or CSV format.
    The format must be specified via the `Content-Type` HTTP header:
        - `application/json` → Returns the metadata as a JSON response.
        - `text/csv` → Returns the metadata as a CSV file.

    Args:
        page_size (int | Unset):  Default: 10000.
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
        include (list[str] | None | Unset): Quantities to include for each result. Only those
            quantities will be
            returned. At least one id quantity (e.g. `entry_id`) will always be included.
        exclude (list[str] | None | Unset): Quantities to exclude for each result. Only all other
            quantities will
            be returned. The entity's id quantity (e.g. `entry_id`) cannot be excluded.
        content_type (str | Unset):  Default: 'application/json'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        page_size=page_size,
        owner=owner,
        json_query=json_query,
        q=q,
        include=include,
        exclude=exclude,
        content_type=content_type,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    page_size: int | Unset = 10000,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
    content_type: str | Unset = "application/json",
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Search entries and download their metadata in selected format

     (**Experimental**) Export metadata entries in a selected format.

    This endpoint allows users to export metadata entries in either JSON or CSV format.
    The format must be specified via the `Content-Type` HTTP header:
        - `application/json` → Returns the metadata as a JSON response.
        - `text/csv` → Returns the metadata as a CSV file.

    Args:
        page_size (int | Unset):  Default: 10000.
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
        include (list[str] | None | Unset): Quantities to include for each result. Only those
            quantities will be
            returned. At least one id quantity (e.g. `entry_id`) will always be included.
        exclude (list[str] | None | Unset): Quantities to exclude for each result. Only all other
            quantities will
            be returned. The entity's id quantity (e.g. `entry_id`) cannot be excluded.
        content_type (str | Unset):  Default: 'application/json'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        client=client,
        page_size=page_size,
        owner=owner,
        json_query=json_query,
        q=q,
        include=include,
        exclude=exclude,
        content_type=content_type,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    page_size: int | Unset = 10000,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
    content_type: str | Unset = "application/json",
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Search entries and download their metadata in selected format

     (**Experimental**) Export metadata entries in a selected format.

    This endpoint allows users to export metadata entries in either JSON or CSV format.
    The format must be specified via the `Content-Type` HTTP header:
        - `application/json` → Returns the metadata as a JSON response.
        - `text/csv` → Returns the metadata as a CSV file.

    Args:
        page_size (int | Unset):  Default: 10000.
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
        include (list[str] | None | Unset): Quantities to include for each result. Only those
            quantities will be
            returned. At least one id quantity (e.g. `entry_id`) will always be included.
        exclude (list[str] | None | Unset): Quantities to exclude for each result. Only all other
            quantities will
            be returned. The entity's id quantity (e.g. `entry_id`) cannot be excluded.
        content_type (str | Unset):  Default: 'application/json'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        page_size=page_size,
        owner=owner,
        json_query=json_query,
        q=q,
        include=include,
        exclude=exclude,
        content_type=content_type,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    page_size: int | Unset = 10000,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
    content_type: str | Unset = "application/json",
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Search entries and download their metadata in selected format

     (**Experimental**) Export metadata entries in a selected format.

    This endpoint allows users to export metadata entries in either JSON or CSV format.
    The format must be specified via the `Content-Type` HTTP header:
        - `application/json` → Returns the metadata as a JSON response.
        - `text/csv` → Returns the metadata as a CSV file.

    Args:
        page_size (int | Unset):  Default: 10000.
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
        include (list[str] | None | Unset): Quantities to include for each result. Only those
            quantities will be
            returned. At least one id quantity (e.g. `entry_id`) will always be included.
        exclude (list[str] | None | Unset): Quantities to exclude for each result. Only all other
            quantities will
            be returned. The entity's id quantity (e.g. `entry_id`) cannot be excluded.
        content_type (str | Unset):  Default: 'application/json'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            page_size=page_size,
            owner=owner,
            json_query=json_query,
            q=q,
            include=include,
            exclude=exclude,
            content_type=content_type,
        )
    ).parsed
