"""Schemas as objects: a stored schema package, and one installed section definition.

``SchemaPackage("9f1e…", client=client)`` is the schema package NOMAD stores for a
project's schema file, found by the ID of one of its section definitions: its sections
are the typed classes the SDK uses for the data. ``Schema("pkg.Class", client=client)``
(or ``Schema(SomeClass, client=client)``) is one section definition installed on the
deployment, built-in or from a plugin, with its JSON Schema.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from .._describe import Description, Row
from ._objects import _Bound, _data_for

if TYPE_CHECKING:
    from .._client import NomadClient
    from ..metainfo import PackageDefinitionResponse
    from ._objects import Data, Entry, Project
    from ._schemas import _Package

__all__ = ["Schema", "SchemaPackage"]

_DEFINITION_ID = re.compile(r"[a-f0-9]{40}")


class SchemaPackage(_Bound):
    """A schema package that NOMAD stores for a project's schema file.

    ``SchemaPackage(definition_id, client=client)`` finds it by the 40-character ID of
    one of its section definitions (``metainfo:read``, read once); ``project.schemas.packages``
    lists those of a project. ``sections`` are the typed classes that data of the package
    is read with.
    """

    __slots__ = ("id", "_record", "_upload_id", "_path")

    def __new__(cls, definition_id: str, /, *, client: NomadClient | None = None) -> SchemaPackage:
        data = _data_for(client, definition_id, "SchemaPackage")
        if not isinstance(definition_id, str) or not _DEFINITION_ID.fullmatch(definition_id):
            raise ValueError("A schema package is found by a 40-character section definition ID; "
                             "use project.schemas.packages to list a project's packages.")
        key = ("schema_package", definition_id)
        package = data._objects.get(key)
        if package is None:
            package = cls._make(data, definition_id=definition_id)
            data._objects[key] = package
        return package  # type: ignore[return-value]

    @classmethod
    def _make(cls, data: Data, *, definition_id: str | None = None, upload_id: str | None = None,
              path: str | None = None) -> SchemaPackage:
        package = object.__new__(cls)
        package._data, package.id, package._record = data, definition_id, None
        package._upload_id, package._path = upload_id, path
        return package

    @property
    def record(self) -> PackageDefinitionResponse | None:
        """NOMAD's stored package (``PackageDefinitionResponse``); ``None`` for one listed from a project."""
        if self._record is None and self.id is not None:
            self._record = self._data._client.metainfo.get_package(self.id)
        return self._record

    @property
    def project(self) -> Project:
        """The project whose schema file defines the package."""
        if self._upload_id is None:
            self._upload_id = self.record.upload_id  # type: ignore[union-attr]
        return self._data.project(self._upload_id)

    @property
    def entry(self) -> Entry:
        """The schema file's entry (of type ``Schema``)."""
        if self.record is not None and self.record.entry_id:
            return self._data.entry(self.record.entry_id)
        return self.project[self.path].entry

    @property
    def path(self) -> str:
        """The schema file's path in the project."""
        if self._path is None:
            self._path = self.entry.mainfile
        return self._path

    @property
    def definition_ids(self) -> tuple[str, ...]:
        """NOMAD's IDs of the package's section definitions (known for packages found by ID)."""
        return tuple(self.record.snapshot_section_ids) if self.record is not None else ()

    def _package(self) -> _Package:
        package = self._data._schemas.package(self.project.id, self.path)
        if package is None:
            raise LookupError(f"{self.path} in project {self.project.id} has no definitions.")
        return package

    @property
    def name(self) -> str:
        if self.record is not None and self.record.name:
            return self.record.name
        return self._package().name

    @property
    def sections(self) -> list[type]:
        """The package's sections as typed classes, as used for its data."""
        package = self._package()
        return [package.section(index) for index in range(len(package.names()))]

    def section(self, name: str) -> type:
        """One section class of the package, by name."""
        for cls in self.sections:
            if cls.__name__ == name:
                return cls
        raise KeyError(f"{self.name} has no section {name!r}; it has {', '.join(c.__name__ for c in self.sections)}.")

    def describe(self) -> Description:
        facts = [("project", self.project.id), ("file", self.path)]
        if self.id:
            facts.append(("definition ID", self.id))
        rows = []
        for cls in self.sections:
            definition = cls._m_definition
            bases = [b._m_definition.name for b in cls.__bases__ if "_m_definition" in vars(b)]
            rows.append(Row(cls.__name__, ", ".join(bases), f"{len(definition.quantities)} quantities",
                            definition.description))
        return Description(self.name, "schema package", facts=tuple(facts), groups=(("Sections", tuple(rows)),))

    def __repr__(self) -> str:
        if self._record is None and self._path is None:
            return f"<SchemaPackage {self.id}>"
        return f"<SchemaPackage {self.name!r} in {self.project!r}>"


class Schema(_Bound):
    """One section definition installed on the deployment: built into NOMAD or added by a plugin.

    ``Schema("nomad.datamodel.metainfo.eln.ELNSample", client=client)`` or
    ``Schema(eln.ELNSample, client=client)``. ``section`` is the typed class (generated, or
    read from the deployment for a plugin); ``json_schema()`` is NOMAD's JSON Schema of it
    (``schemas:read``). Schemas of a project's own schema files are in ``project.schemas``.
    """

    __slots__ = ("name", "_documents")

    def __new__(cls, target: object, /, *, client: NomadClient | None = None) -> Schema:
        data = _data_for(client, target, "Schema")
        name = _qualified_name(target)
        key = ("schema", name)
        schema = data._objects.get(key)
        if schema is None:
            schema = object.__new__(cls)
            schema._data, schema.name, schema._documents = data, name, {}
            data._objects[key] = schema
        return schema  # type: ignore[return-value]

    @property
    def section(self) -> type:
        """The typed class for this definition."""
        from ..models._definitions import section_class

        cls = section_class(self.name) or self._data._plugins.lookup(self.name)
        if cls is None:
            from ..exceptions import SchemaNotFoundError

            raise SchemaNotFoundError("metainfo.get_schema", 404)
        return cls

    def json_schema(self, *, unit_value: bool = False, section_subtypes: bool = False,
                    property_subtypes: bool = False) -> dict[str, Any]:
        """NOMAD's JSON Schema of the definition (``GET /schemas/{name}``), read once per option set."""
        key = (unit_value, section_subtypes, property_subtypes)
        if key not in self._documents:
            self._documents[key] = self._data._client.metainfo.get_schema(
                self.name, unit_value=unit_value, section_subtypes=section_subtypes,
                property_subtypes=property_subtypes)
        return self._documents[key]

    @property
    def definition_id(self) -> str | None:
        """NOMAD's ID of the definition, from the JSON Schema's ``$id``."""
        from ._plugins import split_schema_url

        return split_schema_url(str(self.json_schema().get("$id") or ""))[1]

    def describe(self, *, inherited: bool = True, depth: int = 0) -> Description:
        return self.section.describe(inherited=inherited, depth=depth)

    def __repr__(self) -> str:
        return f"<Schema {self.name}>"


def _qualified_name(target: object) -> str:
    if isinstance(target, Schema):
        return target.name
    if isinstance(target, type):
        definition = vars(target).get("_m_definition") or getattr(target, "_m_definition", None)
        if definition is None:
            raise TypeError(f"{target.__name__} is not a section class.")
        name = definition.qualified_name
    elif isinstance(target, str):
        name = target.split("@", 1)[0]
    else:
        raise TypeError("Pass a full class name, such as 'nomad.datamodel.metainfo.eln.ELNSample', or a class.")
    if name.startswith(("custom:", "../")) or "." not in name:
        raise ValueError(f"{name} is a section of a project's schema file; use project.schemas or "
                         "SchemaPackage for those.")
    return name
