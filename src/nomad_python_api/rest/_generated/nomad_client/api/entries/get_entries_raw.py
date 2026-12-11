from http import HTTPStatus
from typing import Any, cast

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_exception_model import HTTPExceptionModel
from ...models.http_validation_error import HTTPValidationError
from ...models.owner import Owner
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_owner: None | str | Unset
    if isinstance(owner, Unset):
        json_owner = UNSET
    elif isinstance(owner, str):
        json_owner = owner
    else:
        json_owner = owner
    params["owner"] = json_owner

    json_json_query: None | str | Unset
    if isinstance(json_query, Unset):
        json_json_query = UNSET
    else:
        json_json_query = json_query
    params["json_query"] = json_json_query

    json_q: list[str] | None | Unset
    if isinstance(q, Unset):
        json_q = UNSET
    elif isinstance(q, list):
        json_q = q

    else:
        json_q = q
    params["q"] = json_q

    json_compress: bool | None | Unset
    if isinstance(compress, Unset):
        json_compress = UNSET
    else:
        json_compress = compress
    params["compress"] = json_compress

    json_glob_pattern: None | str | Unset
    if isinstance(glob_pattern, Unset):
        json_glob_pattern = UNSET
    else:
        json_glob_pattern = glob_pattern
    params["glob_pattern"] = json_glob_pattern

    json_re_pattern: None | str | Unset
    if isinstance(re_pattern, Unset):
        json_re_pattern = UNSET
    else:
        json_re_pattern = re_pattern
    params["re_pattern"] = json_re_pattern

    json_include_files: list[str] | None | Unset
    if isinstance(include_files, Unset):
        json_include_files = UNSET
    elif isinstance(include_files, list):
        json_include_files = include_files

    else:
        json_include_files = include_files
    params["include_files"] = json_include_files

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/entries/raw",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = cast(Any, None)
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
    *,
    client: AuthenticatedClient,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Search entries and download their raw files

     This operation will perform a search and stream a .zip file with the raw files of the
    found entries.

    Each entry on NOMAD has a set of raw files. These are the files in their original form,
    i.e. as provided by the uploader. More specifically, an entry has a *mainfile*, identified as
    parseable. For CMS entries, the mainfile is usually the main output file of the code. All other
    files in the same directory are considered the entries *auxiliary* no matter their role
    or if they were actually parsed by NOMAD.

    After performing a search (that uses the same parameters as in all search operations),
    NOMAD will iterate through all results and create a .zip-file with all the entries'
    main and auxiliary files. The files will be organized in the same directory structure
    that they were uploaded in. The respective upload root directories are further prefixed
    with the `upload_id` of the respective uploads. The .zip-file will further contain
    a `manifest.json` with `upload_id`, `entry_id`, and `mainfile` of each entry.

    Args:
        owner (None | Owner | Unset): The `owner` allows to limit the scope of the search based on
            entry ownership.
            This is useful if you only want to search among all publicly downloadable
            entries or only among your own entries, etc.

            These are the possible owner values and their meaning:

            * `admin`: No restriction. Only usable by an admin user.
            * `all`: Published entries (with or without embargo), or entries that belong to you
                or are shared with you.
            * `public`: Published entries without embargo.
            * `shared`: Entries that belong to you or are shared with you.
            * `staging`: Unpublished entries that belong to you or are shared with you.
            * `user`: Entries that belong to you.
            * `visible`: Published entries without embargo, or unpublished entries that belong to
                you or are shared with you. Default: 'public'.
        json_query (None | str | Unset): To pass a query string in the format of JSON e.g.
            '{{"results.material.elements": ["H", "O"]}}'.
        q (list[str] | None | Unset): Since we cannot properly offer forms for all parameters in
            the OpenAPI dashboard,
            you can use the parameter `q` and encode a query parameter like this
            `atoms__H` or `n_atoms__gt__3`. Multiple usage of `q` will combine parameters with
            logical *and*.
        compress (bool | None | Unset): By default the returned zip file is not compressed. This
            allows to enable compression.
            Compression will reduce the rate at which data is provided, often below
            the rate of the compression. Therefore, compression is only sensible if the
            network connection is limited. Default: False.
        glob_pattern (None | str | Unset): An optional *glob* (or unix style path) pattern that is
            used to filter the
            returned files. Only files matching the pattern are returned. The pattern is only
            applied to the end of the full path. Internally
            [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used.
        re_pattern (None | str | Unset): An optional regexp that is used to filter the returned
            files. Only files matching
            the pattern are returned. The pattern is applied in search mode to the full
            path of the files. With `$` and `^` you can control if you want to match the
            whole path.

            A re pattern will replace a given glob pattern.
        include_files (list[str] | None | Unset): Optional list of file names. Only files with
            these names are included in the
            results. This will overwrite any given glob or re pattern.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        owner=owner,
        json_query=json_query,
        q=q,
        compress=compress,
        glob_pattern=glob_pattern,
        re_pattern=re_pattern,
        include_files=include_files,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Search entries and download their raw files

     This operation will perform a search and stream a .zip file with the raw files of the
    found entries.

    Each entry on NOMAD has a set of raw files. These are the files in their original form,
    i.e. as provided by the uploader. More specifically, an entry has a *mainfile*, identified as
    parseable. For CMS entries, the mainfile is usually the main output file of the code. All other
    files in the same directory are considered the entries *auxiliary* no matter their role
    or if they were actually parsed by NOMAD.

    After performing a search (that uses the same parameters as in all search operations),
    NOMAD will iterate through all results and create a .zip-file with all the entries'
    main and auxiliary files. The files will be organized in the same directory structure
    that they were uploaded in. The respective upload root directories are further prefixed
    with the `upload_id` of the respective uploads. The .zip-file will further contain
    a `manifest.json` with `upload_id`, `entry_id`, and `mainfile` of each entry.

    Args:
        owner (None | Owner | Unset): The `owner` allows to limit the scope of the search based on
            entry ownership.
            This is useful if you only want to search among all publicly downloadable
            entries or only among your own entries, etc.

            These are the possible owner values and their meaning:

            * `admin`: No restriction. Only usable by an admin user.
            * `all`: Published entries (with or without embargo), or entries that belong to you
                or are shared with you.
            * `public`: Published entries without embargo.
            * `shared`: Entries that belong to you or are shared with you.
            * `staging`: Unpublished entries that belong to you or are shared with you.
            * `user`: Entries that belong to you.
            * `visible`: Published entries without embargo, or unpublished entries that belong to
                you or are shared with you. Default: 'public'.
        json_query (None | str | Unset): To pass a query string in the format of JSON e.g.
            '{{"results.material.elements": ["H", "O"]}}'.
        q (list[str] | None | Unset): Since we cannot properly offer forms for all parameters in
            the OpenAPI dashboard,
            you can use the parameter `q` and encode a query parameter like this
            `atoms__H` or `n_atoms__gt__3`. Multiple usage of `q` will combine parameters with
            logical *and*.
        compress (bool | None | Unset): By default the returned zip file is not compressed. This
            allows to enable compression.
            Compression will reduce the rate at which data is provided, often below
            the rate of the compression. Therefore, compression is only sensible if the
            network connection is limited. Default: False.
        glob_pattern (None | str | Unset): An optional *glob* (or unix style path) pattern that is
            used to filter the
            returned files. Only files matching the pattern are returned. The pattern is only
            applied to the end of the full path. Internally
            [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used.
        re_pattern (None | str | Unset): An optional regexp that is used to filter the returned
            files. Only files matching
            the pattern are returned. The pattern is applied in search mode to the full
            path of the files. With `$` and `^` you can control if you want to match the
            whole path.

            A re pattern will replace a given glob pattern.
        include_files (list[str] | None | Unset): Optional list of file names. Only files with
            these names are included in the
            results. This will overwrite any given glob or re pattern.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return sync_detailed(
        client=client,
        owner=owner,
        json_query=json_query,
        q=q,
        compress=compress,
        glob_pattern=glob_pattern,
        re_pattern=re_pattern,
        include_files=include_files,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Response[Any | HTTPExceptionModel | HTTPValidationError]:
    """Search entries and download their raw files

     This operation will perform a search and stream a .zip file with the raw files of the
    found entries.

    Each entry on NOMAD has a set of raw files. These are the files in their original form,
    i.e. as provided by the uploader. More specifically, an entry has a *mainfile*, identified as
    parseable. For CMS entries, the mainfile is usually the main output file of the code. All other
    files in the same directory are considered the entries *auxiliary* no matter their role
    or if they were actually parsed by NOMAD.

    After performing a search (that uses the same parameters as in all search operations),
    NOMAD will iterate through all results and create a .zip-file with all the entries'
    main and auxiliary files. The files will be organized in the same directory structure
    that they were uploaded in. The respective upload root directories are further prefixed
    with the `upload_id` of the respective uploads. The .zip-file will further contain
    a `manifest.json` with `upload_id`, `entry_id`, and `mainfile` of each entry.

    Args:
        owner (None | Owner | Unset): The `owner` allows to limit the scope of the search based on
            entry ownership.
            This is useful if you only want to search among all publicly downloadable
            entries or only among your own entries, etc.

            These are the possible owner values and their meaning:

            * `admin`: No restriction. Only usable by an admin user.
            * `all`: Published entries (with or without embargo), or entries that belong to you
                or are shared with you.
            * `public`: Published entries without embargo.
            * `shared`: Entries that belong to you or are shared with you.
            * `staging`: Unpublished entries that belong to you or are shared with you.
            * `user`: Entries that belong to you.
            * `visible`: Published entries without embargo, or unpublished entries that belong to
                you or are shared with you. Default: 'public'.
        json_query (None | str | Unset): To pass a query string in the format of JSON e.g.
            '{{"results.material.elements": ["H", "O"]}}'.
        q (list[str] | None | Unset): Since we cannot properly offer forms for all parameters in
            the OpenAPI dashboard,
            you can use the parameter `q` and encode a query parameter like this
            `atoms__H` or `n_atoms__gt__3`. Multiple usage of `q` will combine parameters with
            logical *and*.
        compress (bool | None | Unset): By default the returned zip file is not compressed. This
            allows to enable compression.
            Compression will reduce the rate at which data is provided, often below
            the rate of the compression. Therefore, compression is only sensible if the
            network connection is limited. Default: False.
        glob_pattern (None | str | Unset): An optional *glob* (or unix style path) pattern that is
            used to filter the
            returned files. Only files matching the pattern are returned. The pattern is only
            applied to the end of the full path. Internally
            [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used.
        re_pattern (None | str | Unset): An optional regexp that is used to filter the returned
            files. Only files matching
            the pattern are returned. The pattern is applied in search mode to the full
            path of the files. With `$` and `^` you can control if you want to match the
            whole path.

            A re pattern will replace a given glob pattern.
        include_files (list[str] | None | Unset): Optional list of file names. Only files with
            these names are included in the
            results. This will overwrite any given glob or re pattern.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPExceptionModel | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        owner=owner,
        json_query=json_query,
        q=q,
        compress=compress,
        glob_pattern=glob_pattern,
        re_pattern=re_pattern,
        include_files=include_files,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    owner: None | Owner | Unset = "public",
    json_query: None | str | Unset = UNSET,
    q: list[str] | None | Unset = UNSET,
    compress: bool | None | Unset = False,
    glob_pattern: None | str | Unset = UNSET,
    re_pattern: None | str | Unset = UNSET,
    include_files: list[str] | None | Unset = UNSET,
) -> Any | HTTPExceptionModel | HTTPValidationError | None:
    """Search entries and download their raw files

     This operation will perform a search and stream a .zip file with the raw files of the
    found entries.

    Each entry on NOMAD has a set of raw files. These are the files in their original form,
    i.e. as provided by the uploader. More specifically, an entry has a *mainfile*, identified as
    parseable. For CMS entries, the mainfile is usually the main output file of the code. All other
    files in the same directory are considered the entries *auxiliary* no matter their role
    or if they were actually parsed by NOMAD.

    After performing a search (that uses the same parameters as in all search operations),
    NOMAD will iterate through all results and create a .zip-file with all the entries'
    main and auxiliary files. The files will be organized in the same directory structure
    that they were uploaded in. The respective upload root directories are further prefixed
    with the `upload_id` of the respective uploads. The .zip-file will further contain
    a `manifest.json` with `upload_id`, `entry_id`, and `mainfile` of each entry.

    Args:
        owner (None | Owner | Unset): The `owner` allows to limit the scope of the search based on
            entry ownership.
            This is useful if you only want to search among all publicly downloadable
            entries or only among your own entries, etc.

            These are the possible owner values and their meaning:

            * `admin`: No restriction. Only usable by an admin user.
            * `all`: Published entries (with or without embargo), or entries that belong to you
                or are shared with you.
            * `public`: Published entries without embargo.
            * `shared`: Entries that belong to you or are shared with you.
            * `staging`: Unpublished entries that belong to you or are shared with you.
            * `user`: Entries that belong to you.
            * `visible`: Published entries without embargo, or unpublished entries that belong to
                you or are shared with you. Default: 'public'.
        json_query (None | str | Unset): To pass a query string in the format of JSON e.g.
            '{{"results.material.elements": ["H", "O"]}}'.
        q (list[str] | None | Unset): Since we cannot properly offer forms for all parameters in
            the OpenAPI dashboard,
            you can use the parameter `q` and encode a query parameter like this
            `atoms__H` or `n_atoms__gt__3`. Multiple usage of `q` will combine parameters with
            logical *and*.
        compress (bool | None | Unset): By default the returned zip file is not compressed. This
            allows to enable compression.
            Compression will reduce the rate at which data is provided, often below
            the rate of the compression. Therefore, compression is only sensible if the
            network connection is limited. Default: False.
        glob_pattern (None | str | Unset): An optional *glob* (or unix style path) pattern that is
            used to filter the
            returned files. Only files matching the pattern are returned. The pattern is only
            applied to the end of the full path. Internally
            [fnmatch](https://docs.python.org/3/library/fnmatch.html) is used.
        re_pattern (None | str | Unset): An optional regexp that is used to filter the returned
            files. Only files matching
            the pattern are returned. The pattern is applied in search mode to the full
            path of the files. With `$` and `^` you can control if you want to match the
            whole path.

            A re pattern will replace a given glob pattern.
        include_files (list[str] | None | Unset): Optional list of file names. Only files with
            these names are included in the
            results. This will overwrite any given glob or re pattern.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPExceptionModel | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            owner=owner,
            json_query=json_query,
            q=q,
            compress=compress,
            glob_pattern=glob_pattern,
            re_pattern=re_pattern,
            include_files=include_files,
        )
    ).parsed
