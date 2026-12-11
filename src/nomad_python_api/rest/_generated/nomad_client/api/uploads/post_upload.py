from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.body_post_upload_uploads_post import BodyPostUploadUploadsPost
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.upload_proc_data_response import UploadProcDataResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: BodyPostUploadUploadsPost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    example_upload_id: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    upload_name: None | str | Unset = UNSET,
    embargo_length: int | Unset = 0,
    publish_directly: bool | None | Unset = UNSET,
    auto_decompress: bool | Unset = True,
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

    json_example_upload_id: None | str | Unset
    if isinstance(example_upload_id, Unset):
        json_example_upload_id = UNSET
    else:
        json_example_upload_id = example_upload_id
    params["example_upload_id"] = json_example_upload_id

    json_file_name: None | str | Unset
    if isinstance(file_name, Unset):
        json_file_name = UNSET
    else:
        json_file_name = file_name
    params["file_name"] = json_file_name

    json_upload_name: None | str | Unset
    if isinstance(upload_name, Unset):
        json_upload_name = UNSET
    else:
        json_upload_name = upload_name
    params["upload_name"] = json_upload_name

    params["embargo_length"] = embargo_length

    json_publish_directly: bool | None | Unset
    if isinstance(publish_directly, Unset):
        json_publish_directly = UNSET
    else:
        json_publish_directly = publish_directly
    params["publish_directly"] = json_publish_directly

    params["auto_decompress"] = auto_decompress

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/uploads",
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
    body: BodyPostUploadUploadsPost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    example_upload_id: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    upload_name: None | str | Unset = UNSET,
    embargo_length: int | Unset = 0,
    publish_directly: bool | None | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    r"""Submit a new upload

     Creates a new, empty upload and, optionally, uploads one or more files to it. If zip or
    tar files are uploaded, they will first be extracted, then added.

    It is recommended to give the upload itself a descriptive `upload_name`. If not specified,
    and a single file is provided, `upload_name` will be set to the name of this file. The
    `upload_name` can also be edited afterwards (as long as the upload is not published).

    There are two basic ways to upload files: in the multipart-formdata or streaming the
    file data in the http body. Both are supported. Note, however, that the second method
    only allows the upload of a single file, and that it does not transfer a filename. If a
    transfer is made using method 2, you can specify the query argument `file_name` to name it.
    This *needs* to be specified when using method 2, unless you are uploading a zip file
    (for zip files the names don't matter since they are extracted).

    Example `curl` commands for creating an upload and uploading a file:

    Method 1: multipart/formdata

        curl -X 'POST' \"url\" -F file=@local_file

    Method 2: streaming data

        curl -X 'POST' \"url?file_name=filename\" -T local_file

    Authentication is required. This can either be done using the regular bearer token,
    or using the simplified upload token. To use the simplified upload token, just
    specify it as a header, i.e.

        curl -H 'Upload-Token: ABC.XYZ' -X 'POST' \"url\"  ...

    Note, there is a limit on how many unpublished uploads a user can have. If exceeded,
    error code 400 will be returned.

    Args:
        local_path (None | str | Unset): Internal/Admin use only.
        example_upload_id (None | str | Unset): If provided, instantiates a new upload from the
            given example upload
            entry point id. You may use this parameter in combination with other
            file sources.
        file_name (None | str | Unset): Specifies the name of the file, when using method 2.
        upload_name (None | str | Unset): A human readable name for the upload.
        embargo_length (int | Unset): The requested embargo length, in months, if any (0-36).
            Default: 0.
        publish_directly (bool | None | Unset): If the upload should be published directly. False
            by default.
        auto_decompress (bool | Unset): Automatically decompress uploaded files upon receiving
            (ZIP or TAR). True by default. Default: True.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPostUploadUploadsPost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        body=body,
        local_path=local_path,
        example_upload_id=example_upload_id,
        file_name=file_name,
        upload_name=upload_name,
        embargo_length=embargo_length,
        publish_directly=publish_directly,
        auto_decompress=auto_decompress,
        upload_token=upload_token,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    body: BodyPostUploadUploadsPost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    example_upload_id: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    upload_name: None | str | Unset = UNSET,
    embargo_length: int | Unset = 0,
    publish_directly: bool | None | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    r"""Submit a new upload

     Creates a new, empty upload and, optionally, uploads one or more files to it. If zip or
    tar files are uploaded, they will first be extracted, then added.

    It is recommended to give the upload itself a descriptive `upload_name`. If not specified,
    and a single file is provided, `upload_name` will be set to the name of this file. The
    `upload_name` can also be edited afterwards (as long as the upload is not published).

    There are two basic ways to upload files: in the multipart-formdata or streaming the
    file data in the http body. Both are supported. Note, however, that the second method
    only allows the upload of a single file, and that it does not transfer a filename. If a
    transfer is made using method 2, you can specify the query argument `file_name` to name it.
    This *needs* to be specified when using method 2, unless you are uploading a zip file
    (for zip files the names don't matter since they are extracted).

    Example `curl` commands for creating an upload and uploading a file:

    Method 1: multipart/formdata

        curl -X 'POST' \"url\" -F file=@local_file

    Method 2: streaming data

        curl -X 'POST' \"url?file_name=filename\" -T local_file

    Authentication is required. This can either be done using the regular bearer token,
    or using the simplified upload token. To use the simplified upload token, just
    specify it as a header, i.e.

        curl -H 'Upload-Token: ABC.XYZ' -X 'POST' \"url\"  ...

    Note, there is a limit on how many unpublished uploads a user can have. If exceeded,
    error code 400 will be returned.

    Args:
        local_path (None | str | Unset): Internal/Admin use only.
        example_upload_id (None | str | Unset): If provided, instantiates a new upload from the
            given example upload
            entry point id. You may use this parameter in combination with other
            file sources.
        file_name (None | str | Unset): Specifies the name of the file, when using method 2.
        upload_name (None | str | Unset): A human readable name for the upload.
        embargo_length (int | Unset): The requested embargo length, in months, if any (0-36).
            Default: 0.
        publish_directly (bool | None | Unset): If the upload should be published directly. False
            by default.
        auto_decompress (bool | Unset): Automatically decompress uploaded files upon receiving
            (ZIP or TAR). True by default. Default: True.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPostUploadUploadsPost | Unset):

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
        example_upload_id=example_upload_id,
        file_name=file_name,
        upload_name=upload_name,
        embargo_length=embargo_length,
        publish_directly=publish_directly,
        auto_decompress=auto_decompress,
        upload_token=upload_token,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: BodyPostUploadUploadsPost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    example_upload_id: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    upload_name: None | str | Unset = UNSET,
    embargo_length: int | Unset = 0,
    publish_directly: bool | None | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]:
    r"""Submit a new upload

     Creates a new, empty upload and, optionally, uploads one or more files to it. If zip or
    tar files are uploaded, they will first be extracted, then added.

    It is recommended to give the upload itself a descriptive `upload_name`. If not specified,
    and a single file is provided, `upload_name` will be set to the name of this file. The
    `upload_name` can also be edited afterwards (as long as the upload is not published).

    There are two basic ways to upload files: in the multipart-formdata or streaming the
    file data in the http body. Both are supported. Note, however, that the second method
    only allows the upload of a single file, and that it does not transfer a filename. If a
    transfer is made using method 2, you can specify the query argument `file_name` to name it.
    This *needs* to be specified when using method 2, unless you are uploading a zip file
    (for zip files the names don't matter since they are extracted).

    Example `curl` commands for creating an upload and uploading a file:

    Method 1: multipart/formdata

        curl -X 'POST' \"url\" -F file=@local_file

    Method 2: streaming data

        curl -X 'POST' \"url?file_name=filename\" -T local_file

    Authentication is required. This can either be done using the regular bearer token,
    or using the simplified upload token. To use the simplified upload token, just
    specify it as a header, i.e.

        curl -H 'Upload-Token: ABC.XYZ' -X 'POST' \"url\"  ...

    Note, there is a limit on how many unpublished uploads a user can have. If exceeded,
    error code 400 will be returned.

    Args:
        local_path (None | str | Unset): Internal/Admin use only.
        example_upload_id (None | str | Unset): If provided, instantiates a new upload from the
            given example upload
            entry point id. You may use this parameter in combination with other
            file sources.
        file_name (None | str | Unset): Specifies the name of the file, when using method 2.
        upload_name (None | str | Unset): A human readable name for the upload.
        embargo_length (int | Unset): The requested embargo length, in months, if any (0-36).
            Default: 0.
        publish_directly (bool | None | Unset): If the upload should be published directly. False
            by default.
        auto_decompress (bool | Unset): Automatically decompress uploaded files upon receiving
            (ZIP or TAR). True by default. Default: True.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPostUploadUploadsPost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse]
    """

    kwargs = _get_kwargs(
        body=body,
        local_path=local_path,
        example_upload_id=example_upload_id,
        file_name=file_name,
        upload_name=upload_name,
        embargo_length=embargo_length,
        publish_directly=publish_directly,
        auto_decompress=auto_decompress,
        upload_token=upload_token,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: BodyPostUploadUploadsPost | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    example_upload_id: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    upload_name: None | str | Unset = UNSET,
    embargo_length: int | Unset = 0,
    publish_directly: bool | None | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | UploadProcDataResponse | None:
    r"""Submit a new upload

     Creates a new, empty upload and, optionally, uploads one or more files to it. If zip or
    tar files are uploaded, they will first be extracted, then added.

    It is recommended to give the upload itself a descriptive `upload_name`. If not specified,
    and a single file is provided, `upload_name` will be set to the name of this file. The
    `upload_name` can also be edited afterwards (as long as the upload is not published).

    There are two basic ways to upload files: in the multipart-formdata or streaming the
    file data in the http body. Both are supported. Note, however, that the second method
    only allows the upload of a single file, and that it does not transfer a filename. If a
    transfer is made using method 2, you can specify the query argument `file_name` to name it.
    This *needs* to be specified when using method 2, unless you are uploading a zip file
    (for zip files the names don't matter since they are extracted).

    Example `curl` commands for creating an upload and uploading a file:

    Method 1: multipart/formdata

        curl -X 'POST' \"url\" -F file=@local_file

    Method 2: streaming data

        curl -X 'POST' \"url?file_name=filename\" -T local_file

    Authentication is required. This can either be done using the regular bearer token,
    or using the simplified upload token. To use the simplified upload token, just
    specify it as a header, i.e.

        curl -H 'Upload-Token: ABC.XYZ' -X 'POST' \"url\"  ...

    Note, there is a limit on how many unpublished uploads a user can have. If exceeded,
    error code 400 will be returned.

    Args:
        local_path (None | str | Unset): Internal/Admin use only.
        example_upload_id (None | str | Unset): If provided, instantiates a new upload from the
            given example upload
            entry point id. You may use this parameter in combination with other
            file sources.
        file_name (None | str | Unset): Specifies the name of the file, when using method 2.
        upload_name (None | str | Unset): A human readable name for the upload.
        embargo_length (int | Unset): The requested embargo length, in months, if any (0-36).
            Default: 0.
        publish_directly (bool | None | Unset): If the upload should be published directly. False
            by default.
        auto_decompress (bool | Unset): Automatically decompress uploaded files upon receiving
            (ZIP or TAR). True by default. Default: True.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPostUploadUploadsPost | Unset):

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
            example_upload_id=example_upload_id,
            file_name=file_name,
            upload_name=upload_name,
            embargo_length=embargo_length,
            publish_directly=publish_directly,
            auto_decompress=auto_decompress,
            upload_token=upload_token,
        )
    ).parsed
