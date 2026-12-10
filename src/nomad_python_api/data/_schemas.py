"""Schemas in projects, and writing entries with an injected schema.

A *schema file* in a project (``definitions:``) defines section classes; NOMAD turns it
into a ``Schema`` entry. ``project.schemas.create()`` writes one from Python classes,
``project.schemas.upload()`` uploads an existing YAML/JSON file. ``create_entry`` writes
data typed by an injected schema and checks it before anything is uploaded.
"""

from __future__ import annotations

import enum
import functools
import json
import re
import tempfile
import time
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nomad.metainfo import MSection, Package

if TYPE_CHECKING:
    from ._data import Data
    from ._entry import Entry
    from ._project import Project
    from ._packages import SchemaPackage

_ID = r"[A-Za-z0-9_-]+"
# A schema file's section, as NOMAD writes it: "../upload/raw/<file>#..." (this project),
# "../uploads/<id>/raw/..." (another), and "../upload/<id>/raw/..." (what processing writes back);
# the same grammar as nomad-lab's parse_path ("/uploads?/<id or nothing>/raw/").
CUSTOM_REF = re.compile(r"^\.\./uploads?/(?:(?P<upload>[\w=-]+)/)?raw/(?P<path>[^#]+)#(?P<fragment>.*)$")


class ArchiveFormat(str, enum.Enum):
    """The format of an ``.archive`` file NOMAD reads: JSON (default) or YAML."""

    JSON = "json"
    YAML = "yaml"

    @property
    def suffix(self) -> str:
        return f".archive.{self.value}"


_SUFFIXES = {".archive.json": ArchiveFormat.JSON, ".archive.yaml": ArchiveFormat.YAML,
             ".archive.yml": ArchiveFormat.YAML}


def archive_file_name(file_name: str, format: ArchiveFormat | str | None = None) -> str:
    """``s5`` + ``format`` → ``s5.archive.json``/``s5.archive.yaml``; a full name is checked against ``format``."""
    if not isinstance(file_name, str) or not file_name or "/" in file_name or "\\" in file_name:
        raise ValueError("file_name is a file name without folders, such as 'sample_03'; pass folder= for the folder.")
    wanted = ArchiveFormat(format.lower() if isinstance(format, str) else format) if format is not None else None
    for suffix, found in _SUFFIXES.items():
        if file_name.endswith(suffix):
            if wanted is not None and wanted is not found:
                raise ValueError(f"{file_name!r} is a {found.value.upper()} file name, but format={wanted.value!r}; "
                                 f"pass {file_name[:-len(suffix)]!r} with format={wanted.value!r}, or drop format=.")
            return file_name
    stem, dot, extension = file_name.rpartition(".")
    if dot and extension.lower() in ("json", "yaml", "yml", "txt"):
        raise ValueError(f"NOMAD reads archive files named *.archive.json or *.archive.yaml; pass {stem!r} "
                         f"(the SDK adds the ending) or {stem + '.archive.json'!r}.")
    return file_name + (wanted or ArchiveFormat.JSON).suffix


def _format_of(file_name: str) -> ArchiveFormat:
    return next((found for suffix, found in _SUFFIXES.items() if file_name.endswith(suffix)), ArchiveFormat.JSON)


def is_custom_reference(name: object) -> bool:
    return isinstance(name, str) and CUSTOM_REF.match(name) is not None


class _Package:
    """One stored schema file and the native classes created by NOMAD Metainfo."""

    def __init__(self, data: Data, upload_id: str, path: str, raw: Mapping[str, Any],
                 entry_id: str | None = None) -> None:
        self._data, self.upload_id, self.path, self.entry_id = data, upload_id, path, entry_id
        self.raw = dict(raw)
        from ._metainfo import resolve_definition_proxies

        self.native = resolve_definition_proxies(Package.m_from_dict(dict(raw)))   # classes refer to each other
        self.name = self.native.name or path

    def reference(self, index: int, *, relative_to: str | None = None) -> str:
        prefix = "../upload" if relative_to == self.upload_id else f"../uploads/{self.upload_id}"
        return f"{prefix}/raw/{self.path}#/definitions/section_definitions/{index}"

    def index_of(self, fragment: str) -> int | None:
        part = fragment.rstrip("/").rsplit("/", 1)[-1]
        if part.isdecimal():
            index = int(part)
            return index if index < len(self.native.section_definitions) else None
        return next((i for i, definition in enumerate(self.native.section_definitions)
                     if definition.name == part), None)

    def names(self) -> list[str]:
        return [definition.name for definition in self.native.section_definitions]

    def section(self, index: int) -> type[MSection]:
        definition = self.native.section_definitions[index]
        if definition.section_cls is None:
            self.native.init_metainfo()
        return definition.section_cls


class SchemaRegistry:
    """Per-client custom schema packages, keyed by project and schema file."""

    def __init__(self, data: Data) -> None:
        self._data = data
        self._packages: dict[tuple[str, str], _Package | None] = {}
        self.failures: dict[tuple[str, str], str] = {}     # (project, file) -> why it could not be read

    def package(self, upload_id: str, path: str) -> _Package | None:
        key = (upload_id, path)
        if key not in self._packages:
            self._packages[key] = self._load(upload_id, path)
        return self._packages[key]

    def _load(self, upload_id: str, path: str) -> _Package | None:
        node = self._data.project(upload_id)[path]
        entry = getattr(node, "entry", None)
        if entry is None:
            return None
        entry.archive.m_load("definitions")
        if "definitions" not in entry.archive:
            return None
        definitions = entry.archive["definitions"]
        raw = definitions.m_to_dict() if isinstance(definitions, MSection) else definitions
        try:
            return _Package(self._data, upload_id, path, raw, entry.id)
        except Exception as error:                 # e.g. written by another NOMAD version
            self.failures[(upload_id, path)] = f"{type(error).__name__}: {error}"
            return None

    def lookup(self, reference: str, *, upload_id: str | None = None) -> type[MSection] | None:
        match = CUSTOM_REF.match(reference)
        if match is None:
            return None
        upload = match["upload"] or upload_id
        if upload is None:
            return None
        package = self.package(upload, match["path"])
        index = package.index_of(match["fragment"]) if package is not None else None
        return package.section(index) if index is not None else None

    def reference_for(self, cls: type, *, relative_to: str | None = None) -> str | None:
        """The ``m_def`` reference NOMAD resolves for a class read from a project's schema file.

        Such classes have qualified names like ``laboratory.LabSample`` that no Python
        module provides, so NOMAD cannot resolve them by name; it needs the schema file:
        ``../upload/raw/<file>#/definitions/section_definitions/<index>``.
        ``None`` for any other class (built-in, plugin, or defined locally).
        """
        for package in self._packages.values():
            if package is None:
                continue
            for index, definition in enumerate(package.native.section_definitions):
                if definition.section_cls is cls:
                    return package.reference(index, relative_to=relative_to)
        loaded = _loaded_reference(cls, relative_to)
        if loaded is not None:
            return loaded
        from ._schema_arg import origin_for

        origin = origin_for(self._data, cls)        # your class, read as the stored schema it stands for
        package = self.package(origin.upload_id, origin.path) if origin is not None else None
        place = package.index_of(origin.name) if package is not None and origin is not None else None
        return package.reference(place, relative_to=relative_to) if package is not None and place is not None else None

    def forget(self, upload_id: str | None = None, path: str | None = None) -> None:
        """Forget the packages of one project (or one file of it), or all of them."""
        for key in [key for key in self._packages
                    if (upload_id is None or key[0] == upload_id) and (path is None or key[1] == path)]:
            del self._packages[key]
            self.failures.pop(key, None)


def _loaded_reference(cls: type, relative_to: str | None) -> str | None:
    """The reference for a class nomad-lab built from a schema entry it loaded while reading data.

    Reading an entry resolves its ``m_def`` through the SDK's context, which loads the schema
    file's archive; such classes live in that archive's ``definitions``, not in ``project.schemas``.
    """
    from nomad.datamodel import EntryArchive

    from ._archive import SdkContext

    definition = getattr(cls, "m_def", None)
    root = definition.m_root() if definition is not None else None
    context = getattr(root, "m_context", None)
    if not isinstance(root, EntryArchive) or not isinstance(context, SdkContext):
        return None
    entry = context._entry
    upload = entry._upload_id or entry.project.id
    prefix = "../upload" if relative_to == upload else f"../uploads/{upload}"
    return f"{prefix}/raw/{entry.mainfile}#{definition.m_path()}"


class ProjectSchemas:
    """The schema files of one project and the section classes they define."""

    def __init__(self, project: Project) -> None:
        self._project = project

    def _packages(self) -> Iterator[_Package]:
        for entry in self._project.entries.filter(entry_type="Schema"):
            package = self._project._data._schemas.package(self._project.id, entry.mainfile)
            if package is not None:
                yield package

    def __iter__(self) -> Iterator[type[MSection]]:
        for package in self._packages():
            for index in range(len(package.names())):
                yield package.section(index)

    def names(self) -> list[str]:
        return [name for package in self._packages() for name in package.names()]

    @property
    def packages(self) -> list[SchemaPackage]:
        from ._packages import SchemaPackage

        return [SchemaPackage._make(self._project._data, upload_id=self._project.id, path=package.path)
                for package in self._packages()]

    def _find(self, name: str | type[MSection]) -> tuple[_Package, int]:
        wanted = _name_of(name)
        found = [(package, package.names().index(wanted)) for package in self._packages() if wanted in package.names()]
        if not found:
            raise KeyError(f"Project {self._project.id} has no schema section {wanted!r}. "
                           f"It has: {', '.join(self.names()) or 'none'}.")
        if len(found) > 1:
            files = ", ".join(package.path for package, _ in found)
            raise LookupError(f"{wanted!r} is defined in several schema files of project {self._project.id} "
                              f"({files}); pick one: project.schemas.packages, then package.section({wanted!r}).")
        return found[0]

    def __getitem__(self, name: str | type[MSection]) -> type[MSection]:
        package, index = self._find(name)
        return package.section(index)

    def reference(self, name: str | type[MSection]) -> str:
        package, index = self._find(name)
        return package.reference(index, relative_to=self._project.id)

    def create(
        self,
        *classes: type[MSection],
        file_name: str | None = None,
        format: ArchiveFormat | str | None = None,
        package_name: str | None = None,
        folder: str = "",
        replace_existing: bool = False,
        wait: bool = True,
        timeout: float = 600,
    ) -> SchemaPackage | None:
        """Write Python section classes as a schema file in the project; NOMAD processes it.

        ``file_name`` may be a bare name (``"lab_schema"``); ``format`` picks
        ``.archive.json`` (default) or ``.archive.yaml``. Returns the schema package, whose
        ``sections`` are the classes NOMAD stored; ``ProcessingFailedError`` if NOMAD
        cannot process the file.
        """
        if not classes:
            raise ValueError("Name the section classes to write, such as project.schemas.create(LabSample, ...).")
        name = package_name or (file_name.split(".")[0] if file_name else classes[0].m_def.name.lower())
        target = archive_file_name(file_name or name, format)
        _refuse_existing(self._project, folder, target, replace_existing)
        document = {"definitions": definitions_document(classes, name)}
        mainfile = _upload_document(self._project, document, target, folder, wait=wait, timeout=timeout)
        self._project._data._schemas.forget(self._project.id)
        if not wait:
            return None
        entry = check_processed(self._project, mainfile)
        _record_origins(self._project, classes, mainfile, entry.id)
        return self._package_object(mainfile)

    def upload(self, path: str | Path, *, folder: str = "", replace_existing: bool = False, wait: bool = True,
               timeout: float = 600) -> SchemaPackage | None:
        """Upload an existing schema file (``*.archive.yaml``/``*.archive.json`` with ``definitions``)."""
        source = Path(path)
        if not any(source.name.endswith(suffix) for suffix in _SUFFIXES):
            raise ValueError(f"{source.name!r}: NOMAD reads schema files named *.archive.yaml or *.archive.json.")
        if not source.is_file():
            raise FileNotFoundError(source)
        _refuse_existing(self._project, folder, source.name, replace_existing)
        target = self._project.files if not folder else _folder(self._project, folder)
        target.upload_files(files=[source], replace_existing=True, extract_archives=False, wait=wait, timeout=timeout)
        self._project._data._schemas.forget(self._project.id)
        if not wait:
            return None
        mainfile = f"{folder.strip('/')}/{source.name}" if folder else source.name
        check_processed(self._project, mainfile)
        return self._package_object(mainfile)

    def _package_object(self, mainfile: str) -> SchemaPackage:
        from ._packages import SchemaPackage

        return SchemaPackage._make(self._project._data, upload_id=self._project.id, path=mainfile)

    def __repr__(self) -> str:
        return f"<ProjectSchemas {self._project.id}>"


def _record_origins(project: Project, classes: Sequence[type[MSection]], path: str, schema_entry_id: str) -> None:
    """Remember where your classes are stored, so ``schema=HisPy`` finds them without IDs (this session).

    Every class you stored is recorded, also one this environment can import (a lab package installed
    here but not on the deployment): data written with it then refers to the stored file. Classes of
    nomad-lab and of NOMAD plugins are not: the deployment finds them by name, and they keep doing so.
    """
    from ._schema_arg import SchemaOrigin

    for cls in classes:
        if _upstream(cls):
            continue
        project._data._origins[cls] = SchemaOrigin(name=cls.m_def.name, upload_id=project.id, path=path,
                                                   schema_entry_id=schema_entry_id, endpoint=project._data.endpoint)


def _name_of(target: str | type[MSection]) -> str:
    return target if isinstance(target, str) else target.m_def.name


def definitions_document(classes: Sequence[type[MSection]], name: str) -> dict[str, Any]:
    """Serialize actual upstream section definitions as a NOMAD schema package."""
    definitions = []
    for cls in classes:
        definition = getattr(cls, "m_def", None)
        if definition is None:
            raise TypeError(f"{getattr(cls, '__name__', cls)!r} is not a native NOMAD section class.")
        definitions.append(definition.m_to_dict())
    _renumber_references(classes, definitions)
    return {"name": name, "section_definitions": definitions}


_SIBLING = re.compile(r"^/section_definitions/(\d+)(.*)$")


def _renumber_references(classes: Sequence[type[MSection]], definitions: list[dict[str, Any]]) -> None:
    """Point references between the written classes at their place in the file.

    nomad-lab writes a reference to a class of the same Python module as ``/section_definitions/<i>``,
    ``i`` counting every section class of that module and the path rooted at the package. The file
    holds only the classes passed, in their order, inside an archive's ``definitions``; so each is
    written as ``#/definitions/section_definitions/<place>``, the form NOMAD resolves in an archive
    (and serves back). A class the written ones use but that was not passed raises ``ValueError``
    instead of leaving a reference to the wrong class.
    """
    from nomad.metainfo import Package

    place = {id(cls.m_def): index for index, cls in enumerate(classes)}
    missing: set[str] = set()

    def renumber(value: Any, package: Any) -> Any:
        if isinstance(value, dict):
            return {key: renumber(item, package) for key, item in value.items()}
        if isinstance(value, list):
            return [renumber(item, package) for item in value]
        match = _SIBLING.match(value) if isinstance(value, str) else None
        if match is None:
            return value
        siblings = package.section_definitions
        target = siblings[int(match[1])] if int(match[1]) < len(siblings) else None
        if target is None or id(target) not in place:
            missing.add(target.name if target is not None else value)
            return value
        return f"#/definitions/section_definitions/{place[id(target)]}{match[2]}"

    for index, cls in enumerate(classes):
        package = cls.m_def.m_parent
        if isinstance(package, Package):
            definitions[index] = renumber(definitions[index], package)
    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"The classes to store use {names}, which is not among them; pass it too, such as "
                         f"project.schemas.create({names.split(', ')[0]}, {', '.join(c.__name__ for c in classes)}).")


def _refuse_existing(project: Project, folder: str, file_name: str, replace_existing: bool) -> None:
    """``FileExistsError`` when the file is already in the project, unless replacing is asked for."""
    if replace_existing:
        return
    from ..exceptions import RawFileNotFoundError

    path = f"{folder.strip('/')}/{file_name}" if folder else file_name
    try:
        project.files.refresh()
        project[path]
    except (RawFileNotFoundError, KeyError):
        return
    raise FileExistsError(f"{path} already exists in project {project.id}. Pass replace_existing=True to "
                          f"replace it (NOMAD then reprocesses it as the same entry).")


def _folder(project: Project, folder: str) -> Any:
    from ..exceptions import RawFileNotFoundError

    try:
        return project[folder]
    except RawFileNotFoundError:
        return project.files.create_folder(folder)


def _upload_document(project: Project, document: Mapping[str, Any], file_name: str, folder: str, *,
                     wait: bool, timeout: float) -> str:
    """Write ``document`` as JSON or YAML (by the file name) and upload it; returns the mainfile path."""
    with tempfile.TemporaryDirectory(prefix="nomad-sdk-") as directory:
        path = Path(directory) / file_name
        if _format_of(file_name) is ArchiveFormat.YAML:
            import yaml

            path.write_text(yaml.safe_dump(json.loads(json.dumps(document)), sort_keys=False, allow_unicode=True),
                            encoding="utf-8")
        else:
            path.write_text(json.dumps(document, indent=2, ensure_ascii=False), encoding="utf-8")
        target = project.files if not folder else _folder(project, folder)
        target.upload_files(files=[path], replace_existing=True, extract_archives=False, wait=wait, timeout=timeout)
    return f"{folder.strip('/')}/{file_name}" if folder else file_name


_SETTLE_DELAYS = (0.5, 1.0, 2.0, 4.0, 8.0, 15.0, 30.0)     # about 60 s in all (Central has needed > 20 s)


def _processed_entry(project: Project, mainfile: str) -> Entry | None:
    """The entry of a file NOMAD just processed, allowing for its file listing to catch up.

    Right after processing, Central can answer 404 for the new file or list it without its entry
    for a moment; both are retried briefly before the result counts.
    """
    from ..exceptions import RawFileNotFoundError

    for delay in (*_SETTLE_DELAYS, None):
        try:
            entry = project[mainfile].entry
        except RawFileNotFoundError:
            if delay is None:
                raise
            entry = None
        else:
            if entry is not None or delay is None:
                return entry
        time.sleep(delay or 0.0)
        project.files.refresh()
    return None


def check_processed(project: Project, mainfile: str) -> Entry:
    """The entry NOMAD made from ``mainfile``; ``ProcessingFailedError`` with NOMAD's messages if it failed."""
    from ..exceptions import ProcessingFailedError

    entry = _processed_entry(project, mainfile)
    if entry is None:
        raise ProcessingFailedError(mainfile, None, ["NOMAD did not create an entry for this file"])
    if entry._archive is not None:              # the file was rewritten: what was read from it is stale
        entry._archive.invalidate()
    entry._read_metadata()
    status = entry.metadata["process_status"] if "process_status" in entry.metadata else None
    if status == "FAILURE":
        errors = entry.metadata["processing_errors"] if "processing_errors" in entry.metadata else []
        raise ProcessingFailedError(mainfile, entry.id, [str(error) for error in errors or []])
    return entry


# ── writing entries ────────────────────────────────────────────────────────
SchemaLike = Any        # anything schema= accepts (see _schema_arg)


def create_entry(
    project: Project,
    data: MSection | Mapping[str, Any],
    *,
    file_name: str,
    schema: SchemaLike = None,
    format: ArchiveFormat | str | None = None,
    folder: str = "",
    m_def: str | None = None,
    strict: bool = True,
    replace_existing: bool = False,
    check_deployment: bool = True,
    wait: bool = True,
    timeout: float = 600,
) -> Entry | None:
    """Write ``data`` as an archive entry file, checked against ``schema`` first.

    ``schema`` is anything ``schema=`` accepts: a section class (built-in, plugin, generated,
    or written with ``project.schemas.create``), a ``SchemaPackage``, an ``Entry``, a definition
    ID, a schema reference, ``entry_id:<schema entry>.<Name>``, ``plugins.<name>``, a
    ``DataModelBinding``, or ``"embed"`` (the data's class is written into the same file).
    ``check_deployment``: compare a plugin class's fields with the deployment's first. ``data`` is an instance or a dict; a
    dict is checked field by field (``strict``: no type conversions). ``m_def`` defaults
    to what NOMAD resolves: the schema-file reference for a class from a project's
    schema file, else the class name of a nomad-lab or installed plugin class.
    """
    from ._validate import check_data_section, check_instance, check_values, raise_problems

    target = archive_file_name(file_name, format)
    _refuse_existing(project, folder, target, replace_existing)
    cls, package = _schema_class(project, data, schema)
    if isinstance(data, Mapping):
        raise_problems(cls.m_def.name, check_values(cls, data, strict=strict))
        section = cls.m_from_dict(dict(data))
    elif isinstance(data, MSection):
        raise_problems(type(data).m_def.name, check_instance(data))
        if schema is not None and schema != "embed" and package is None and not isinstance(data, cls):
            from ..exceptions import DataModelMismatchError

            raise DataModelMismatchError(cls.m_def.qualified_name(), type(data).m_def.qualified_name())
        section = data if package is None else _as_stored(data, cls, project._data)
    else:
        raise TypeError("data must be a native NOMAD section or a dict of values.")
    problem = check_data_section(type(section))
    if problem:
        raise_problems(type(section).m_def.name, [problem])

    from ._compat import warn_plugin_version

    warn_plugin_version(project._data, type(section))
    values = _data_values(section, project)
    if schema == "embed":
        classes = _local_closure(type(section))
        document = {"definitions": definitions_document(classes, type(section).m_def.name.lower()),
                    "data": {**values, "m_def": "#/definitions/section_definitions/0"}}
    else:
        if m_def is None:
            m_def = project._data._schemas.reference_for(type(section), relative_to=project.id)
        if m_def is None:
            _require_importable(type(section))
            if check_deployment:
                from ._schema_arg import check_deployment as check

                check(project._data, type(section))
        if m_def is not None:
            values["m_def"] = m_def
        document = {"data": values}
    mainfile = _upload_document(project, document, target, folder, wait=wait, timeout=timeout)
    if not wait:
        return None
    return check_processed(project, mainfile)


def _data_values(section: MSection, project: Project) -> dict[str, Any]:
    """``section`` serialized as an archive's ``data``, with references written so NOMAD resolves them.

    nomad-lab writes a reference from a section that is not in an archive as a bare path:
    a reference inside the new data loses its ``/data`` prefix, and one to another entry's
    section (``sample=sample_entry.data``) becomes ``/data`` — the new entry itself. The
    section is serialized as the archive's ``data`` and references into other entries are
    written as ``../upload/archive/<entry_id>#<path>``.
    """
    from nomad.datamodel import EntryArchive

    holder = EntryArchive() if section.m_parent is None else None
    if holder is not None:
        holder.data = section
    try:
        values = section.m_to_dict(with_meta=True)
        for current in (section, *section.m_all_contents()):
            fixes = _external_references(current, project)
            m_def = _nested_m_def(current, section, project)
            if not fixes and m_def is None:
                continue
            node: Any = values
            for part in current.m_path().split("/")[2:]:          # below /data
                node = node[int(part)] if part.isdecimal() else node[part]
            for name, written in fixes.items():
                node[name] = written
            if m_def == "":
                node.pop("m_def", None)
            elif m_def is not None:
                node["m_def"] = m_def
    finally:
        if holder is not None:
            holder.data = None
    return values


def _write_nested_m_defs(section: MSection, values: dict[str, Any], project: Project) -> None:
    """Write each nested section's ``m_def`` in ``values`` (``section`` serialized) as NOMAD resolves it."""
    for current in section.m_all_contents():
        m_def = _nested_m_def(current, section, project)
        if m_def is None:
            continue
        node: Any = values
        for part in current.m_path().split("/")[2:]:              # below /data
            node = node[int(part)] if part.isdecimal() else node[part]
        if m_def == "":
            node.pop("m_def", None)
        else:
            node["m_def"] = m_def


def _nested_m_def(current: MSection, root: MSection, project: Project) -> str | None:
    """How a nested section's ``m_def`` must be written: ``""`` to drop it, a reference, or None to keep it.

    nomad-lab writes a nested section's ``m_def`` as its qualified name, which for a class of a
    project's schema file (``my_lab.Layer``) no module provides. When the class is the one the
    subsection declares, NOMAD needs no ``m_def``; another class of a schema file gets its reference.
    """
    if current is root:
        return None
    cls = type(current)
    reference = project._data._schemas.reference_for(cls, relative_to=project.id)
    if reference is None:
        return None             # not a schema file's class: NOMAD imports it by name (also when the names clash)
    declared = current.m_parent_sub_section.sub_section.m_resolved() if current.m_parent_sub_section else None
    return "" if declared is cls.m_def else reference


def _external_references(section: MSection, project: Project) -> dict[str, Any]:
    """Reference quantities of ``section`` that point into another entry, written as archive references."""
    from nomad.metainfo import Reference

    from ._archive import SdkContext

    fixes: dict[str, Any] = {}
    for name, quantity in section.m_def.all_quantities.items():
        if not isinstance(quantity.type, Reference) or name not in section.__dict__:
            continue
        raw = section.__dict__[name]
        items = raw if isinstance(raw, list) else [raw]
        written: list[Any] = []
        changed = False
        for item in items:
            root = item.m_root() if isinstance(item, MSection) else None
            context = getattr(root, "m_context", None)
            if isinstance(context, SdkContext):
                target = context._entry
                upload = target._upload_id
                prefix = "../upload" if upload in (None, project.id) else f"../uploads/{upload}"
                written.append(f"{prefix}/archive/{target.id}#{item.m_path()}")
                changed = True
            else:
                written.append(None)
        if changed:
            current = section.m_to_dict(with_meta=False).get(name)
            current_items = current if isinstance(current, list) else [current]
            merged = [w if w is not None else c for w, c in zip(written, current_items)]
            fixes[name] = merged if isinstance(raw, list) else merged[0]
    return fixes


def _schema_class(project: Project, data: Any, schema: SchemaLike) -> tuple[type[MSection], Any]:
    """``(class to build/check with, schema package or None)`` for an injected ``schema`` (see ``_schema_arg``)."""
    from ._schema_arg import for_create

    return for_create(project, data, schema)


def _as_stored(local: MSection, stored_cls: type[MSection], data: Any = None) -> MSection:
    """Your local class's instance rebuilt as the class NOMAD stored, after checking both have the same fields."""
    from ..exceptions import SchemaMismatchError

    if type(local) is stored_cls:
        return local
    from ._identity import definition_fingerprint

    if definition_fingerprint(type(local)) == definition_fingerprint(stored_cls) and _references_known(local, data):
        return local        # the same definition: written as is, each class with its stored reference
    problems = _field_differences(type(local), stored_cls)
    if problems:
        raise SchemaMismatchError(stored_cls.m_def.name, [
            *problems, "update the stored schema with project.schemas.create(...) or use its classes"])
    return stored_cls.m_from_dict(local.m_to_dict())


def _references_known(local: MSection, data: Any) -> bool:
    """Every nested section has the class its subsection declares, or one whose stored file is known."""
    from ._schema_arg import origin_for

    for current in local.m_all_contents():
        declared = current.m_parent_sub_section.sub_section.m_resolved() if current.m_parent_sub_section else None
        cls = type(current)
        if declared is cls.m_def or _upstream(cls) or origin_for(data, cls) is not None:
            continue
        return False
    return True


def _signature(cls: type[MSection]) -> dict[str, tuple[Any, ...]]:
    """Fields of a class by name, independent of the module or package the class lives in."""
    from nomad.metainfo import Reference

    fields: dict[str, tuple[Any, ...]] = {}
    for name, quantity in cls.m_def.all_quantities.items():
        if isinstance(quantity.type, Reference):
            target = getattr(quantity.type, "target_section_def", None)
            kind = f"reference to {target.m_resolved().name}" if target is not None else "reference"
        else:
            standard = getattr(quantity.type, "standard_type", None)
            kind = standard() if callable(standard) else str(quantity.type)
        fields[name] = ("quantity", kind, str(quantity.unit) if quantity.unit is not None else None,
                        tuple(quantity.shape or ()))
    for name, sub in cls.m_def.all_sub_sections.items():
        fields[name] = ("subsection", sub.sub_section.m_resolved().name, bool(sub.repeats))
    return fields


def _field_differences(local: type[MSection], stored: type[MSection], where: str = "",
                       seen: set[tuple[int, int]] | None = None) -> list[str]:
    """How your local class differs from the stored one, field by field (subsections included)."""
    seen = seen if seen is not None else set()
    key = (id(local.m_def), id(stored.m_def))     # by definition, not name: two nested `Step`s are two sections
    if key in seen:
        return []
    seen.add(key)
    prefix = where or local.m_def.name
    mine, theirs = _signature(local), _signature(stored)
    problems = [f"{prefix}.{name}: only in your class" for name in sorted(set(mine) - set(theirs))]
    problems += [f"{prefix}.{name}: only in the stored schema" for name in sorted(set(theirs) - set(mine))]
    for name in sorted(set(mine) & set(theirs)):
        if mine[name] != theirs[name]:
            problems.append(f"{prefix}.{name}: yours is {mine[name][1:]}, stored is {theirs[name][1:]}")
        elif mine[name][0] == "subsection":
            problems += _field_differences(local.m_def.all_sub_sections[name].sub_section.m_resolved().section_cls,
                                           stored.m_def.all_sub_sections[name].sub_section.m_resolved().section_cls,
                                           f"{prefix}.{name}", seen)
    return problems


def _local_closure(cls: type[MSection]) -> list[type[MSection]]:
    """``cls`` and the classes it uses (bases, subsections, references) that NOMAD cannot import by name."""
    from nomad.metainfo import Reference

    seen: list[type[MSection]] = []
    pending = [cls]
    while pending:
        current = pending.pop(0)
        if current in seen or (current is not cls and _importable(current)):
            continue
        seen.append(current)
        definition = current.m_def
        related = [base.section_cls for base in definition.base_sections]
        related += [sub.sub_section.m_resolved().section_cls for sub in definition.sub_sections]
        related += [q.type.target_section_def.m_resolved().section_cls for q in definition.quantities
                    if isinstance(q.type, Reference) and getattr(q.type, "target_section_def", None) is not None]
        pending.extend(c for c in related if isinstance(c, type) and issubclass(c, MSection))
    return seen


_INSTALLED_ROOTS: dict[str, bool] = {}


def _importable(cls: type[MSection]) -> bool:
    from ._compat import installed

    name = cls.m_def.qualified_name()
    root = name.split(".", 1)[0]
    if root in ("__main__", "") or name.startswith("entry_id:"):
        return False
    known = _INSTALLED_ROOTS.get(root)
    if known is None:                       # a metadata lookup: once per top-level module and process
        known = _INSTALLED_ROOTS[root] = installed(root) is not None
    return known


@functools.lru_cache(maxsize=1)
def _plugin_roots() -> frozenset[str]:
    """Top-level modules of the installed NOMAD plugins (``nomad.plugin`` entry points; read once)."""
    from importlib.metadata import entry_points

    return frozenset(point.value.split(":", 1)[0].split(".", 1)[0] for point in entry_points(group="nomad.plugin"))


def _upstream(cls: type[MSection]) -> bool:
    """A class of nomad-lab or of an installed NOMAD plugin: the deployment resolves it by its name."""
    root = cls.m_def.qualified_name().split(".", 1)[0]
    return _importable(cls) and (root == "nomad" or root in _plugin_roots())


def _require_importable(cls: type[MSection]) -> None:
    """Refuse a class NOMAD cannot find by name: one defined in a script, notebook or unpublished module.

    NOMAD resolves a dotted ``m_def`` by importing its module, so the module has to
    belong to an installed package (nomad-lab or a plugin). Your own sections must be
    published first; ``project.schemas.create()`` writes them as a schema file.
    """
    if _importable(cls):
        return
    from ..exceptions import SchemaNotStoredError

    name = cls.m_def.qualified_name()
    raise SchemaNotStoredError(
        cls.__name__, f"NOMAD cannot find {name}: it is not part of an installed package or of a schema file "
                      f"in a project. Choose one:", [
            f"store it once, then use it everywhere: project.schemas.create({cls.__name__}, file_name=...), "
            f"then schema={cls.__name__}",
            "use a stored schema: schema='<definition ID>', schema='entry_id:<schema entry>.<Name>', "
            "an Entry, or a SchemaPackage (client.data.schema_package(...))",
            "put the definition into the entry's own file: schema='embed'"])


def save_entry_changes(entry: Entry, *, wait: bool = True, timeout: float = 600) -> Entry:
    """Rewrite an entry's ``.archive.json``/``.archive.yaml`` file from its connected native ``data`` section."""
    from ._validate import check_instance, raise_problems

    if entry._archive is None or "data" not in entry._archive:
        return entry
    mainfile = entry.mainfile
    if not any(mainfile.endswith(suffix) for suffix in _SUFFIXES):
        raise ValueError(f"{mainfile} is not an .archive.json/.archive.yaml file; upload its source file instead.")
    raise_problems(type(entry.data).m_def.name, check_instance(entry.data))
    text = entry.project[mainfile].read_text()
    if _format_of(mainfile) is ArchiveFormat.YAML:
        import yaml

        document = yaml.safe_load(text) or {}
    else:
        document = json.loads(text)
    original = (document.get("data") or {}).get("m_def")
    # stable_references writes m_def as ``name@definition_id`` (which NOMAD resolves by ID)
    # instead of rebuilding a reference from the loaded definitions; that fails for a
    # project's schema file read into another entry. The root m_def is set below.
    values = entry.data.m_to_dict(stable_references=True)
    values.pop("m_def", None)
    _write_nested_m_defs(entry.data, values, entry.project)  # stable_references names nested classes "<file>.X@<id>"
    cls = type(entry.data)
    qualified = cls.m_def.qualified_name()
    # Keep the file's own m_def; otherwise the schema-file reference or an installed class's name.
    m_def = (original or entry._data._schemas.reference_for(cls, relative_to=entry.project.id)
             or (qualified if not qualified.startswith("entry_id:") else None))
    document["data"] = {"m_def": m_def, **values} if m_def else values
    folder, _, name = mainfile.rpartition("/")
    _upload_document(entry.project, document, name, folder, wait=wait, timeout=timeout)
    entry._changes = {}
    entry._archive = None
    if wait:
        check_processed(entry.project, mainfile)
    return entry


__all__ = ["ArchiveFormat", "ProjectSchemas", "SchemaRegistry", "archive_file_name", "check_processed",
           "create_entry", "definitions_document", "is_custom_reference", "save_entry_changes"]
