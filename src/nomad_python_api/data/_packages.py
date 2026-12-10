"""Schemas as objects: a stored schema package, and one installed section definition.

``SchemaPackage("9f1e…", client=client)`` is the schema package NOMAD stores for a
project's schema file, found by the ID of one of its section definitions: its sections
are the typed classes the SDK uses for the data. ``Schema("pkg.Class", client=client)``
(or ``Schema(SomeClass, client=client)``) is one section definition installed on the
deployment, built-in or from a plugin, with its JSON Schema.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
import time
from typing import TYPE_CHECKING, Any

from .._describe import Description, Row, read_ago
from ._data import _Bound, _data_for

if TYPE_CHECKING:
    from ..client import NomadClient
    from ..metainfo import PackageDefinitionResponse
    from ._data import Data
    from ._entry import Entry
    from ._project import Project
    from ._schemas import _Package

__all__ = ["ProcessingStatus", "Schema", "SchemaPackage", "schema_package"]

_DEFINITION_ID = re.compile(r"[a-f0-9]{40}")


class SchemaPackage(_Bound):
    """A schema package that NOMAD stores for a project's schema file.

    ``SchemaPackage(definition_id, client=client)`` finds it by the 40-character ID of
    one of its section definitions (``metainfo:read``, read once); ``project.schemas.packages``
    lists those of a project. ``sections`` are the typed classes that data of the package
    is read with.
    """

    __slots__ = ("id", "_record", "_upload_id", "_path", "_read_at", "_schema_entry_id", "_located")

    def __new__(cls, definition_id: str, /, *, client: NomadClient | None = None) -> SchemaPackage:
        data = _data_for(client, definition_id, "SchemaPackage")
        if not isinstance(definition_id, str) or not _DEFINITION_ID.fullmatch(definition_id):
            raise ValueError("A schema package is found by a 40-character section definition ID; "
                             "use project.schemas.packages to list a project's packages.")
        return data._intern(("schema_package", definition_id), lambda: cls._make(data, definition_id=definition_id))

    @classmethod
    def _make(cls, data: Data, *, definition_id: str | None = None, upload_id: str | None = None,
              path: str | None = None, schema_entry_id: str | None = None) -> SchemaPackage:
        package = object.__new__(cls)
        package._data, package.id, package._record = data, definition_id, None
        package._upload_id, package._path, package._read_at = upload_id, path, None
        package._schema_entry_id, package._located = schema_entry_id, False
        return package

    @property
    def record(self) -> PackageDefinitionResponse | None:
        """NOMAD's stored package (``PackageDefinitionResponse``) when ``/metainfo`` has it, else ``None``."""
        if self._record is None and self.id is not None and not self._located:
            from ..exceptions import DefinitionNotFoundError

            try:
                self._record = self._data._client.metainfo.get_package(self.id)
            except DefinitionNotFoundError:
                self._locate_by_search()          # /metainfo does not serve every schema file's IDs
            self._read_at = time.time()
        return self._record

    def _locate_by_search(self) -> None:
        """Find the schema file through NOMAD's search index: an entry that uses the definition names it."""
        self._located = True
        page = self._data._client.entries.query(
            owner="visible", query={"section_defs.definition_id": self.id}, pagination={"page_size": 1},
            required={"include": ["entry_id", "upload_id", "section_defs.definition_qualified_name",
                                  "section_defs.definition_id"]})
        hits = list(getattr(page, "data", None) or [])
        if not hits:
            from ..exceptions import DefinitionNotFoundError

            raise DefinitionNotFoundError("metainfo.get_package", 404)
        hit = hits[0] if isinstance(hits[0], dict) else hits[0].model_dump()
        qualified = next((d.get("definition_qualified_name") for d in hit.get("section_defs") or []
                          if d.get("definition_id") == self.id), None)
        if not qualified or not qualified.startswith("entry_id:"):
            raise TypeError(f"Definition {self.id} is {qualified or 'not a schema file class'}: a class of NOMAD or "
                            f"a plugin, not of a project's schema file; use Schema(...) or install the plugin.")
        self._schema_entry_id = qualified[len("entry_id:"):].split(".", 1)[0]

    def refresh(self) -> SchemaPackage:
        """Forget the stored package and the classes read from its schema file; the next use reads again."""
        self._record, self._read_at = None, None
        if self._upload_id is not None and self._path is not None:
            self._data._schemas.forget(self._upload_id, self._path)
        return self

    @property
    def project(self) -> Project:
        """The project whose schema file defines the package."""
        if self._upload_id is None:
            record = self.record
            if record is not None and record.upload_id:
                self._upload_id = record.upload_id
            elif self._schema_entry_id is not None:
                schema_entry = self._data.entry(self._schema_entry_id)
                self._upload_id = schema_entry.project.id
        return self._data.project(self._upload_id)

    @property
    def entry(self) -> Entry:
        """The schema file's entry (of type ``Schema``)."""
        if self._schema_entry_id is None:
            record = self.record
            if record is not None and record.entry_id:
                self._schema_entry_id = record.entry_id
        if self._schema_entry_id is not None:
            return self._data.entry(self._schema_entry_id)
        entry = self.project[self.path].entry
        self._schema_entry_id = entry.id
        return entry

    def qualified_name(self, section: str) -> str:
        """How NOMAD's search index names a class of this file: ``entry_id:<schema entry>.<section>``."""
        return f"entry_id:{self.entry.id}.{section}"

    @property
    def path(self) -> str:
        """The schema file's path in the project."""
        if self._path is None:
            self._path = self.entry.mainfile
        return self._path

    @property
    def definition_ids(self) -> tuple[str, ...]:
        """NOMAD's IDs of the package's section definitions (known for packages found by ID)."""
        if self.record is not None:
            return tuple(self.record.snapshot_section_ids)
        return (self.id,) if self.id else ()

    def section_name(self, definition_id: str) -> str:
        """The name of the package's section with this definition ID.

        Matched by each section's own ``definition_id`` in the stored package (``/metainfo``);
        otherwise by position in ``snapshot_section_ids``, which NOMAD writes in file order.
        """
        record = self.record
        stored = (record.data.get("section_definitions") if record is not None else None) or []
        for section in stored:
            if isinstance(section, dict) and section.get("definition_id") == definition_id and section.get("name"):
                return str(section["name"])
        ids = self.definition_ids
        names = self._package().names()
        if definition_id in ids and len(ids) == len(names):
            return names[ids.index(definition_id)]
        if len(names) == 1:
            return names[0]
        raise KeyError(f"{self.name} has no section with definition ID {definition_id}; pass the class name: "
                       f"schema='{self.qualified_name(names[0])}'.")

    def to_module(self, output: str | None = None, *, cache: bool = False, name: str | None = None,
                  binding_name: str | None = None, root_model: str | None = None, stubs: bool = False,
                  replace_existing: bool = False) -> tuple[Any, ...]:
        """Write an importable Python module with this schema's classes (``from lab_zeiss import LabZeiss``).

        ``output`` is a ``.py`` file; with ``cache=True`` the module goes to the per-user schema cache
        as ``nomad_schemas.<name>``: ``name`` (or ``output``), by default the file's name and the start
        of the schema entry's ID (``lab_zeiss_x7k2qa``), so two files of the same name do not collide.
        An existing module is replaced only with ``replace_existing=True``.
        Each class records where it came from, so ``schema=LabZeiss`` needs no IDs. Only definitions
        are downloaded, never code. Returns the written paths.
        """
        from ..schema_tools import generate_schema_bundle, schema_cache_dir
        from ._schema_arg import SchemaOrigin

        package = self._package()
        names = package.names()
        origins = {name: SchemaOrigin(name=name, upload_id=self.project.id, path=self.path,
                                      schema_entry_id=self.entry.id,
                                      definition_id=self.id if self.id and len(names) == 1 else None,
                                      endpoint=self._data.endpoint).__dict__ for name in names}
        if cache:
            module = (name or output or self.module_name()).removesuffix(".py")
            if not module.isidentifier():
                raise ValueError(f"{module!r} is not a Python module name; pass name='lab_zeiss' (letters, digits, _).")
            folder = schema_cache_dir() / "nomad_schemas"
            folder.mkdir(parents=True, exist_ok=True)
            init = folder / "__init__.py"
            if not init.exists():
                init.write_text('"""Schema modules generated by nomad-api schema generate --cache."""\n',
                                encoding="utf-8")
            target = folder / f"{module}.py"
        elif output:
            target = output if str(output).endswith(".py") else f"{output}.py"
        else:
            raise ValueError("Pass output='module.py', or cache=True for the per-user schema cache.")
        if binding_name is not None and root_model is None:
            root_model = names[0] if len(names) == 1 else None
        written = generate_schema_bundle(target, schema_documents=[package.raw], origins=origins, stubs=stubs,
                                         overwrite=replace_existing, root_model=root_model, binding_name=binding_name)
        if cache:
            from ._namespaces import cache_changed

            cache_changed()                     # every client's index looks at the folder again
        return written

    def module_name(self) -> str:
        """The default cache module name: the file's name and the start of the schema entry's ID."""
        stem = re.sub(r"\W+", "_", self.path.rsplit("/", 1)[-1].split(".", 1)[0]).strip("_").lower() or "schema"
        if stem[0].isdigit():
            stem = f"schema_{stem}"
        prefix = re.sub(r"\W+", "_", self.entry.id[:6]).strip("_").lower()
        return f"{stem}_{prefix}"

    def _package(self) -> _Package:
        package = self._data._schemas.package(self.project.id, self.path)
        if package is None:
            why = self._data._schemas.failures.get((self.project.id, self.path))
            if why:
                raise LookupError(f"{self.path} in project {self.project.id} could not be read by the installed "
                                  f"nomad-lab ({why}); it was probably written by another NOMAD version.")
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

    def status(self) -> ProcessingStatus:
        """NOMAD's processing result for the schema file: ``SUCCESS`` or ``FAILURE`` with NOMAD's messages."""
        entry = self.entry
        entry._read_metadata()
        metadata = entry.metadata
        status = metadata["process_status"] if "process_status" in metadata else None
        errors = metadata["processing_errors"] if "processing_errors" in metadata else []
        return ProcessingStatus(status or "UNKNOWN", tuple(str(e) for e in errors or ()))

    def describe(self) -> Description:
        facts = [("project", self.project.id), ("file", self.path)]
        if self.id:
            facts.append(("definition ID", self.id))
            facts.append(("read", read_ago(self._read_at)))
        rows = []
        for cls in self.sections:
            definition = cls.m_def
            bases = [b.m_def.name for b in cls.__bases__ if hasattr(b, "m_def")]
            rows.append(Row(cls.__name__, ", ".join(bases), f"{len(definition.quantities)} quantities",
                            definition.description))
        return Description(self.name, "schema package", facts=tuple(facts), groups=(("Sections", tuple(rows)),))

    def __repr__(self) -> str:
        if self._record is None and self._path is None:
            return f"<SchemaPackage {self.id}>"
        return f"<SchemaPackage {self.name!r} in {self.project!r}>"


@dataclass(frozen=True)
class ProcessingStatus:
    """How NOMAD processed a file: ``status`` (``SUCCESS``, ``FAILURE``…) and NOMAD's ``errors``."""

    status: str
    errors: tuple[str, ...] = ()

    @property
    def ok(self) -> bool:
        return self.status == "SUCCESS"


def schema_package(data: Data, source: Any, *, path: str | None = None) -> SchemaPackage:
    """The schema package behind any starting point: an ID, a project file, an entry, or a reference."""
    from ._entry import Entry
    from ._files import RawFile
    from ._schema_arg import origin_for
    from ._project import Project
    from ._schemas import CUSTOM_REF
    from ._untyped import UntypedSection

    if isinstance(source, SchemaPackage):
        return source
    origin = origin_for(data, source)
    if origin is not None:
        return SchemaPackage._make(data, upload_id=origin.upload_id, path=origin.path,
                                   schema_entry_id=origin.schema_entry_id, definition_id=origin.definition_id)
    if isinstance(source, str) and _DEFINITION_ID.fullmatch(source):
        return SchemaPackage(source, client=data._client)
    if isinstance(source, str) and CUSTOM_REF.match(source):
        match = CUSTOM_REF.match(source)
        if match["upload"] is None:
            raise ValueError("This reference is relative to its entry's project (../upload/...); pass the entry, "
                             "or the project and path.")
        return SchemaPackage._make(data, upload_id=match["upload"], path=match["path"])
    if isinstance(source, RawFile):
        return SchemaPackage._make(data, upload_id=source._project.id, path=source.path)
    if isinstance(source, (Project, str)) and path is not None:
        project = source if isinstance(source, Project) else data.project(source)
        return SchemaPackage._make(data, upload_id=project.id, path=path)
    if isinstance(source, Entry):
        entry = source
        upload_id = entry.project.id
        if entry.metadata["entry_type"] == "Schema" if "entry_type" in entry.metadata else False:
            return SchemaPackage._make(data, upload_id=upload_id, path=entry.mainfile, schema_entry_id=entry.id)
        value = entry.data
        if isinstance(value, UntypedSection):
            reference = value.model or ""
        else:
            reference = data._schemas.reference_for(type(value), relative_to=upload_id) or ""
            if not reference:
                if "definitions" in entry.archive:              # definitions embedded in the entry's file
                    return SchemaPackage._make(data, upload_id=upload_id, path=entry.mainfile, schema_entry_id=entry.id)
                raise TypeError(f"{entry.id}'s data is {type(value).m_def.qualified_name()}, a class of NOMAD or a "
                                f"plugin, not of a project's schema file; use Schema(...) or install the plugin.")
        match = CUSTOM_REF.match(reference)
        if match is None:
            raise TypeError(f"{entry.id}'s data does not name a schema file ({reference or 'no m_def'}).")
        return SchemaPackage._make(data, upload_id=match["upload"] or upload_id, path=match["path"])
    raise TypeError("Pass a definition ID, a schema reference, a schema RawFile, an Entry, a SchemaPackage, "
                    "or a Project (or project ID) with path=.")


class Schema(_Bound):
    """One section definition installed on the deployment: built into NOMAD or added by a plugin.

    ``Schema("nomad.datamodel.metainfo.eln.ELNSample", client=client)`` or
    ``Schema(eln.ELNSample, client=client)``. ``section`` is the class installed locally (nomad-lab or
    the plugin's distribution); ``json_schema()`` is NOMAD's JSON Schema of it
    (``schemas:read``). Schemas of a project's own schema files are in ``project.schemas``.
    """

    __slots__ = ("name", "_documents")

    def __new__(cls, target: object, /, *, client: NomadClient | None = None) -> Schema:
        data = _data_for(client, target, "Schema")
        name = _qualified_name(target)
        def make() -> Schema:
            schema = object.__new__(cls)
            schema._data, schema.name, schema._documents = data, name, {}
            return schema

        return data._intern(("schema", name), make)

    @property
    def section(self) -> type:
        """The locally installed class for this definition; ``SchemaNotFoundError`` if it is not installed."""
        from ._metainfo import section_class

        cls = section_class(self.name)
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

    def refresh(self) -> Schema:
        """Forget the JSON Schema documents read so far; the next ``json_schema()`` reads again."""
        self._documents.clear()
        return self

    @property
    def definition_id(self) -> str | None:
        """NOMAD's ID of the definition, from the JSON Schema's ``$id``."""
        from ._metainfo import split_schema_url

        return split_schema_url(str(self.json_schema().get("$id") or ""))[1]

    def describe(self, *, inherited: bool = True, depth: int = 0) -> Description:
        from ._metainfo import describe_section

        return describe_section(self.section.m_def, inherited=inherited, depth=depth)

    def __repr__(self) -> str:
        return f"<Schema {self.name}>"


def _qualified_name(target: object) -> str:
    if isinstance(target, Schema):
        return target.name
    if isinstance(target, type):
        definition = getattr(target, "m_def", None)
        if definition is None:
            raise TypeError(f"{target.__name__} is not a section class.")
        name = definition.qualified_name()
    elif isinstance(target, str):
        name = target.split("@", 1)[0]
    else:
        raise TypeError("Pass a full class name, such as 'nomad.datamodel.metainfo.eln.ELNSample', or a class.")
    if name.startswith(("custom:", "../")) or "." not in name:
        raise ValueError(f"{name} is a section of a project's schema file; use project.schemas or "
                         "SchemaPackage for those.")
    return name
