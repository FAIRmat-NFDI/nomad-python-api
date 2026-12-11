from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    action_instance_id: str,
    *,
    stream: bool | Unset = False,
    offset_lines: int | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["stream"] = stream

    json_offset_lines: int | None | Unset
    if isinstance(offset_lines, Unset):
        json_offset_lines = UNSET
    else:
        json_offset_lines = offset_lines
    params["offset_lines"] = json_offset_lines

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/actions/{action_instance_id}/logs".format(
            action_instance_id=quote(str(action_instance_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = response.json()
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
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
    stream: bool | Unset = False,
    offset_lines: int | None | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Get action logs

     Retrieves the logs for a specific action instance as a plain text file or stream.

    Args:
        action_instance_id (str):
        stream (bool | Unset):  Default: False.
        offset_lines (int | None | Unset): Line offset for log retrieval. Negative values tail
            from EOF.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        action_instance_id=action_instance_id,
        stream=stream,
        offset_lines=offset_lines,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
    stream: bool | Unset = False,
    offset_lines: int | None | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Get action logs

     Retrieves the logs for a specific action instance as a plain text file or stream.

    Args:
        action_instance_id (str):
        stream (bool | Unset):  Default: False.
        offset_lines (int | None | Unset): Line offset for log retrieval. Negative values tail
            from EOF.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        action_instance_id=action_instance_id,
        client=client,
        stream=stream,
        offset_lines=offset_lines,
    ).parsed


async def asyncio_detailed(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
    stream: bool | Unset = False,
    offset_lines: int | None | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Get action logs

     Retrieves the logs for a specific action instance as a plain text file or stream.

    Args:
        action_instance_id (str):
        stream (bool | Unset):  Default: False.
        offset_lines (int | None | Unset): Line offset for log retrieval. Negative values tail
            from EOF.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        action_instance_id=action_instance_id,
        stream=stream,
        offset_lines=offset_lines,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    action_instance_id: str,
    *,
    client: AuthenticatedClient,
    stream: bool | Unset = False,
    offset_lines: int | None | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Get action logs

     Retrieves the logs for a specific action instance as a plain text file or stream.

    Args:
        action_instance_id (str):
        stream (bool | Unset):  Default: False.
        offset_lines (int | None | Unset): Line offset for log retrieval. Negative values tail
            from EOF.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            action_instance_id=action_instance_id,
            client=client,
            stream=stream,
            offset_lines=offset_lines,
        )
    ).parsed
