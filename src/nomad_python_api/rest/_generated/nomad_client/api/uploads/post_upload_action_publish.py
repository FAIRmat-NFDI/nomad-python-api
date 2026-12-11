from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.upload_proc_data_response import UploadProcDataResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    upload_id: str,
    *,
    embargo_length: int | None | Unset = UNSET,
    to_central_nomad: bool | Unset = False,
    wait_for_processing: bool | Unset = True,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_embargo_length: int | None | Unset
    if isinstance(embargo_length, Unset):
        json_embargo_length = UNSET
    else:
        json_embargo_length = embargo_length
    params["embargo_length"] = json_embargo_length

    params["to_central_nomad"] = to_central_nomad

    params["wait_for_processing"] = wait_for_processing

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/uploads/{upload_id}/action/publish".format(
            upload_id=quote(str(upload_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    if response.status_code == 200:
        response_200 = UploadProcDataResponse.from_dict(response.json())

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
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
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
    embargo_length: int | None | Unset = UNSET,
    to_central_nomad: bool | Unset = False,
    wait_for_processing: bool | Unset = True,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Publish an upload

     Publishes an upload. The upload cannot be modified after this point (except for special
    cases, like when lifting the embargo prematurely, and by admins). After the upload is
    published and the embargo period (if any) is expired, the generated archive entries
    will be publicly visible.

    Args:
        upload_id (str): The unique id of the upload to publish.
        embargo_length (int | None | Unset): If provided, updates the embargo length of the
            upload. The value should
            be between 0 and 36 months. 0 means no embargo.
        to_central_nomad (bool | Unset): DEPRECATED
            To publish to an external oasis or to the central nomad you can use the new entpoint
            /uploads/{upload_id}/action/transfer.
                 Default: False.
        wait_for_processing (bool | Unset): Waits for the processing to complete and return
            information about the outcome in the response (**USE WITH CARE**). Default: True.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        embargo_length=embargo_length,
        to_central_nomad=to_central_nomad,
        wait_for_processing=wait_for_processing,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    embargo_length: int | None | Unset = UNSET,
    to_central_nomad: bool | Unset = False,
    wait_for_processing: bool | Unset = True,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Publish an upload

     Publishes an upload. The upload cannot be modified after this point (except for special
    cases, like when lifting the embargo prematurely, and by admins). After the upload is
    published and the embargo period (if any) is expired, the generated archive entries
    will be publicly visible.

    Args:
        upload_id (str): The unique id of the upload to publish.
        embargo_length (int | None | Unset): If provided, updates the embargo length of the
            upload. The value should
            be between 0 and 36 months. 0 means no embargo.
        to_central_nomad (bool | Unset): DEPRECATED
            To publish to an external oasis or to the central nomad you can use the new entpoint
            /uploads/{upload_id}/action/transfer.
                 Default: False.
        wait_for_processing (bool | Unset): Waits for the processing to complete and return
            information about the outcome in the response (**USE WITH CARE**). Default: True.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse
    """

    return sync_detailed(
        upload_id=upload_id,
        client=client,
        embargo_length=embargo_length,
        to_central_nomad=to_central_nomad,
        wait_for_processing=wait_for_processing,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    embargo_length: int | None | Unset = UNSET,
    to_central_nomad: bool | Unset = False,
    wait_for_processing: bool | Unset = True,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Publish an upload

     Publishes an upload. The upload cannot be modified after this point (except for special
    cases, like when lifting the embargo prematurely, and by admins). After the upload is
    published and the embargo period (if any) is expired, the generated archive entries
    will be publicly visible.

    Args:
        upload_id (str): The unique id of the upload to publish.
        embargo_length (int | None | Unset): If provided, updates the embargo length of the
            upload. The value should
            be between 0 and 36 months. 0 means no embargo.
        to_central_nomad (bool | Unset): DEPRECATED
            To publish to an external oasis or to the central nomad you can use the new entpoint
            /uploads/{upload_id}/action/transfer.
                 Default: False.
        wait_for_processing (bool | Unset): Waits for the processing to complete and return
            information about the outcome in the response (**USE WITH CARE**). Default: True.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        embargo_length=embargo_length,
        to_central_nomad=to_central_nomad,
        wait_for_processing=wait_for_processing,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    *,
    client: AuthenticatedClient,
    embargo_length: int | None | Unset = UNSET,
    to_central_nomad: bool | Unset = False,
    wait_for_processing: bool | Unset = True,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Publish an upload

     Publishes an upload. The upload cannot be modified after this point (except for special
    cases, like when lifting the embargo prematurely, and by admins). After the upload is
    published and the embargo period (if any) is expired, the generated archive entries
    will be publicly visible.

    Args:
        upload_id (str): The unique id of the upload to publish.
        embargo_length (int | None | Unset): If provided, updates the embargo length of the
            upload. The value should
            be between 0 and 36 months. 0 means no embargo.
        to_central_nomad (bool | Unset): DEPRECATED
            To publish to an external oasis or to the central nomad you can use the new entpoint
            /uploads/{upload_id}/action/transfer.
                 Default: False.
        wait_for_processing (bool | Unset): Waits for the processing to complete and return
            information about the outcome in the response (**USE WITH CARE**). Default: True.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            client=client,
            embargo_length=embargo_length,
            to_central_nomad=to_central_nomad,
            wait_for_processing=wait_for_processing,
        )
    ).parsed
