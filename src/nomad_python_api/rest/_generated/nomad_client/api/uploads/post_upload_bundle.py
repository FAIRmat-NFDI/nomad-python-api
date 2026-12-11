from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.body_post_upload_bundle_uploads_bundle_post import (
    BodyPostUploadBundleUploadsBundlePost,
)
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.upload_proc_data_response import UploadProcDataResponse
from ...models.upload_transfer_format import (
    UploadTransferFormat,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: BodyPostUploadBundleUploadsBundlePost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    format_: UploadTransferFormat | Unset = UNSET,
    embargo_length: int | None | Unset = UNSET,
    include_raw_files: bool | None | Unset = UNSET,
    include_archive_files: bool | None | Unset = UNSET,
    include_datasets: bool | None | Unset = UNSET,
    include_bundle_info: bool | None | Unset = UNSET,
    keep_original_timestamps: bool | None | Unset = UNSET,
    set_from_oasis: bool | None | Unset = UNSET,
    trigger_processing: bool | None | Unset = UNSET,
    upload_token: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(upload_token, Unset):
        headers["Upload-Token"] = upload_token

    params: dict[str, Any] = {}

    json_local_path: None | str | Unset
    if isinstance(local_path, Unset):
        json_local_path = UNSET
    else:
        json_local_path = local_path
    params["local_path"] = json_local_path

    json_format_: str | Unset = UNSET
    if not isinstance(format_, Unset):
        json_format_ = format_

    params["format"] = json_format_

    json_embargo_length: int | None | Unset
    if isinstance(embargo_length, Unset):
        json_embargo_length = UNSET
    else:
        json_embargo_length = embargo_length
    params["embargo_length"] = json_embargo_length

    json_include_raw_files: bool | None | Unset
    if isinstance(include_raw_files, Unset):
        json_include_raw_files = UNSET
    else:
        json_include_raw_files = include_raw_files
    params["include_raw_files"] = json_include_raw_files

    json_include_archive_files: bool | None | Unset
    if isinstance(include_archive_files, Unset):
        json_include_archive_files = UNSET
    else:
        json_include_archive_files = include_archive_files
    params["include_archive_files"] = json_include_archive_files

    json_include_datasets: bool | None | Unset
    if isinstance(include_datasets, Unset):
        json_include_datasets = UNSET
    else:
        json_include_datasets = include_datasets
    params["include_datasets"] = json_include_datasets

    json_include_bundle_info: bool | None | Unset
    if isinstance(include_bundle_info, Unset):
        json_include_bundle_info = UNSET
    else:
        json_include_bundle_info = include_bundle_info
    params["include_bundle_info"] = json_include_bundle_info

    json_keep_original_timestamps: bool | None | Unset
    if isinstance(keep_original_timestamps, Unset):
        json_keep_original_timestamps = UNSET
    else:
        json_keep_original_timestamps = keep_original_timestamps
    params["keep_original_timestamps"] = json_keep_original_timestamps

    json_set_from_oasis: bool | None | Unset
    if isinstance(set_from_oasis, Unset):
        json_set_from_oasis = UNSET
    else:
        json_set_from_oasis = set_from_oasis
    params["set_from_oasis"] = json_set_from_oasis

    json_trigger_processing: bool | None | Unset
    if isinstance(trigger_processing, Unset):
        json_trigger_processing = UNSET
    else:
        json_trigger_processing = trigger_processing
    params["trigger_processing"] = json_trigger_processing

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/uploads/bundle",
        "params": params,
    }

    if not isinstance(body, Unset):
        _kwargs["files"] = body.to_multipart()

    _kwargs["headers"] = headers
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
    *,
    client: AuthenticatedClient,
    body: BodyPostUploadBundleUploadsBundlePost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    format_: UploadTransferFormat | Unset = UNSET,
    embargo_length: int | None | Unset = UNSET,
    include_raw_files: bool | None | Unset = UNSET,
    include_archive_files: bool | None | Unset = UNSET,
    include_datasets: bool | None | Unset = UNSET,
    include_bundle_info: bool | None | Unset = UNSET,
    keep_original_timestamps: bool | None | Unset = UNSET,
    set_from_oasis: bool | None | Unset = UNSET,
    trigger_processing: bool | None | Unset = UNSET,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Posts an *upload bundle* to this NOMAD deployment.

     Posts an *upload bundle* to this NOMAD deployment. An upload bundle is a file bundle which
    can be used to export and import uploads between different NOMAD installations. The
    endpoint expects an upload bundle attached as a zipfile.

    **NOTE:** This endpoint is restricted to admin users and oasis admins. Further, all
    settings except `embargo_length` requires an admin user to change (these settings
    have default values specified by the system configuration).

    There are two basic ways to upload files: using multipart-formdata or streaming the
    file data in the HTTP request body. Both are supported. See the POST `uploads` endpoint for
    examples of `curl` commands for uploading files.

    Args:
        local_path (None | str | Unset): Internal/Admin use only.
        format_ (UploadTransferFormat | Unset):
        embargo_length (int | None | Unset): The embargo period for the imported project. Uses the
            bundle value if omitted.
        include_raw_files (bool | None | Unset): Import raw files. Only administrators can
            override the deployment default.
        include_archive_files (bool | None | Unset): Import processed archives. Only
            administrators can override the deployment default.
        include_datasets (bool | None | Unset): Import dataset references. Only administrators can
            override the deployment default.
        include_bundle_info (bool | None | Unset): Keep the bundle information file. Only
            administrators can override the deployment default.
        keep_original_timestamps (bool | None | Unset): Keep original upload, entry, and
            publication timestamps. Only administrators can override the deployment default.
        set_from_oasis (bool | None | Unset): Set the source Oasis metadata. Only administrators
            can override the deployment default.
        trigger_processing (bool | None | Unset): Process the project after import. Only
            administrators can override the deployment default.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPostUploadBundleUploadsBundlePost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        body=body,
        local_path=local_path,
        format_=format_,
        embargo_length=embargo_length,
        include_raw_files=include_raw_files,
        include_archive_files=include_archive_files,
        include_datasets=include_datasets,
        include_bundle_info=include_bundle_info,
        keep_original_timestamps=keep_original_timestamps,
        set_from_oasis=set_from_oasis,
        trigger_processing=trigger_processing,
        upload_token=upload_token,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    body: BodyPostUploadBundleUploadsBundlePost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    format_: UploadTransferFormat | Unset = UNSET,
    embargo_length: int | None | Unset = UNSET,
    include_raw_files: bool | None | Unset = UNSET,
    include_archive_files: bool | None | Unset = UNSET,
    include_datasets: bool | None | Unset = UNSET,
    include_bundle_info: bool | None | Unset = UNSET,
    keep_original_timestamps: bool | None | Unset = UNSET,
    set_from_oasis: bool | None | Unset = UNSET,
    trigger_processing: bool | None | Unset = UNSET,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Posts an *upload bundle* to this NOMAD deployment.

     Posts an *upload bundle* to this NOMAD deployment. An upload bundle is a file bundle which
    can be used to export and import uploads between different NOMAD installations. The
    endpoint expects an upload bundle attached as a zipfile.

    **NOTE:** This endpoint is restricted to admin users and oasis admins. Further, all
    settings except `embargo_length` requires an admin user to change (these settings
    have default values specified by the system configuration).

    There are two basic ways to upload files: using multipart-formdata or streaming the
    file data in the HTTP request body. Both are supported. See the POST `uploads` endpoint for
    examples of `curl` commands for uploading files.

    Args:
        local_path (None | str | Unset): Internal/Admin use only.
        format_ (UploadTransferFormat | Unset):
        embargo_length (int | None | Unset): The embargo period for the imported project. Uses the
            bundle value if omitted.
        include_raw_files (bool | None | Unset): Import raw files. Only administrators can
            override the deployment default.
        include_archive_files (bool | None | Unset): Import processed archives. Only
            administrators can override the deployment default.
        include_datasets (bool | None | Unset): Import dataset references. Only administrators can
            override the deployment default.
        include_bundle_info (bool | None | Unset): Keep the bundle information file. Only
            administrators can override the deployment default.
        keep_original_timestamps (bool | None | Unset): Keep original upload, entry, and
            publication timestamps. Only administrators can override the deployment default.
        set_from_oasis (bool | None | Unset): Set the source Oasis metadata. Only administrators
            can override the deployment default.
        trigger_processing (bool | None | Unset): Process the project after import. Only
            administrators can override the deployment default.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPostUploadBundleUploadsBundlePost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse
    """

    return sync_detailed(
        client=client,
        body=body,
        local_path=local_path,
        format_=format_,
        embargo_length=embargo_length,
        include_raw_files=include_raw_files,
        include_archive_files=include_archive_files,
        include_datasets=include_datasets,
        include_bundle_info=include_bundle_info,
        keep_original_timestamps=keep_original_timestamps,
        set_from_oasis=set_from_oasis,
        trigger_processing=trigger_processing,
        upload_token=upload_token,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: BodyPostUploadBundleUploadsBundlePost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    format_: UploadTransferFormat | Unset = UNSET,
    embargo_length: int | None | Unset = UNSET,
    include_raw_files: bool | None | Unset = UNSET,
    include_archive_files: bool | None | Unset = UNSET,
    include_datasets: bool | None | Unset = UNSET,
    include_bundle_info: bool | None | Unset = UNSET,
    keep_original_timestamps: bool | None | Unset = UNSET,
    set_from_oasis: bool | None | Unset = UNSET,
    trigger_processing: bool | None | Unset = UNSET,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    """Posts an *upload bundle* to this NOMAD deployment.

     Posts an *upload bundle* to this NOMAD deployment. An upload bundle is a file bundle which
    can be used to export and import uploads between different NOMAD installations. The
    endpoint expects an upload bundle attached as a zipfile.

    **NOTE:** This endpoint is restricted to admin users and oasis admins. Further, all
    settings except `embargo_length` requires an admin user to change (these settings
    have default values specified by the system configuration).

    There are two basic ways to upload files: using multipart-formdata or streaming the
    file data in the HTTP request body. Both are supported. See the POST `uploads` endpoint for
    examples of `curl` commands for uploading files.

    Args:
        local_path (None | str | Unset): Internal/Admin use only.
        format_ (UploadTransferFormat | Unset):
        embargo_length (int | None | Unset): The embargo period for the imported project. Uses the
            bundle value if omitted.
        include_raw_files (bool | None | Unset): Import raw files. Only administrators can
            override the deployment default.
        include_archive_files (bool | None | Unset): Import processed archives. Only
            administrators can override the deployment default.
        include_datasets (bool | None | Unset): Import dataset references. Only administrators can
            override the deployment default.
        include_bundle_info (bool | None | Unset): Keep the bundle information file. Only
            administrators can override the deployment default.
        keep_original_timestamps (bool | None | Unset): Keep original upload, entry, and
            publication timestamps. Only administrators can override the deployment default.
        set_from_oasis (bool | None | Unset): Set the source Oasis metadata. Only administrators
            can override the deployment default.
        trigger_processing (bool | None | Unset): Process the project after import. Only
            administrators can override the deployment default.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPostUploadBundleUploadsBundlePost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        body=body,
        local_path=local_path,
        format_=format_,
        embargo_length=embargo_length,
        include_raw_files=include_raw_files,
        include_archive_files=include_archive_files,
        include_datasets=include_datasets,
        include_bundle_info=include_bundle_info,
        keep_original_timestamps=keep_original_timestamps,
        set_from_oasis=set_from_oasis,
        trigger_processing=trigger_processing,
        upload_token=upload_token,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: BodyPostUploadBundleUploadsBundlePost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    format_: UploadTransferFormat | Unset = UNSET,
    embargo_length: int | None | Unset = UNSET,
    include_raw_files: bool | None | Unset = UNSET,
    include_archive_files: bool | None | Unset = UNSET,
    include_datasets: bool | None | Unset = UNSET,
    include_bundle_info: bool | None | Unset = UNSET,
    keep_original_timestamps: bool | None | Unset = UNSET,
    set_from_oasis: bool | None | Unset = UNSET,
    trigger_processing: bool | None | Unset = UNSET,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    """Posts an *upload bundle* to this NOMAD deployment.

     Posts an *upload bundle* to this NOMAD deployment. An upload bundle is a file bundle which
    can be used to export and import uploads between different NOMAD installations. The
    endpoint expects an upload bundle attached as a zipfile.

    **NOTE:** This endpoint is restricted to admin users and oasis admins. Further, all
    settings except `embargo_length` requires an admin user to change (these settings
    have default values specified by the system configuration).

    There are two basic ways to upload files: using multipart-formdata or streaming the
    file data in the HTTP request body. Both are supported. See the POST `uploads` endpoint for
    examples of `curl` commands for uploading files.

    Args:
        local_path (None | str | Unset): Internal/Admin use only.
        format_ (UploadTransferFormat | Unset):
        embargo_length (int | None | Unset): The embargo period for the imported project. Uses the
            bundle value if omitted.
        include_raw_files (bool | None | Unset): Import raw files. Only administrators can
            override the deployment default.
        include_archive_files (bool | None | Unset): Import processed archives. Only
            administrators can override the deployment default.
        include_datasets (bool | None | Unset): Import dataset references. Only administrators can
            override the deployment default.
        include_bundle_info (bool | None | Unset): Keep the bundle information file. Only
            administrators can override the deployment default.
        keep_original_timestamps (bool | None | Unset): Keep original upload, entry, and
            publication timestamps. Only administrators can override the deployment default.
        set_from_oasis (bool | None | Unset): Set the source Oasis metadata. Only administrators
            can override the deployment default.
        trigger_processing (bool | None | Unset): Process the project after import. Only
            administrators can override the deployment default.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPostUploadBundleUploadsBundlePost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            local_path=local_path,
            format_=format_,
            embargo_length=embargo_length,
            include_raw_files=include_raw_files,
            include_archive_files=include_archive_files,
            include_datasets=include_datasets,
            include_bundle_info=include_bundle_info,
            keep_original_timestamps=keep_original_timestamps,
            set_from_oasis=set_from_oasis,
            trigger_processing=trigger_processing,
            upload_token=upload_token,
        )
    ).parsed
