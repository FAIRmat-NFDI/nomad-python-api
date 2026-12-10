"""``client.metainfo``: stored schema packages (``/metainfo``) and installed definitions (``/schemas``)."""

from __future__ import annotations

import re
from typing import Any

import httpx

from .exceptions import DefinitionNotFoundError, InvalidResponseError, SchemaNotFoundError
from .rest import call, operation, parsed, record

_DEFINITION_ID = re.compile(r"[a-f0-9]{40}")
_SCHEMA_ID = re.compile(r"[A-Za-z_][\w]*(?:\.[A-Za-z_][\w]*)+(?:@[a-f0-9]{40})?")
_GET = operation("metainfo.get_package_definition", "metainfo.get_package",
                 "Get the schema package that contains a section definition.")
_SCHEMA = operation("schemas.get_schema", "metainfo.get_schema", "Get the JSON Schema of an installed section definition.")
_SCHEMA_BYTES = 32 * 1024 * 1024


class PackageDefinitionResponse(record("nomad.app.v1.routers.metainfo:PackageDefinitionResponse")):  # type: ignore[misc]
    """A stored schema package (NOMAD's ``PackageDefinitionResponse``), e.g. a custom schema from an upload."""

    snapshot_section_ids: tuple[str, ...] = ()
    data: dict[str, Any] = {}

    @property
    def name(self) -> str | None:
        """The package name, such as ``Lab samples``."""
        return self.data.get("name")

    @property
    def section_definitions(self) -> list[Any]:
        """The package's canonical native NOMAD section definitions."""
        from nomad.metainfo import Package
        return list(Package.m_from_dict(dict(self.data)).section_definitions)


class MetainfoOperations:
    """Typed calls that mirror NOMAD's ``/metainfo`` and ``/schemas`` REST operations."""

    def __init__(self, pipeline: Any) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> Any:
        operations = {"get_package": _GET, "get_schema": _SCHEMA}
        if name not in operations:
            raise KeyError(name)
        return operations[name].info

    def get_schema(self, schema_id: str, *, format: str = "jsonschema", unit_value: bool = False,
                   section_subtypes: bool = False, property_subtypes: bool = False) -> dict[str, Any]:
        """``GET /schemas/{schema_id}``: the JSON Schema of a section definition installed on the deployment.

        ``schema_id`` is the class's full Python name, such as
        ``nomad.datamodel.metainfo.eln.ELNSample`` or a plugin's
        ``hu_lab.schema_packages.xps.XPSMeasurement``, optionally with ``@<definition_id>``.
        Related sections are in ``$defs``; ``$id`` ends in ``@<definition_id>``.
        """
        if not isinstance(schema_id, str) or not _SCHEMA_ID.fullmatch(schema_id):
            raise ValueError("Supply a full class name such as 'nomad.datamodel.metainfo.eln.ELNSample'.")
        query = httpx.QueryParams({"format": format, "unit_value": str(unit_value).lower(),
                                   "section_subtypes": str(section_subtypes).lower(),
                                   "property_subtypes": str(property_subtypes).lower()})
        data = call(self._pipeline, _SCHEMA, path={"schema_id": schema_id}, query=query,
                    errors={404: SchemaNotFoundError}, max_response_bytes=_SCHEMA_BYTES)
        if not isinstance(data, dict):
            raise InvalidResponseError("metainfo.get_schema returned an invalid response.")
        return data

    def get_package(self, definition_id: str) -> PackageDefinitionResponse:
        """``GET /metainfo/{definition_id}``: the package that contains a section definition.

        ``definition_id`` is the 40-character hexadecimal ID of a section definition,
        as NOMAD records it for stored (for example custom) schema packages.
        """
        if not isinstance(definition_id, str) or not _DEFINITION_ID.fullmatch(definition_id):
            raise ValueError("Supply a 40-character lowercase hexadecimal section definition ID.")
        data = call(self._pipeline, _GET, path={"definition_id": definition_id}, errors={404: DefinitionNotFoundError})
        return parsed(PackageDefinitionResponse, data, _GET)


__all__ = ["MetainfoOperations", "PackageDefinitionResponse"]
