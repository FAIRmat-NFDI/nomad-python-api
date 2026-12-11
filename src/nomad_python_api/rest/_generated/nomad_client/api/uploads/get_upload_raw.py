from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import Response


def _get_kwargs(
    upload_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/uploads/{upload_id}/raw".format(
            upload_id=quote(str(upload_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = cast(Any, None)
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
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    upload_id: str,
    *,
    client: AuthenticatedClient,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Downloads the published upload .zip file with all the raw files of the upload.

     NOMAD manages the raw files of published uploads as a .zip file. This endpoint
    allows to download it. While the outcome is similar to using `/uploads/<upload_id>/raw/`
    which creates a .zip file on the fly, this endpoint is more efficient
    because it simply streams an already existing .zip file. On the other hand, this
    endpoint is only available for published uploads and does not allow to selectively
    filter the files.

    Args:
        upload_id (str): The unique id of the upload.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    upload_id: str,
    *,
    client: AuthenticatedClient,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Downloads the published upload .zip file with all the raw files of the upload.

     NOMAD manages the raw files of published uploads as a .zip file. This endpoint
    allows to download it. While the outcome is similar to using `/uploads/<upload_id>/raw/`
    which creates a .zip file on the fly, this endpoint is more efficient
    because it simply streams an already existing .zip file. On the other hand, this
    endpoint is only available for published uploads and does not allow to selectively
    filter the files.

    Args:
        upload_id (str): The unique id of the upload.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        upload_id=upload_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    *,
    client: AuthenticatedClient,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Downloads the published upload .zip file with all the raw files of the upload.

     NOMAD manages the raw files of published uploads as a .zip file. This endpoint
    allows to download it. While the outcome is similar to using `/uploads/<upload_id>/raw/`
    which creates a .zip file on the fly, this endpoint is more efficient
    because it simply streams an already existing .zip file. On the other hand, this
    endpoint is only available for published uploads and does not allow to selectively
    filter the files.

    Args:
        upload_id (str): The unique id of the upload.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    *,
    client: AuthenticatedClient,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Downloads the published upload .zip file with all the raw files of the upload.

     NOMAD manages the raw files of published uploads as a .zip file. This endpoint
    allows to download it. While the outcome is similar to using `/uploads/<upload_id>/raw/`
    which creates a .zip file on the fly, this endpoint is more efficient
    because it simply streams an already existing .zip file. On the other hand, this
    endpoint is only available for published uploads and does not allow to selectively
    filter the files.

    Args:
        upload_id (str): The unique id of the upload.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            client=client,
        )
    ).parsed
