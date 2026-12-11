from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.entry_archive_request import EntryArchiveRequest
from ...models.entry_archive_response import EntryArchiveResponse
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import Response


def _get_kwargs(
    entry_id: str,
    *,
    body: EntryArchiveRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/entries/{entry_id}/archive/query".format(
            entry_id=quote(str(entry_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = EntryArchiveResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = HTTPExceptionModel.from_dict(response.json())

        return response_400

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
) -> Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]:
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
    body: EntryArchiveRequest,
) -> Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]:
    """Get the archive for an entry by its id

     Returns a partial archive for the given `entry_id` based on the `required` specified
    in the body.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve archive data from.
        body (EntryArchiveRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    body: EntryArchiveRequest,
) -> EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError | None:
    """Get the archive for an entry by its id

     Returns a partial archive for the given `entry_id` based on the `required` specified
    in the body.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve archive data from.
        body (EntryArchiveRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        entry_id=entry_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    body: EntryArchiveRequest,
) -> Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]:
    """Get the archive for an entry by its id

     Returns a partial archive for the given `entry_id` based on the `required` specified
    in the body.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve archive data from.
        body (EntryArchiveRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    body: EntryArchiveRequest,
) -> EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError | None:
    """Get the archive for an entry by its id

     Returns a partial archive for the given `entry_id` based on the `required` specified
    in the body.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve archive data from.
        body (EntryArchiveRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        EntryArchiveResponse | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            entry_id=entry_id,
            client=client,
            body=body,
        )
    ).parsed
