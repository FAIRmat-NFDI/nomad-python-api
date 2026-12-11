from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.entry_metadata_response import EntryMetadataResponse
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    entry_id: str,
    *,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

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
        "url": "/entries/{entry_id}".format(
            entry_id=quote(str(entry_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = EntryMetadataResponse.from_dict(response.json())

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
) -> Response[EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError]:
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
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> Response[EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError]:
    """Get the metadata of an entry by its id

     Retrives the entry metadata for the given id.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve metadata from.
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
        Response[EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        include=include,
        exclude=exclude,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError | None:
    """Get the metadata of an entry by its id

     Retrives the entry metadata for the given id.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve metadata from.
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
        EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        entry_id=entry_id,
        client=client,
        include=include,
        exclude=exclude,
    ).parsed


async def asyncio_detailed(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> Response[EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError]:
    """Get the metadata of an entry by its id

     Retrives the entry metadata for the given id.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve metadata from.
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
        Response[EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        include=include,
        exclude=exclude,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    include: list[str] | None | Unset = UNSET,
    exclude: list[str] | None | Unset = UNSET,
) -> EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError | None:
    """Get the metadata of an entry by its id

     Retrives the entry metadata for the given id.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve metadata from.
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
        EntryMetadataResponse | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            entry_id=entry_id,
            client=client,
            include=include,
            exclude=exclude,
        )
    ).parsed
