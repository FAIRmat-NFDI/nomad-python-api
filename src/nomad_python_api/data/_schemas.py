"""Custom schemas at runtime: definitions read from NOMAD, your classes, drafts, and publishing.

A custom schema lives in NOMAD as an entry (a schema file such as
``schema.archive.yaml``) whose archive holds ``definitions``. Data that uses it names
its definition in ``m_def``, for example
``../upload/raw/schema.archive.yaml#/definitions/section_definitions/0``. The SDK reads
those definitions once per client and builds a class for each section, so custom data
is typed like built-in data. If your ``schemas.py`` declares a class with the same
section name, that class becomes the base of the built class and is checked against
NOMAD's definition.
"""

from __future__ import annotations

import json
import re
import tempfile
import warnings
from collections.abc import Iterator, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pint

from .. import units
from ..exceptions import SchemaMismatchError
from ..models._definitions import (QuantityDefinition, SectionDefinition, SubSectionDefinition, register_runtime,
                                   section_class)

if TYPE_CHECKING:
    from ._archive import Section
    from ._objects import Entry, Data, Project
    from ._packages import SchemaPackage

_ID = r"[A-Za-z0-9_-]+"
CUSTOM_REF = re.compile(rf"^(?:\.\./upload|\.\./uploads/(?P<upload>{_ID}))/raw/(?P<path>[^#]+)#(?P<fragment>.*)$")
_NUMPY_FLOAT = ("float", "double")
_ENTRY_DATA = "nomad.datamodel.data.EntryData"
_ARCHIVE_SECTION = "nomad.datamodel.data.ArchiveSection"


def is_custom_reference(name: object) -> bool:
    return isinstance(name, str) and CUSTOM_REF.match(name) is not None


# ── NOMAD's serialized definitions → SDK definitions ───────────────────────────
def _type_of(spec: Mapping[str, Any]) -> tuple[str, tuple[str, ...], str]:
    t = spec.get("type")
    if isinstance(t, str):
        t = {"type_kind": "python", "type_data": t}
    kind, data = (t or {}).get("type_kind"), (t or {}).get("type_data")
    if kind == "enum" or isinstance(data, list):
        return "enum", tuple(str(v) for v in data or ()), ""
    if kind == "reference":
        return "reference", (), str(data or "")
    text = str(data or "").lower()
    if "datetime" in text:
        return "datetime", (), ""
    for key, value in (("bool", "bool"), ("int", "int"), *((k, "float") for k in _NUMPY_FLOAT), ("str", "str"),
                       ("json", "json")):
        if key in text:
            return value, (), ""
    return "other", (), ""


def _items(value: Any) -> list[tuple[str, dict[str, Any]]]:
    """Definitions come as lists of dicts with ``name`` or as dicts by name; accept both."""
    if isinstance(value, Mapping):
        return [(name, dict(spec or {})) for name, spec in value.items()]
    return [(spec.get("name", ""), dict(spec)) for spec in value or []]


class _Package:
    """One schema file's definitions, built into classes on demand."""

    def __init__(self, data: Data, upload_id: str, path: str, raw: Mapping[str, Any]) -> None:
        self._data, self.upload_id, self.path = data, upload_id, path
        self.name = raw.get("name") or path
        self._specs = _items(raw.get("section_definitions"))
        self._classes: dict[int, type] = {}

    def reference(self, index: int, *, relative_to: str | None = None) -> str:
        prefix = "../upload" if relative_to == self.upload_id else f"../uploads/{self.upload_id}"
        return f"{prefix}/raw/{self.path}#/definitions/section_definitions/{index}"

    def index_of(self, fragment: str) -> int | None:
        part = fragment.rstrip("/").rsplit("/", 1)[-1]
        if re.fullmatch(r"\d+", part):
            return int(part) if int(part) < len(self._specs) else None
        return next((i for i, (name, _) in enumerate(self._specs) if name == part), None)

    def names(self) -> list[str]:
        return [name for name, _ in self._specs]

    def section(self, index: int) -> type:
        if index not in self._classes:
            self._classes[index] = self._build(index)
        return self._classes[index]

    def _resolve(self, name: str) -> str:
        """A subsection or base target: inner references become full custom references."""
        if name.startswith("#"):
            index = self.index_of(name)
            return self.reference(index) if index is not None else name
        return name

    def _build(self, index: int) -> type:
        from ..schema import registered
        from ._archive import Section

        name, spec = self._specs[index]
        quantities = {}
        for qname, q in _items(spec.get("quantities")):
            kind, values, target = _type_of(q)
            shape = tuple(q.get("shape") or ())
            quantities[qname] = QuantityDefinition(qname, kind, unit=q.get("unit") or None, shape=shape,
                                                   values=values, description=q.get("description") or "",
                                                   target=target)
        sub_sections = {}
        for sname, sub in _items(spec.get("sub_sections")):
            target = sub.get("sub_section") or sub.get("section_def") or sub.get("section") or ""
            sub_sections[sname] = SubSectionDefinition(sname, self._resolve(str(target)), bool(sub.get("repeats")))
        bases: list[type] = []
        for base in spec.get("base_sections") or [_ARCHIVE_SECTION]:
            base = self._resolve(str(base))
            cls = section_class(base) or (self._data._schemas.lookup(base) if is_custom_reference(base)
                                          else self._data._plugins.lookup(base))   # a plugin section
            if cls is not None and cls not in bases:
                bases.append(cls)
        definition = SectionDefinition(self.reference(index), quantities, sub_sections,
                                       spec.get("description") or "", label=name)
        user = registered(name)
        if user is not None:
            _check(user, definition)
            bases = [user, *(b for b in bases if not issubclass(user, b))]
        bases = bases or [Section]
        try:
            cls = type(name, tuple(bases), {"__slots__": (), "_m_definition": definition,
                                            "__module__": __name__, "__doc__": definition.description or None})
        except TypeError:  # inconsistent order of bases: keep the user's class and its own bases
            cls = type(name, (bases[0],), {"__slots__": (), "_m_definition": definition, "__module__": __name__})
        definition.cls = cls
        register_runtime(definition)
        return cls


def _check(user: type, definition: SectionDefinition) -> None:
    """Compare a class from ``schemas.py`` with the schema NOMAD has; raise or warn on differences."""
    declared: SectionDefinition = user.__dict__["_m_definition"]
    problems = []
    for name, q in declared.quantities.items():
        actual = definition.quantities.get(name)
        if actual is None:
            problems.append(f"{name!r} is not in the schema")
            continue
        if q.type != actual.type and not {q.type, actual.type} <= {"int", "float"}:
            problems.append(f"{name!r} is {actual.type} in the schema, not {q.type}")
        if q.unit and actual.unit and units.unit(q.unit).dimensionality != units.unit(actual.unit).dimensionality:
            problems.append(f"{name!r} has unit {actual.unit} in the schema, not a unit like {q.unit}")
        elif bool(q.unit) != bool(actual.unit):
            problems.append(f"{name!r} has {'unit ' + actual.unit if actual.unit else 'no unit'} in the schema")
    for name in declared.sub_sections:
        if name not in definition.sub_sections:
            problems.append(f"subsection {name!r} is not in the schema")
    if problems:
        if getattr(user, "_m_strict", True):
            raise SchemaMismatchError(declared.name, problems)
        warnings.warn(str(SchemaMismatchError(declared.name, problems)), stacklevel=3)


class SchemaRegistry:
    """Per client: custom schema packages read from NOMAD, by project and file."""

    def __init__(self, data: Data) -> None:
        self._data = data
        self._packages: dict[tuple[str, str], _Package | None] = {}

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
        return _Package(self._data, upload_id, path, entry.archive["definitions"].m_to_dict())

    def lookup(self, reference: str, *, upload_id: str | None = None) -> type | None:
        """The class for a custom ``m_def`` such as ``../upload/raw/x.archive.yaml#/definitions/…/0``."""
        match = CUSTOM_REF.match(reference)
        if match is None:
            return None
        upload = match["upload"] or upload_id
        if upload is None:
            return None
        package = self.package(upload, match["path"])
        index = package.index_of(match["fragment"]) if package is not None else None
        return package.section(index) if index is not None else None

    def forget(self, upload_id: str) -> None:
        for key in [k for k in self._packages if k[0] == upload_id]:
            del self._packages[key]


# ── a project's schemas ────────────────────────────────────────────────────────
class ProjectSchemas:
    """The custom schemas defined in one project: list them, get a class, or publish new ones."""

    def __init__(self, project: Project) -> None:
        self._project = project

    def _packages(self) -> Iterator[_Package]:
        data = self._project._data
        for entry in self._project.entries.filter(entry_type="Schema"):
            package = data._schemas.package(self._project.id, entry.mainfile)
            if package is not None:
                yield package

    def __iter__(self) -> Iterator[type]:
        for package in self._packages():
            for index in range(len(package.names())):
                yield package.section(index)

    def names(self) -> list[str]:
        return [name for package in self._packages() for name in package.names()]

    @property
    def packages(self) -> list[SchemaPackage]:
        """The project's schema files as `SchemaPackage` objects (one search, plus each file's definitions)."""
        from ._packages import SchemaPackage

        data = self._project._data
        return [SchemaPackage._make(data, upload_id=self._project.id, path=package.path)
                for package in self._packages()]

    def __getitem__(self, name: str | type) -> type:
        wanted = _name_of(name)
        for package in self._packages():
            if wanted in package.names():
                return package.section(package.names().index(wanted))
        raise KeyError(f"Project {self._project.id} has no schema section {wanted!r}. "
                       f"It has: {', '.join(self.names()) or 'none'}.")

    def reference(self, name: str | type) -> str:
        """The ``m_def`` that data in this project uses for the section."""
        wanted = _name_of(name)
        for package in self._packages():
            if wanted in package.names():
                return package.reference(package.names().index(wanted), relative_to=self._project.id)
        raise KeyError(f"Project {self._project.id} has no schema section {wanted!r}.")

    def publish(self, *classes: type, file_name: str = "schemas.archive.json", package_name: str | None = None,
                folder: str = "", wait: bool = True, timeout: float = 600) -> list[type]:
        """Write the classes as a NOMAD schema file into the project and return the built classes."""
        if not classes:
            raise ValueError("Name the classes to publish, such as publish(LabSample).")
        if not file_name.endswith(".archive.json"):
            raise ValueError("Schema files must end with .archive.json.")
        document = {"definitions": definitions_document(classes, package_name or file_name.split(".")[0])}
        _upload_json(self._project, document, file_name, folder, wait=wait, timeout=timeout)
        self._project._data._schemas.forget(self._project.id)
        return [self[cls] for cls in classes] if wait else []

    def __repr__(self) -> str:
        return f"<ProjectSchemas {self._project.id}>"


def _name_of(target: str | type) -> str:
    if isinstance(target, str):
        return target
    definition = target.__dict__.get("_m_definition") or getattr(target, "_m_definition", None)
    return definition.name if definition is not None else target.__name__


def definitions_document(classes: Sequence[type], name: str) -> dict[str, Any]:
    """NOMAD's serialized form of the classes' definitions (a schema package)."""
    order = list(classes)
    position = {cls.__dict__["_m_definition"].qualified_name: i for i, cls in enumerate(order)}
    sections = []
    for cls in order:
        definition: SectionDefinition = cls.__dict__["_m_definition"]
        bases = []
        for base in cls.__bases__:
            own = base.__dict__.get("_m_definition")
            if own is None:
                continue                        # CustomSection itself
            if own.qualified_name in position:
                bases.append(f"#/definitions/section_definitions/{position[own.qualified_name]}")
            elif base.__module__.startswith("nomad_python_api.models") or not own.qualified_name.startswith(
                    ("custom:", "../")):
                bases.append(own.qualified_name)       # a built-in or an installed plugin section
        quantities = []
        for q in definition.quantities.values():
            spec: dict[str, Any] = {"name": q.name, "type": _serialized_type(q, position)}
            if q.unit:
                spec["unit"] = q.unit
            if q.shape:
                spec["shape"] = list(q.shape)
            if q.description:
                spec["description"] = q.description
            quantities.append(spec)
        subs = []
        for s in definition.sub_sections.values():
            if s.section not in position:
                raise ValueError(f"{definition.name}.{s.name}: publish its section class in the same call.")
            subs.append({"name": s.name, "sub_section": f"#/definitions/section_definitions/{position[s.section]}",
                         "repeats": s.repeats})
        section: dict[str, Any] = {"name": definition.name, "quantities": quantities}
        if bases:
            section["base_sections"] = bases
        if subs:
            section["sub_sections"] = subs
        if definition.description:
            section["description"] = definition.description
        sections.append(section)
    return {"name": name, "section_definitions": sections}


def _serialized_type(q: QuantityDefinition, position: Mapping[str, int]) -> dict[str, Any]:
    if q.type == "enum":
        return {"type_kind": "enum", "type_data": list(q.values)}
    if q.type == "reference":
        target = f"#/definitions/section_definitions/{position[q.target]}" if q.target in position else q.target
        if target.startswith("custom:"):
            raise ValueError(f"{q.name}: publish the referenced section class in the same call.")
        return {"type_kind": "reference", "type_data": target}
    if q.type == "datetime":
        return {"type_kind": "custom", "type_data": "nomad.metainfo.data_type.Datetime"}
    if q.type == "float":
        return {"type_kind": "numpy", "type_data": "float64"}
    if q.type == "int":
        return {"type_kind": "python", "type_data": "int"}
    return {"type_kind": "python", "type_data": q.type}


# ── values as stored in archive files ──────────────────────────────────────────
def stored_value(definition: SectionDefinition | None, name: str, value: Any) -> Any:
    """Turn a Python value into what an archive file stores for this quantity or subsection."""
    from ._archive import ArchiveReference, Section
    from ._objects import Entry

    sub = definition.all_sub_sections.get(name) if definition else None
    quantity = definition.all_quantities.get(name) if definition else None
    if definition is not None and sub is None and quantity is None:
        names = sorted(set(definition.all_quantities) | set(definition.all_sub_sections))
        raise AttributeError(f"{definition.name} has no quantity or subsection {name!r}. "
                             f"It has: {', '.join(names)}.")
    if sub is not None:
        items = value if sub.repeats else [value]
        if sub.repeats and not isinstance(value, (list, tuple)):
            raise TypeError(f"{name} repeats: pass a list of sections.")
        stored = [item._values if isinstance(item, Section) else dict(item) for item in items]
        return stored if sub.repeats else stored[0]
    if isinstance(value, Section):
        if value._entry is None:
            raise ValueError(f"{name}: a reference needs a section that is stored in NOMAD.")
        entry = value._entry
        return f"../uploads/{entry.project.id}/archive/{entry.id}#{value.m_path()}"
    if isinstance(value, Entry):
        return f"../uploads/{value.project.id}/archive/{value.id}#/data"
    if isinstance(value, ArchiveReference):
        return str(value)
    if isinstance(value, (units.Quantity, pint.Quantity)):
        pint_value = value.as_pint() if isinstance(value, units.Quantity) else value
        if quantity is None or not quantity.unit:
            raise ValueError(f"{name} has no unit; pass a plain value.")
        return _plain(pint_value.to(quantity.unit).magnitude)
    if isinstance(value, datetime):
        return value.isoformat()
    if quantity is not None and quantity.values and value not in quantity.values:
        raise ValueError(f"{value!r} is not an allowed value of {name}: {', '.join(quantity.values)}.")
    return value


def _plain(magnitude: Any) -> Any:
    if hasattr(magnitude, "tolist"):
        return magnitude.tolist()
    return float(magnitude) if isinstance(magnitude, (int, float)) else magnitude


def _upload_json(project: Project, document: Mapping[str, Any], file_name: str, folder: str, *,
                 wait: bool, timeout: float) -> None:
    with tempfile.TemporaryDirectory(prefix="nomad-sdk-") as directory:
        path = Path(directory) / file_name
        path.write_text(json.dumps(document, indent=2, ensure_ascii=False), encoding="utf-8")
        target = project.files
        if folder:
            from ..exceptions import RawFileNotFoundError

            try:
                target = project[folder]
            except RawFileNotFoundError:
                target = project.files.create_folder(folder)
        target.upload_files(files=[path], replace_existing=True, extract_archives=False, wait=wait, timeout=timeout)


def create_entry(project: Project, data: Section, *, file_name: str, folder: str = "", m_def: str | None = None,
                 wait: bool = True, timeout: float = 600) -> Entry | None:
    """Write ``data`` as ``{"data": …}`` to an ``.archive.json`` file in the project; return its entry."""
    if not file_name.endswith(".archive.json"):
        raise ValueError("Entry files must end with .archive.json, such as sample_03.archive.json.")
    definition = type(data)._m_definition if hasattr(type(data), "_m_definition") else None
    if m_def is None:
        if definition is None:
            raise ValueError("Pass m_def=, or data built from a schema class.")
        if definition.qualified_name.startswith("custom:"):
            m_def = project.schemas.reference(definition.name)
        elif is_custom_reference(definition.qualified_name):
            m_def = _relative(definition.qualified_name, project.id)
        else:
            m_def = definition.qualified_name
    from ..schema import normalize

    normalize(data)
    document = {"data": {"m_def": m_def, **data._values}}
    _upload_json(project, document, file_name, folder, wait=wait, timeout=timeout)
    if not wait:
        return None
    mainfile = f"{folder.strip('/')}/{file_name}" if folder else file_name
    return project[mainfile].entry


def _relative(reference: str, upload_id: str) -> str:
    match = CUSTOM_REF.match(reference)
    if match and match["upload"] == upload_id:
        return f"../upload/raw/{match['path']}#{match['fragment']}"
    return reference


def save_entry_changes(entry: Entry, *, wait: bool = True, timeout: float = 600) -> Entry:
    """Write pending ``entry.data`` changes into the entry's ``.archive.json`` mainfile."""
    from ..schema import normalize

    if entry._archive is not None and "data" in entry._archive._values:
        normalize(entry.data)                  # may record more changes
    changes = entry._changes
    if not changes:
        return entry
    mainfile = entry.mainfile
    if not mainfile.endswith(".archive.json"):
        raise ValueError(f"{mainfile} is not an .archive.json file, so the SDK cannot rewrite it. Change the file "
                         "and upload it with folder.upload_files(), or create the entry with create_entry().")
    file = entry.project[mainfile]
    document = json.loads(file.read_text())
    for path, value in changes.items():
        node: Any = document
        for part in path[:-1]:
            node = node[part]
        node[path[-1]] = value
    folder, _, name = mainfile.rpartition("/")
    with tempfile.TemporaryDirectory(prefix="nomad-sdk-") as directory:
        local = Path(directory) / name
        local.write_text(json.dumps(document, indent=2, ensure_ascii=False), encoding="utf-8")
        target = entry.project[folder] if folder else entry.project.files
        target.upload_files(files=[local], replace_existing=True, extract_archives=False, wait=wait, timeout=timeout)
    entry._changes = {}
    entry._archive = None
    return entry
