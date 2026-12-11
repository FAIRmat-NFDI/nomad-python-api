from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.http_validation_error import HTTPValidationError
from ...models.serialization_format import (
    SerializationFormat,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    schema_id: str,
    *,
    format_: SerializationFormat | Unset = UNSET,
    unit_value: bool | Unset = False,
    section_subtypes: bool | Unset = False,
    property_subtypes: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_format_: str | Unset = UNSET
    if not isinstance(format_, Unset):
        json_format_ = format_

    params["format"] = json_format_

    params["unit_value"] = unit_value

    params["section_subtypes"] = section_subtypes

    params["property_subtypes"] = property_subtypes

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/schemas/{schema_id}".format(
            schema_id=quote(str(schema_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = response.json()
        return response_200

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    schema_id: str,
    *,
    client: AuthenticatedClient,
    format_: SerializationFormat | Unset = UNSET,
    unit_value: bool | Unset = False,
    section_subtypes: bool | Unset = False,
    property_subtypes: bool | Unset = False,
) -> Response[Any | HTTPValidationError]:
    """Return a serialization of a specific data schema.

     Returns the serialized schema for the given id. The returned
    schema is serialized in the format specified by the `format` query parameter.

    Args:
        schema_id (str):
            Schema identifier given as a fully qualified Python class name, optionally followed by
            `@<tag>` to pin a specific version. For example:
              - `package_name.schema_packages.calculations.MySchema` — resolves to the most recently
            added definition.
              - `package_name.schema_packages.calculations.MySchema@<definition_id>` — resolves and
                verifies that the definition ID matches the given tag.

            Note that for now only the tag corresponding to the most recently added definition is
            supported, but in the future we may allow access to older versions of the schema by their
            tags.
        format_ (SerializationFormat | Unset):
        unit_value (bool | Unset): Expand schema fields into a `value`/`unit` object schema.

                This converts a flat schema property with an unit associated with it into an object
            like:

                {
                    "properties": {
                        "value": <original field schema>,
                        "unit": {"type": "string", "enum": [unit]}
                    }
                }
                 Default: False.
        section_subtypes (bool | Unset): Include subtypes of the specified schema in the output.
            Default: False.
        property_subtypes (bool | Unset): Include subtypes of the properties of the specified
            schema in the output. Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        schema_id=schema_id,
        format_=format_,
        unit_value=unit_value,
        section_subtypes=section_subtypes,
        property_subtypes=property_subtypes,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    schema_id: str,
    *,
    client: AuthenticatedClient,
    format_: SerializationFormat | Unset = UNSET,
    unit_value: bool | Unset = False,
    section_subtypes: bool | Unset = False,
    property_subtypes: bool | Unset = False,
) -> Any | HTTPValidationError | None:
    """Return a serialization of a specific data schema.

     Returns the serialized schema for the given id. The returned
    schema is serialized in the format specified by the `format` query parameter.

    Args:
        schema_id (str):
            Schema identifier given as a fully qualified Python class name, optionally followed by
            `@<tag>` to pin a specific version. For example:
              - `package_name.schema_packages.calculations.MySchema` — resolves to the most recently
            added definition.
              - `package_name.schema_packages.calculations.MySchema@<definition_id>` — resolves and
                verifies that the definition ID matches the given tag.

            Note that for now only the tag corresponding to the most recently added definition is
            supported, but in the future we may allow access to older versions of the schema by their
            tags.
        format_ (SerializationFormat | Unset):
        unit_value (bool | Unset): Expand schema fields into a `value`/`unit` object schema.

                This converts a flat schema property with an unit associated with it into an object
            like:

                {
                    "properties": {
                        "value": <original field schema>,
                        "unit": {"type": "string", "enum": [unit]}
                    }
                }
                 Default: False.
        section_subtypes (bool | Unset): Include subtypes of the specified schema in the output.
            Default: False.
        property_subtypes (bool | Unset): Include subtypes of the properties of the specified
            schema in the output. Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPValidationError
    """

    return sync_detailed(
        schema_id=schema_id,
        client=client,
        format_=format_,
        unit_value=unit_value,
        section_subtypes=section_subtypes,
        property_subtypes=property_subtypes,
    ).parsed


async def asyncio_detailed(
    schema_id: str,
    *,
    client: AuthenticatedClient,
    format_: SerializationFormat | Unset = UNSET,
    unit_value: bool | Unset = False,
    section_subtypes: bool | Unset = False,
    property_subtypes: bool | Unset = False,
) -> Response[Any | HTTPValidationError]:
    """Return a serialization of a specific data schema.

     Returns the serialized schema for the given id. The returned
    schema is serialized in the format specified by the `format` query parameter.

    Args:
        schema_id (str):
            Schema identifier given as a fully qualified Python class name, optionally followed by
            `@<tag>` to pin a specific version. For example:
              - `package_name.schema_packages.calculations.MySchema` — resolves to the most recently
            added definition.
              - `package_name.schema_packages.calculations.MySchema@<definition_id>` — resolves and
                verifies that the definition ID matches the given tag.

            Note that for now only the tag corresponding to the most recently added definition is
            supported, but in the future we may allow access to older versions of the schema by their
            tags.
        format_ (SerializationFormat | Unset):
        unit_value (bool | Unset): Expand schema fields into a `value`/`unit` object schema.

                This converts a flat schema property with an unit associated with it into an object
            like:

                {
                    "properties": {
                        "value": <original field schema>,
                        "unit": {"type": "string", "enum": [unit]}
                    }
                }
                 Default: False.
        section_subtypes (bool | Unset): Include subtypes of the specified schema in the output.
            Default: False.
        property_subtypes (bool | Unset): Include subtypes of the properties of the specified
            schema in the output. Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        schema_id=schema_id,
        format_=format_,
        unit_value=unit_value,
        section_subtypes=section_subtypes,
        property_subtypes=property_subtypes,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    schema_id: str,
    *,
    client: AuthenticatedClient,
    format_: SerializationFormat | Unset = UNSET,
    unit_value: bool | Unset = False,
    section_subtypes: bool | Unset = False,
    property_subtypes: bool | Unset = False,
) -> Any | HTTPValidationError | None:
    """Return a serialization of a specific data schema.

     Returns the serialized schema for the given id. The returned
    schema is serialized in the format specified by the `format` query parameter.

    Args:
        schema_id (str):
            Schema identifier given as a fully qualified Python class name, optionally followed by
            `@<tag>` to pin a specific version. For example:
              - `package_name.schema_packages.calculations.MySchema` — resolves to the most recently
            added definition.
              - `package_name.schema_packages.calculations.MySchema@<definition_id>` — resolves and
                verifies that the definition ID matches the given tag.

            Note that for now only the tag corresponding to the most recently added definition is
            supported, but in the future we may allow access to older versions of the schema by their
            tags.
        format_ (SerializationFormat | Unset):
        unit_value (bool | Unset): Expand schema fields into a `value`/`unit` object schema.

                This converts a flat schema property with an unit associated with it into an object
            like:

                {
                    "properties": {
                        "value": <original field schema>,
                        "unit": {"type": "string", "enum": [unit]}
                    }
                }
                 Default: False.
        section_subtypes (bool | Unset): Include subtypes of the specified schema in the output.
            Default: False.
        property_subtypes (bool | Unset): Include subtypes of the properties of the specified
            schema in the output. Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            schema_id=schema_id,
            client=client,
            format_=format_,
            unit_value=unit_value,
            section_subtypes=section_subtypes,
            property_subtypes=property_subtypes,
        )
    ).parsed
