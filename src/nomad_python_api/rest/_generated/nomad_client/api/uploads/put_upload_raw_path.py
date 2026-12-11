from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.body_put_upload_raw_path_uploads_upload_id_raw_path_put import (
    BodyPutUploadRawPathUploadsUploadIdRawPathPut,
)
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.put_raw_file_response import PutRawFileResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    upload_id: str,
    path: str,
    *,
    body: BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    overwrite_if_exists: bool | Unset = True,
    copy_or_move: None | str | Unset = UNSET,
    copy_or_move_source_path: None | str | Unset = UNSET,
    wait_for_processing: bool | Unset = False,
    include_archive: bool | Unset = False,
    entry_hash: None | str | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    trigger_processing: bool | Unset = True,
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

    json_file_name: None | str | Unset
    if isinstance(file_name, Unset):
        json_file_name = UNSET
    else:
        json_file_name = file_name
    params["file_name"] = json_file_name

    params["overwrite_if_exists"] = overwrite_if_exists

    json_copy_or_move: None | str | Unset
    if isinstance(copy_or_move, Unset):
        json_copy_or_move = UNSET
    else:
        json_copy_or_move = copy_or_move
    params["copy_or_move"] = json_copy_or_move

    json_copy_or_move_source_path: None | str | Unset
    if isinstance(copy_or_move_source_path, Unset):
        json_copy_or_move_source_path = UNSET
    else:
        json_copy_or_move_source_path = copy_or_move_source_path
    params["copy_or_move_source_path"] = json_copy_or_move_source_path

    params["wait_for_processing"] = wait_for_processing

    params["include_archive"] = include_archive

    json_entry_hash: None | str | Unset
    if isinstance(entry_hash, Unset):
        json_entry_hash = UNSET
    else:
        json_entry_hash = entry_hash
    params["entry_hash"] = json_entry_hash

    params["auto_decompress"] = auto_decompress

    params["trigger_processing"] = trigger_processing

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/uploads/{upload_id}/raw/{path}".format(
            upload_id=quote(str(upload_id), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    if not isinstance(body, Unset):
        _kwargs["files"] = body.to_multipart()

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> HTTPExceptionModel | HTTPValidationError | PutRawFileResponse | None:
    if response.status_code == 200:
        response_200 = PutRawFileResponse.from_dict(response.json())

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
) -> Response[HTTPExceptionModel | HTTPValidationError | PutRawFileResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    overwrite_if_exists: bool | Unset = True,
    copy_or_move: None | str | Unset = UNSET,
    copy_or_move_source_path: None | str | Unset = UNSET,
    wait_for_processing: bool | Unset = False,
    include_archive: bool | Unset = False,
    entry_hash: None | str | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | PutRawFileResponse]:
    r"""Upload a raw file to the specified path (directory) in the specified upload.

     Upload one or more files to the directory specified by `path` in the upload specified by
    `upload_id`.

    When uploading a zip or tar archive, it will first be extracted, and the content will be
    *merged* with the existing content, i.e. new files are added, and if there is a collision
    (an old file with the same path and name as one of the new files), the old file will
    be overwritten, but the rest of the old files will remain untouched. If the file is not
    a zip or tar archive, the file will just be uploaded as it is, overwriting the existing
    file if there is one.

    The `path` should denote a directory. The empty string gives the \"root\" directory.

    If a single file is uploaded (and it is not a zip or tar archive), it is possible to specify
    `wait_for_processing`. This means that the file (and only this file) will be matched and
    processed, and information about the outcome will be returned with the response. **NOTE**:
    this should be used with caution! When this option is set, the call will block until
    processing is complete, which may take some time. Also note, that just processing the
    new/modified file may not be enough in some cases (since adding/modifying a file somewhere
    in the directory structure may affect other entries). Also note that
    processing.entry.entry_metadata will not be populated in the response.

    There are two basic ways to upload files: in the multipart-formdata or streaming the
    file data in the http body. Both are supported. Note, however, that the second method
    only allows the upload of a single file, and that it does not transfer a filename. If a
    transfer is made using method 2, you can specify the query argument `file_name` to name it.
    This *needs* to be specified when using method 2, unless you are uploading a zip/tar file
    (for zip/tar files the names don't matter since they are extracted). See the POST `uploads`
    endpoint for examples of `curl` commands for uploading files.

    Also, this path can be used to copy/move a file from one directory to another. Three
    query parameters are required for a successful operation: 1) `copy_or_move` param to specify
    if the file needs to be moved (if set to move then the original file will be removed), 2)
    `file_name` param that contains the new name for the file moved/copied file and 3)
    `copy_or_move_source_path`
    param that contains the path of the original/existing local file to be copied or moved.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        local_path (None | str | Unset): Internal/Admin use only.
        file_name (None | str | Unset): Specifies the name of the file, when using method 2.
        overwrite_if_exists (bool | Unset): If set to True (default), overwrites the file if it
            already exists. Default: True.
        copy_or_move (None | str | Unset): If moving or copying a file within the same upload,
            specify which operation to do: move or copy
        copy_or_move_source_path (None | str | Unset): If moving or copying a file within the same
            upload, specify the path to the source file.
        wait_for_processing (bool | Unset): Waits for the processing to complete and return
            information about the outcome in the response (**USE WITH CARE**). Default: False.
        include_archive (bool | Unset): If the archive data should be included in the response
            when using `wait_for_processing` (**USE WITH CARE**). Default: False.
        entry_hash (None | str | Unset): The hash code of the not modified entry.
        auto_decompress (bool | Unset): Automatically decompress uploaded files upon receiving
            (ZIP or TAR). True by default. Default: True.
        trigger_processing (bool | Unset): If set to true (default), reprocesses the upload after
            deleting the file/folder. Default: True.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | PutRawFileResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        path=path,
        body=body,
        local_path=local_path,
        file_name=file_name,
        overwrite_if_exists=overwrite_if_exists,
        copy_or_move=copy_or_move,
        copy_or_move_source_path=copy_or_move_source_path,
        wait_for_processing=wait_for_processing,
        include_archive=include_archive,
        entry_hash=entry_hash,
        auto_decompress=auto_decompress,
        trigger_processing=trigger_processing,
        upload_token=upload_token,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    overwrite_if_exists: bool | Unset = True,
    copy_or_move: None | str | Unset = UNSET,
    copy_or_move_source_path: None | str | Unset = UNSET,
    wait_for_processing: bool | Unset = False,
    include_archive: bool | Unset = False,
    entry_hash: None | str | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | PutRawFileResponse | None:
    r"""Upload a raw file to the specified path (directory) in the specified upload.

     Upload one or more files to the directory specified by `path` in the upload specified by
    `upload_id`.

    When uploading a zip or tar archive, it will first be extracted, and the content will be
    *merged* with the existing content, i.e. new files are added, and if there is a collision
    (an old file with the same path and name as one of the new files), the old file will
    be overwritten, but the rest of the old files will remain untouched. If the file is not
    a zip or tar archive, the file will just be uploaded as it is, overwriting the existing
    file if there is one.

    The `path` should denote a directory. The empty string gives the \"root\" directory.

    If a single file is uploaded (and it is not a zip or tar archive), it is possible to specify
    `wait_for_processing`. This means that the file (and only this file) will be matched and
    processed, and information about the outcome will be returned with the response. **NOTE**:
    this should be used with caution! When this option is set, the call will block until
    processing is complete, which may take some time. Also note, that just processing the
    new/modified file may not be enough in some cases (since adding/modifying a file somewhere
    in the directory structure may affect other entries). Also note that
    processing.entry.entry_metadata will not be populated in the response.

    There are two basic ways to upload files: in the multipart-formdata or streaming the
    file data in the http body. Both are supported. Note, however, that the second method
    only allows the upload of a single file, and that it does not transfer a filename. If a
    transfer is made using method 2, you can specify the query argument `file_name` to name it.
    This *needs* to be specified when using method 2, unless you are uploading a zip/tar file
    (for zip/tar files the names don't matter since they are extracted). See the POST `uploads`
    endpoint for examples of `curl` commands for uploading files.

    Also, this path can be used to copy/move a file from one directory to another. Three
    query parameters are required for a successful operation: 1) `copy_or_move` param to specify
    if the file needs to be moved (if set to move then the original file will be removed), 2)
    `file_name` param that contains the new name for the file moved/copied file and 3)
    `copy_or_move_source_path`
    param that contains the path of the original/existing local file to be copied or moved.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        local_path (None | str | Unset): Internal/Admin use only.
        file_name (None | str | Unset): Specifies the name of the file, when using method 2.
        overwrite_if_exists (bool | Unset): If set to True (default), overwrites the file if it
            already exists. Default: True.
        copy_or_move (None | str | Unset): If moving or copying a file within the same upload,
            specify which operation to do: move or copy
        copy_or_move_source_path (None | str | Unset): If moving or copying a file within the same
            upload, specify the path to the source file.
        wait_for_processing (bool | Unset): Waits for the processing to complete and return
            information about the outcome in the response (**USE WITH CARE**). Default: False.
        include_archive (bool | Unset): If the archive data should be included in the response
            when using `wait_for_processing` (**USE WITH CARE**). Default: False.
        entry_hash (None | str | Unset): The hash code of the not modified entry.
        auto_decompress (bool | Unset): Automatically decompress uploaded files upon receiving
            (ZIP or TAR). True by default. Default: True.
        trigger_processing (bool | Unset): If set to true (default), reprocesses the upload after
            deleting the file/folder. Default: True.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | PutRawFileResponse
    """

    return sync_detailed(
        upload_id=upload_id,
        path=path,
        client=client,
        body=body,
        local_path=local_path,
        file_name=file_name,
        overwrite_if_exists=overwrite_if_exists,
        copy_or_move=copy_or_move,
        copy_or_move_source_path=copy_or_move_source_path,
        wait_for_processing=wait_for_processing,
        include_archive=include_archive,
        entry_hash=entry_hash,
        auto_decompress=auto_decompress,
        trigger_processing=trigger_processing,
        upload_token=upload_token,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    overwrite_if_exists: bool | Unset = True,
    copy_or_move: None | str | Unset = UNSET,
    copy_or_move_source_path: None | str | Unset = UNSET,
    wait_for_processing: bool | Unset = False,
    include_archive: bool | Unset = False,
    entry_hash: None | str | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> Response[HTTPExceptionModel | HTTPValidationError | PutRawFileResponse]:
    r"""Upload a raw file to the specified path (directory) in the specified upload.

     Upload one or more files to the directory specified by `path` in the upload specified by
    `upload_id`.

    When uploading a zip or tar archive, it will first be extracted, and the content will be
    *merged* with the existing content, i.e. new files are added, and if there is a collision
    (an old file with the same path and name as one of the new files), the old file will
    be overwritten, but the rest of the old files will remain untouched. If the file is not
    a zip or tar archive, the file will just be uploaded as it is, overwriting the existing
    file if there is one.

    The `path` should denote a directory. The empty string gives the \"root\" directory.

    If a single file is uploaded (and it is not a zip or tar archive), it is possible to specify
    `wait_for_processing`. This means that the file (and only this file) will be matched and
    processed, and information about the outcome will be returned with the response. **NOTE**:
    this should be used with caution! When this option is set, the call will block until
    processing is complete, which may take some time. Also note, that just processing the
    new/modified file may not be enough in some cases (since adding/modifying a file somewhere
    in the directory structure may affect other entries). Also note that
    processing.entry.entry_metadata will not be populated in the response.

    There are two basic ways to upload files: in the multipart-formdata or streaming the
    file data in the http body. Both are supported. Note, however, that the second method
    only allows the upload of a single file, and that it does not transfer a filename. If a
    transfer is made using method 2, you can specify the query argument `file_name` to name it.
    This *needs* to be specified when using method 2, unless you are uploading a zip/tar file
    (for zip/tar files the names don't matter since they are extracted). See the POST `uploads`
    endpoint for examples of `curl` commands for uploading files.

    Also, this path can be used to copy/move a file from one directory to another. Three
    query parameters are required for a successful operation: 1) `copy_or_move` param to specify
    if the file needs to be moved (if set to move then the original file will be removed), 2)
    `file_name` param that contains the new name for the file moved/copied file and 3)
    `copy_or_move_source_path`
    param that contains the path of the original/existing local file to be copied or moved.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        local_path (None | str | Unset): Internal/Admin use only.
        file_name (None | str | Unset): Specifies the name of the file, when using method 2.
        overwrite_if_exists (bool | Unset): If set to True (default), overwrites the file if it
            already exists. Default: True.
        copy_or_move (None | str | Unset): If moving or copying a file within the same upload,
            specify which operation to do: move or copy
        copy_or_move_source_path (None | str | Unset): If moving or copying a file within the same
            upload, specify the path to the source file.
        wait_for_processing (bool | Unset): Waits for the processing to complete and return
            information about the outcome in the response (**USE WITH CARE**). Default: False.
        include_archive (bool | Unset): If the archive data should be included in the response
            when using `wait_for_processing` (**USE WITH CARE**). Default: False.
        entry_hash (None | str | Unset): The hash code of the not modified entry.
        auto_decompress (bool | Unset): Automatically decompress uploaded files upon receiving
            (ZIP or TAR). True by default. Default: True.
        trigger_processing (bool | Unset): If set to true (default), reprocesses the upload after
            deleting the file/folder. Default: True.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPExceptionModel | HTTPValidationError | PutRawFileResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        path=path,
        body=body,
        local_path=local_path,
        file_name=file_name,
        overwrite_if_exists=overwrite_if_exists,
        copy_or_move=copy_or_move,
        copy_or_move_source_path=copy_or_move_source_path,
        wait_for_processing=wait_for_processing,
        include_archive=include_archive,
        entry_hash=entry_hash,
        auto_decompress=auto_decompress,
        trigger_processing=trigger_processing,
        upload_token=upload_token,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset = UNSET,
    local_path: None | str | Unset = UNSET,
    file_name: None | str | Unset = UNSET,
    overwrite_if_exists: bool | Unset = True,
    copy_or_move: None | str | Unset = UNSET,
    copy_or_move_source_path: None | str | Unset = UNSET,
    wait_for_processing: bool | Unset = False,
    include_archive: bool | Unset = False,
    entry_hash: None | str | Unset = UNSET,
    auto_decompress: bool | Unset = True,
    trigger_processing: bool | Unset = True,
    upload_token: str | Unset = UNSET,
) -> HTTPExceptionModel | HTTPValidationError | PutRawFileResponse | None:
    r"""Upload a raw file to the specified path (directory) in the specified upload.

     Upload one or more files to the directory specified by `path` in the upload specified by
    `upload_id`.

    When uploading a zip or tar archive, it will first be extracted, and the content will be
    *merged* with the existing content, i.e. new files are added, and if there is a collision
    (an old file with the same path and name as one of the new files), the old file will
    be overwritten, but the rest of the old files will remain untouched. If the file is not
    a zip or tar archive, the file will just be uploaded as it is, overwriting the existing
    file if there is one.

    The `path` should denote a directory. The empty string gives the \"root\" directory.

    If a single file is uploaded (and it is not a zip or tar archive), it is possible to specify
    `wait_for_processing`. This means that the file (and only this file) will be matched and
    processed, and information about the outcome will be returned with the response. **NOTE**:
    this should be used with caution! When this option is set, the call will block until
    processing is complete, which may take some time. Also note, that just processing the
    new/modified file may not be enough in some cases (since adding/modifying a file somewhere
    in the directory structure may affect other entries). Also note that
    processing.entry.entry_metadata will not be populated in the response.

    There are two basic ways to upload files: in the multipart-formdata or streaming the
    file data in the http body. Both are supported. Note, however, that the second method
    only allows the upload of a single file, and that it does not transfer a filename. If a
    transfer is made using method 2, you can specify the query argument `file_name` to name it.
    This *needs* to be specified when using method 2, unless you are uploading a zip/tar file
    (for zip/tar files the names don't matter since they are extracted). See the POST `uploads`
    endpoint for examples of `curl` commands for uploading files.

    Also, this path can be used to copy/move a file from one directory to another. Three
    query parameters are required for a successful operation: 1) `copy_or_move` param to specify
    if the file needs to be moved (if set to move then the original file will be removed), 2)
    `file_name` param that contains the new name for the file moved/copied file and 3)
    `copy_or_move_source_path`
    param that contains the path of the original/existing local file to be copied or moved.

    Args:
        upload_id (str): The unique id of the upload.
        path (str): The path within the upload raw files.
        local_path (None | str | Unset): Internal/Admin use only.
        file_name (None | str | Unset): Specifies the name of the file, when using method 2.
        overwrite_if_exists (bool | Unset): If set to True (default), overwrites the file if it
            already exists. Default: True.
        copy_or_move (None | str | Unset): If moving or copying a file within the same upload,
            specify which operation to do: move or copy
        copy_or_move_source_path (None | str | Unset): If moving or copying a file within the same
            upload, specify the path to the source file.
        wait_for_processing (bool | Unset): Waits for the processing to complete and return
            information about the outcome in the response (**USE WITH CARE**). Default: False.
        include_archive (bool | Unset): If the archive data should be included in the response
            when using `wait_for_processing` (**USE WITH CARE**). Default: False.
        entry_hash (None | str | Unset): The hash code of the not modified entry.
        auto_decompress (bool | Unset): Automatically decompress uploaded files upon receiving
            (ZIP or TAR). True by default. Default: True.
        trigger_processing (bool | Unset): If set to true (default), reprocesses the upload after
            deleting the file/folder. Default: True.
        upload_token (str | Unset): HMAC-signed upload token.
        body (BodyPutUploadRawPathUploadsUploadIdRawPathPut | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPExceptionModel | HTTPValidationError | PutRawFileResponse
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            path=path,
            client=client,
            body=body,
            local_path=local_path,
            file_name=file_name,
            overwrite_if_exists=overwrite_if_exists,
            copy_or_move=copy_or_move,
            copy_or_move_source_path=copy_or_move_source_path,
            wait_for_processing=wait_for_processing,
            include_archive=include_archive,
            entry_hash=entry_hash,
            auto_decompress=auto_decompress,
            trigger_processing=trigger_processing,
            upload_token=upload_token,
        )
    ).parsed
