from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.action_record_page import ActionRecordPage
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    page_size: int | Unset = 20,
    cursor: None | str | Unset = UNSET,
    upload_id: None | str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["page_size"] = page_size

    json_cursor: None | str | Unset
    if isinstance(cursor, Unset):
        json_cursor = UNSET
    else:
        json_cursor = cursor
    params["cursor"] = json_cursor

    json_upload_id: None | str | Unset
    if isinstance(upload_id, Unset):
        json_upload_id = UNSET
    else:
        json_upload_id = upload_id
    params["upload_id"] = json_upload_id

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/actions",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ActionRecordPage | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = ActionRecordPage.from_dict(response.json())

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
) -> Response[ActionRecordPage | HTTPExceptionModel | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    page_size: int | Unset = 20,
    cursor: None | str | Unset = UNSET,
    upload_id: None | str | Unset = UNSET,
) -> Response[ActionRecordPage | HTTPExceptionModel | HTTPValidationError]:
    """List actions of the authenticated user (paginated)

     Retrieves a paginated list of action instances initiated by the authenticated user. Results are
    ordered by creation time, newest first. Pass the returned ``next_cursor`` value as the ``cursor``
    query parameter to fetch the next page.

    Args:
        page_size (int | Unset): Number of action instances to return per page (1-100, default
            20). Default: 20.
        cursor (None | str | Unset): Opaque pagination cursor returned by the previous response as
            ``next_cursor``. Omit to start from the first (newest) page.
        upload_id (None | str | Unset): Optional upload ID to filter actions by.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ActionRecordPage | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        page_size=page_size,
        cursor=cursor,
        upload_id=upload_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    page_size: int | Unset = 20,
    cursor: None | str | Unset = UNSET,
    upload_id: None | str | Unset = UNSET,
) -> ActionRecordPage | HTTPExceptionModel | HTTPValidationError | None:
    """List actions of the authenticated user (paginated)

     Retrieves a paginated list of action instances initiated by the authenticated user. Results are
    ordered by creation time, newest first. Pass the returned ``next_cursor`` value as the ``cursor``
    query parameter to fetch the next page.

    Args:
        page_size (int | Unset): Number of action instances to return per page (1-100, default
            20). Default: 20.
        cursor (None | str | Unset): Opaque pagination cursor returned by the previous response as
            ``next_cursor``. Omit to start from the first (newest) page.
        upload_id (None | str | Unset): Optional upload ID to filter actions by.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ActionRecordPage | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        client=client,
        page_size=page_size,
        cursor=cursor,
        upload_id=upload_id,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    page_size: int | Unset = 20,
    cursor: None | str | Unset = UNSET,
    upload_id: None | str | Unset = UNSET,
) -> Response[ActionRecordPage | HTTPExceptionModel | HTTPValidationError]:
    """List actions of the authenticated user (paginated)

     Retrieves a paginated list of action instances initiated by the authenticated user. Results are
    ordered by creation time, newest first. Pass the returned ``next_cursor`` value as the ``cursor``
    query parameter to fetch the next page.

    Args:
        page_size (int | Unset): Number of action instances to return per page (1-100, default
            20). Default: 20.
        cursor (None | str | Unset): Opaque pagination cursor returned by the previous response as
            ``next_cursor``. Omit to start from the first (newest) page.
        upload_id (None | str | Unset): Optional upload ID to filter actions by.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ActionRecordPage | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        page_size=page_size,
        cursor=cursor,
        upload_id=upload_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    page_size: int | Unset = 20,
    cursor: None | str | Unset = UNSET,
    upload_id: None | str | Unset = UNSET,
) -> ActionRecordPage | HTTPExceptionModel | HTTPValidationError | None:
    """List actions of the authenticated user (paginated)

     Retrieves a paginated list of action instances initiated by the authenticated user. Results are
    ordered by creation time, newest first. Pass the returned ``next_cursor`` value as the ``cursor``
    query parameter to fetch the next page.

    Args:
        page_size (int | Unset): Number of action instances to return per page (1-100, default
            20). Default: 20.
        cursor (None | str | Unset): Opaque pagination cursor returned by the previous response as
            ``next_cursor``. Omit to start from the first (newest) page.
        upload_id (None | str | Unset): Optional upload ID to filter actions by.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ActionRecordPage | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            page_size=page_size,
            cursor=cursor,
            upload_id=upload_id,
        )
    ).parsed
