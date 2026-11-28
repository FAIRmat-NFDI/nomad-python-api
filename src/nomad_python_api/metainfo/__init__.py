"""REST-aligned schema-definition lookups (``client.metainfo``)."""

from __future__ import annotations

import re
from typing import Any

import httpx
from pydantic import BaseModel, ConfigDict, ValidationError

from .._core._operation import Operation, OperationInfo
from .._core._pipeline import RequestPipeline
from .._scopes import Scope
from ..exceptions import DefinitionNotFoundError, HttpResponseError, InvalidResponseError, SchemaNotFoundError

__all__ = ["MetainfoOperations", "PackageDefinitionResponse"]

_DEFINITION_ID = re.compile(r"[a-f0-9]{40}")
_SCHEMA_ID = re.compile(r"[A-Za-z_][\w]*(?:\.[A-Za-z_][\w]*)+(?:@[a-f0-9]{40})?")
_GET = Operation(OperationInfo("metainfo.get_package", "Get the schema package that contains a section definition.",
                               frozenset({Scope.METAINFO_READ})), "GET", "/metainfo/{definition_id}")
_SCHEMA = Operation(OperationInfo("metainfo.get_schema", "Get the JSON Schema of an installed section definition.",
                                  frozenset({Scope.SCHEMAS_READ})), "GET", "/schemas/{schema_id}")
_SCHEMA_BYTES = 32 * 1024 * 1024


class PackageDefinitionResponse(BaseModel):
    """A stored schema package (``PackageDefinitionResponse``), e.g. a custom schema from an upload."""

    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)

    entry_id: str | None = None
    upload_id: str | None = None
    snapshot_package_id: str | None = None
    snapshot_section_id: str | None = None
    snapshot_section_ids: tuple[str, ...] = ()
    data: dict[str, Any] = {}

    @property
    def name(self) -> str | None:
        """The package name, such as ``Lab samples``."""
        return self.data.get("name")

    @property
    def section_definitions(self) -> list[Any]:
        """The package's sections as SDK definitions: ``quantities`` with types, units, descriptions."""
        from ..data._schemas import _items, _type_of
        from ..models._definitions import QuantityDefinition, SectionDefinition, SubSectionDefinition

        sections = []
        for name, spec in _items(self.data.get("section_definitions")):
            quantities = {}
            for qname, q in _items(spec.get("quantities")):
                kind, values, target = _type_of(q)
                quantities[qname] = QuantityDefinition(qname, kind, unit=q.get("unit") or None,
                                                       shape=tuple(q.get("shape") or ()), values=values,
                                                       description=q.get("description") or "", target=target)
            subs = {sname: SubSectionDefinition(sname, str(sub.get("sub_section") or ""), bool(sub.get("repeats")))
                    for sname, sub in _items(spec.get("sub_sections"))}
            sections.append(SectionDefinition(f"{self.name or 'package'}.{name}", quantities, subs,
                                              spec.get("description") or "", label=name))
        return sections


class MetainfoOperations:
    """Typed calls that mirror NOMAD's ``/metainfo`` REST operations."""

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> OperationInfo:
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
        try:
            data = self._pipeline.send(_SCHEMA, path_parameters={"schema_id": schema_id}, query=query,
                                       max_response_bytes=_SCHEMA_BYTES)
        except HttpResponseError as error:
            if error.status_code == 404:
                raise SchemaNotFoundError(error.operation, 404) from None
            raise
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
        failure: Exception
        try:
            data = self._pipeline.send(_GET, path_parameters={"definition_id": definition_id})
        except HttpResponseError as error:
            if error.status_code != 404:
                raise
            failure = DefinitionNotFoundError(error.operation, 404)
        else:
            try:
                return PackageDefinitionResponse.model_validate(data)
            except ValidationError:
                failure = InvalidResponseError("metainfo.get_package returned an invalid response.")
        raise failure
