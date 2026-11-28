"""REST-aligned schema-definition lookups (``client.metainfo``)."""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError

from .._core._operation import Operation, OperationInfo
from .._core._pipeline import RequestPipeline
from .._scopes import Scope
from ..exceptions import DefinitionNotFoundError, HttpResponseError, InvalidResponseError

__all__ = ["MetainfoOperations", "SchemaPackage"]

_DEFINITION_ID = re.compile(r"[a-f0-9]{40}")
_GET = Operation(OperationInfo("metainfo.get_package", "Get the schema package that contains a section definition.",
                               frozenset({Scope.METAINFO_READ})), "GET", "/metainfo/{definition_id}")


class SchemaPackage(BaseModel):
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
        if name != "get_package":
            raise KeyError(name)
        return _GET.info

    def get_package(self, definition_id: str) -> SchemaPackage:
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
                return SchemaPackage.model_validate(data)
            except ValidationError:
                failure = InvalidResponseError("metainfo.get_package returned an invalid response.")
        raise failure
