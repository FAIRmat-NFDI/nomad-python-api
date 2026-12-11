from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.format_enum import FormatEnum
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.wrap_mode_enum import WrapModeEnum
from ...types import UNSET, Response, Unset


def _get_kwargs(
    entry_id: str,
    *,
    path: str,
    format_: FormatEnum | Unset = UNSET,
    wrap_mode: WrapModeEnum | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["path"] = path

    json_format_: str | Unset = UNSET
    if not isinstance(format_, Unset):
        json_format_ = format_

    params["format"] = json_format_

    json_wrap_mode: str | Unset = UNSET
    if not isinstance(wrap_mode, Unset):
        json_wrap_mode = wrap_mode

    params["wrap_mode"] = json_wrap_mode

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/systems/{entry_id}".format(
            entry_id=quote(str(entry_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = cast(Any, None)
        return response_200

    if response.status_code == 404:
        response_404 = HTTPExceptionModel.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if response.status_code == 500:
        response_500 = HTTPExceptionModel.from_dict(response.json())

        return response_500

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
    entry_id: str,
    *,
    client: AuthenticatedClient,
    path: str,
    format_: FormatEnum | Unset = UNSET,
    wrap_mode: WrapModeEnum | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Build and retrieve an atomistic structure file from data within an entry.

     Build and retrieve a structure file containing an atomistic system stored
    within an entry.

    All length dimensions in the structure files are in Ångstroms (=1e-10 meter).

    Note that some formats are more restricted and cannot fully
    describe certains kinds of systems. For examples some entries within NOMAD
    do not contain a unit cell (e.g. molecules), whereas some formats require it
    to be present.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve archive data from.
        path (str): Path to a NOMAD System inside the archive. The targeted path should
            point to a system in `run.system` or `results.material.topology`.
            The following path types are supported:

            - `run/0/system/0`: Path to system in `run.system`
            - `results/material/topology/0`: Path to system in `results.material.topology`
            - `run/0/system/-1`: Negative indices are supported.
        format_ (FormatEnum | Unset):
        wrap_mode (WrapModeEnum | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        path=path,
        format_=format_,
        wrap_mode=wrap_mode,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    path: str,
    format_: FormatEnum | Unset = UNSET,
    wrap_mode: WrapModeEnum | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Build and retrieve an atomistic structure file from data within an entry.

     Build and retrieve a structure file containing an atomistic system stored
    within an entry.

    All length dimensions in the structure files are in Ångstroms (=1e-10 meter).

    Note that some formats are more restricted and cannot fully
    describe certains kinds of systems. For examples some entries within NOMAD
    do not contain a unit cell (e.g. molecules), whereas some formats require it
    to be present.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve archive data from.
        path (str): Path to a NOMAD System inside the archive. The targeted path should
            point to a system in `run.system` or `results.material.topology`.
            The following path types are supported:

            - `run/0/system/0`: Path to system in `run.system`
            - `results/material/topology/0`: Path to system in `results.material.topology`
            - `run/0/system/-1`: Negative indices are supported.
        format_ (FormatEnum | Unset):
        wrap_mode (WrapModeEnum | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        entry_id=entry_id,
        client=client,
        path=path,
        format_=format_,
        wrap_mode=wrap_mode,
    ).parsed


async def asyncio_detailed(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    path: str,
    format_: FormatEnum | Unset = UNSET,
    wrap_mode: WrapModeEnum | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Build and retrieve an atomistic structure file from data within an entry.

     Build and retrieve a structure file containing an atomistic system stored
    within an entry.

    All length dimensions in the structure files are in Ångstroms (=1e-10 meter).

    Note that some formats are more restricted and cannot fully
    describe certains kinds of systems. For examples some entries within NOMAD
    do not contain a unit cell (e.g. molecules), whereas some formats require it
    to be present.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve archive data from.
        path (str): Path to a NOMAD System inside the archive. The targeted path should
            point to a system in `run.system` or `results.material.topology`.
            The following path types are supported:

            - `run/0/system/0`: Path to system in `run.system`
            - `results/material/topology/0`: Path to system in `results.material.topology`
            - `run/0/system/-1`: Negative indices are supported.
        format_ (FormatEnum | Unset):
        wrap_mode (WrapModeEnum | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        entry_id=entry_id,
        path=path,
        format_=format_,
        wrap_mode=wrap_mode,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    entry_id: str,
    *,
    client: AuthenticatedClient,
    path: str,
    format_: FormatEnum | Unset = UNSET,
    wrap_mode: WrapModeEnum | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Build and retrieve an atomistic structure file from data within an entry.

     Build and retrieve a structure file containing an atomistic system stored
    within an entry.

    All length dimensions in the structure files are in Ångstroms (=1e-10 meter).

    Note that some formats are more restricted and cannot fully
    describe certains kinds of systems. For examples some entries within NOMAD
    do not contain a unit cell (e.g. molecules), whereas some formats require it
    to be present.

    Args:
        entry_id (str): The unique entry id of the entry to retrieve archive data from.
        path (str): Path to a NOMAD System inside the archive. The targeted path should
            point to a system in `run.system` or `results.material.topology`.
            The following path types are supported:

            - `run/0/system/0`: Path to system in `run.system`
            - `results/material/topology/0`: Path to system in `results.material.topology`
            - `run/0/system/-1`: Negative indices are supported.
        format_ (FormatEnum | Unset):
        wrap_mode (WrapModeEnum | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            entry_id=entry_id,
            client=client,
            path=path,
            format_=format_,
            wrap_mode=wrap_mode,
        )
    ).parsed
