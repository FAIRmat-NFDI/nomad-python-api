"""Stored custom schema packages represented by native NOMAD Metainfo."""

from __future__ import annotations

import json
import re
import tempfile
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nomad.metainfo import MSection, Package

if TYPE_CHECKING:
    from ._objects import Data, Entry, Project
    from ._packages import SchemaPackage

_ID = r"[A-Za-z0-9_-]+"
CUSTOM_REF = re.compile(rf"^(?:\.\./upload|\.\./uploads/(?P<upload>{_ID}))/raw/(?P<path>[^#]+)#(?P<fragment>.*)$")


def is_custom_reference(name: object) -> bool:
    return isinstance(name, str) and CUSTOM_REF.match(name) is not None


class _Package:
    """One stored schema file and the native classes created by NOMAD Metainfo."""

    def __init__(self, data: Data, upload_id: str, path: str, raw: Mapping[str, Any]) -> None:
        self._data, self.upload_id, self.path = data, upload_id, path
        self.native = Package.m_from_dict(dict(raw))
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
        return _Package(self._data, upload_id, path, raw)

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

    def forget(self, upload_id: str) -> None:
        for key in [key for key in self._packages if key[0] == upload_id]:
            del self._packages[key]


class ProjectSchemas:
    """Native schema classes defined by files in one project."""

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

    def __getitem__(self, name: str | type[MSection]) -> type[MSection]:
        wanted = _name_of(name)
        for package in self._packages():
            if wanted in package.names():
                return package.section(package.names().index(wanted))
        raise KeyError(f"Project {self._project.id} has no schema section {wanted!r}. "
                       f"It has: {', '.join(self.names()) or 'none'}.")

    def reference(self, name: str | type[MSection]) -> str:
        wanted = _name_of(name)
        for package in self._packages():
            if wanted in package.names():
                return package.reference(package.names().index(wanted), relative_to=self._project.id)
        raise KeyError(f"Project {self._project.id} has no schema section {wanted!r}.")

    def publish(
        self,
        *classes: type[MSection],
        file_name: str = "schemas.archive.json",
        package_name: str | None = None,
        folder: str = "",
        wait: bool = True,
        timeout: float = 600,
    ) -> list[type[MSection]]:
        if not classes:
            raise ValueError("Name the native NOMAD schema classes to publish.")
        if not file_name.endswith(".archive.json"):
            raise ValueError("Schema files must end with .archive.json.")
        document = {"definitions": definitions_document(classes, package_name or file_name.split(".")[0])}
        _upload_json(self._project, document, file_name, folder, wait=wait, timeout=timeout)
        self._project._data._schemas.forget(self._project.id)
        return [self[cls] for cls in classes] if wait else []

    def __repr__(self) -> str:
        return f"<ProjectSchemas {self._project.id}>"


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
    return {"name": name, "section_definitions": definitions}


def _upload_json(
    project: Project,
    document: Mapping[str, Any],
    file_name: str,
    folder: str,
    *,
    wait: bool,
    timeout: float,
) -> None:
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


def create_entry(
    project: Project,
    data: MSection,
    *,
    file_name: str,
    folder: str = "",
    m_def: str | None = None,
    wait: bool = True,
    timeout: float = 600,
) -> Entry | None:
    """Write a native section as an ``.archive.json`` entry file."""
    if not isinstance(data, MSection):
        raise TypeError("data must be a native NOMAD MSection instance.")
    if not file_name.endswith(".archive.json"):
        raise ValueError("Entry files must end with .archive.json, such as sample_03.archive.json.")
    values = data.m_to_dict(with_meta=True)
    if m_def is not None:
        values["m_def"] = m_def
    _upload_json(project, {"data": values}, file_name, folder, wait=wait, timeout=timeout)
    if not wait:
        return None
    mainfile = f"{folder.strip('/')}/{file_name}" if folder else file_name
    return project[mainfile].entry


def save_entry_changes(entry: Entry, *, wait: bool = True, timeout: float = 600) -> Entry:
    """Rewrite an ``.archive.json`` file from its connected native ``data`` section."""
    if entry._archive is None or "data" not in entry._archive:
        return entry
    mainfile = entry.mainfile
    if not mainfile.endswith(".archive.json"):
        raise ValueError(f"{mainfile} is not an .archive.json file; upload its source file instead.")
    document = json.loads(entry.project[mainfile].read_text())
    document["data"] = entry.data.m_to_dict(with_meta=True)
    folder, _, name = mainfile.rpartition("/")
    _upload_json(entry.project, document, name, folder, wait=wait, timeout=timeout)
    entry._changes = {}
    entry._archive = None
    return entry


__all__ = ["ProjectSchemas", "SchemaRegistry", "create_entry", "definitions_document",
           "is_custom_reference", "save_entry_changes"]
