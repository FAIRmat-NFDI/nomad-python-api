"""An entry's archive as connected sections: ``entry.run[0].calculation[-1].energy.total.value``.

Top-level sections load on first use, one request each (or together with
``entry.prefetch``). Inside a loaded section everything is in memory.

Each section becomes an instance of the typed class generated from its NOMAD
definition (``models``), chosen by ``m_def`` or by the parent's subsection definition.
The definition gives every quantity its type: units become
:class:`~nomad_python_api.units.Quantity`, datetimes :class:`datetime.datetime`, and
references :class:`ArchiveReference`. Sections of unknown definitions, such as custom
schemas, stay plain :class:`Section` objects.
"""

from __future__ import annotations

import difflib
import re
from typing import TYPE_CHECKING, Any

from .._core._references import Reference
from ..models._definitions import SectionDefinition, convert_value, section_class
from ._plugins import plugin_class

if TYPE_CHECKING:
    from .._describe import Description
    from ._objects import Entry
    from ._query import EntryQuery

_ID = r"[A-Za-z0-9_-]+"
_REFERENCE = re.compile(r"^(#/|\.\./upload/|\.\./uploads/|/uploads/)")
_TARGET = re.compile(
    rf"^(?:\.\./upload|\.\./uploads/(?P<upload>{_ID})|/uploads/(?P<absolute>{_ID}))"
    rf"/archive/(?:mainfile/(?P<mainfile>[^#]+)|(?P<entry>{_ID}))$")
_SECTIONS = ("metadata", "results", "run", "workflow2", "data")
_ROOT = "nomad.datamodel.datamodel.EntryArchive"


def _custom(entry: Entry, reference: str | None) -> type | None:
    """The class of a custom schema definition, read from the project that holds the schema."""
    from ..exceptions import NomadError, SchemaMismatchError
    from ._schemas import is_custom_reference

    if not is_custom_reference(reference):
        return None
    try:
        upload_id = entry._upload_id or entry.project.id
        return entry._data._schemas.lookup(reference, upload_id=upload_id)
    except SchemaMismatchError:
        raise                   # your schemas.py disagrees with NOMAD: always report it
    except NomadError:          # the schema cannot be read: fall back to the parent's definition
        return None


def _declared(name: str | None) -> type | None:
    """A class known by its definition's name, such as a schemas.py class for data built locally."""
    from ..models._definitions import definition_of

    definition = definition_of(name) if name else None
    return definition.cls if definition is not None else None


def _section(entry: Entry, path: tuple, values: dict[str, Any], hint: str | None) -> Section:
    """A section as the class of its ``m_def``, else of the parent's subsection definition."""
    m_def = values.get("m_def")
    cls = None
    if isinstance(m_def, str):
        cls = section_class(m_def) or _custom(entry, m_def) or plugin_class(entry, m_def)
    cls = cls or section_class(hint) or _custom(entry, hint) or plugin_class(entry, hint) or _declared(hint) or Section
    return cls(entry, path, values)


def _wrap(entry: Entry, path: tuple, value: Any, definition: SectionDefinition | None) -> Any:
    name = path[-1]
    sub = definition.all_sub_sections.get(name) if definition else None
    quantity = definition.all_quantities.get(name) if definition else None
    if isinstance(value, dict):
        return _section(entry, path, value, sub.section if sub else None)
    if isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
        return SectionList(entry, path, value, sub.section if sub else None)
    if isinstance(value, str) and (_REFERENCE.match(value) or (quantity and quantity.type == "reference")):
        return ArchiveReference(value, entry)
    if isinstance(value, list) and value and all(isinstance(v, str) and _REFERENCE.match(v) for v in value):
        return [ArchiveReference(v, entry) for v in value]
    return convert_value(quantity, value) if quantity is not None else value


def _format(path: tuple) -> str:
    return "/" + "/".join(str(p) for p in path)


class ArchiveReference(str):
    """A reference stored in the archive, such as ``#/run/0/system/1``.

    It is the reference text itself; :meth:`resolve` returns what it points to,
    reading other entries when needed.
    """

    def __new__(cls, value: str, entry: Entry) -> ArchiveReference:
        reference = super().__new__(cls, value)
        reference._entry = entry
        return reference

    def resolve(self) -> Any:
        """The section (or value) this reference points to."""
        target, _, fragment = str(self).partition("#")
        entry = self._entry if not target else self._target_entry(target)
        return entry.archive.m_resolve(fragment or "/")

    def _target_entry(self, target: str) -> Entry:
        match = _TARGET.match(target)
        if match is None:
            raise ValueError(f"{str(self)!r} points to a raw file, not to archive data; open the file with "
                             "project[path] instead.")
        data = self._entry._data
        upload_id = match["upload"] or match["absolute"] or self._entry.project.id
        if match["mainfile"]:
            node = data.project(upload_id)[match["mainfile"]]
            entry = getattr(node, "entry", None)
            if entry is None:
                raise ValueError(f"{match['mainfile']!r} in project {upload_id} is not a mainfile of an entry.")
            return entry
        entry = data.entry(match["entry"])
        entry._upload_id = upload_id
        return entry

    def __reduce_ex__(self, protocol: int) -> object:
        return (str, (str(self),))


class _Describe:
    """``describe()`` on a section class describes its definition; on a section, also its values."""

    def __get__(self, section: Section | None, owner: type) -> Any:
        if section is None:
            def describe(*, inherited: bool = True, depth: int = 0) -> Description:
                definition = getattr(owner, "_m_definition", None)
                if definition is None:
                    raise TypeError(f"{owner.__name__} has no NOMAD definition to describe.")
                return definition.describe(inherited=inherited, depth=depth)
            describe.__doc__ = (f"The definition of {owner.__name__}: description, bases, quantities with types "
                                "and units, and subsections. depth=1 also describes the subsections' sections.")
        else:
            def describe(*, inherited: bool = True, depth: int = 0) -> Description:
                return describe_data(section, inherited=inherited, depth=depth)
            describe.__doc__ = ("This section's values (with units) and subsections, and which members of its "
                                "definition are empty. depth=1 also describes the subsections.")
        return describe


_SYSTEMS = ("runschema.system.System", "nomad.datamodel.results.System")


class _Download:
    """``download()`` exists on systems only (``run.system``, ``results.material.topology``)."""

    def __get__(self, section: Section | None, owner: type) -> Any:
        if section is None:
            return self
        definition = section._definition()
        if definition is None or definition.qualified_name not in _SYSTEMS or section._entry is None:
            raise AttributeError("download")      # other sections: as if the name did not exist

        def download(*, format: Any = "cif", wrap_mode: Any = "original", destination: Any = None) -> Any:
            """A structure file of this system (``systems:read``): CIF, XYZ, or PDB, lengths in ångström.

            ``format`` is a ``StructureFormat``, ``wrap_mode`` a ``WrapMode``. Returns the bytes,
            or writes them to ``destination`` and returns its path.
            """
            operations = section._entry._data._client.entries
            if destination is None:
                return operations.get_system(section._entry.id, path=section.m_path(), format=format,
                                             wrap_mode=wrap_mode)
            return operations.download_system(section._entry.id, path=section.m_path(), destination=destination,
                                              format=format, wrap_mode=wrap_mode, replace_existing=True)
        return download


class Section:
    """One section of an archive. Read quantities and subsections as attributes.

    Sections of known definitions are instances of the generated class for that
    definition, so ``isinstance(entry.data, models.basesections.Activity)`` works for
    every subclass. A quantity or subsection the definition has but the archive does
    not contain reads as ``None`` (or an empty list for repeating subsections), as in
    NOMAD; a name the definition does not have raises ``AttributeError``.

    SDK helpers start with ``m_`` (as in NOMAD's metainfo), so they never hide a
    schema name: ``m_path()``, ``m_parent``, ``m_resolve()``, ``m_reference``,
    ``m_keys()``, ``m_to_dict()``, ``m_definition``. ``describe()`` (also
    ``m_describe()``) works on the class and on a section; a schema member named
    ``describe`` stays readable as ``section["describe"]``.
    """

    __slots__ = ("_entry", "_path", "_values")

    def __init__(self, _entry: Entry | None = None, _path: tuple | None = None,
                 _values: dict[str, Any] | None = None, /, **values: Any) -> None:
        """Sections read from NOMAD are made by the SDK. Call the class with keyword
        arguments to build new data, such as ``eln.ELNSample(name="W-03")``, for
        ``project.create_entry()``."""
        object.__setattr__(self, "_entry", _entry)
        object.__setattr__(self, "_path", _path if _path is not None else ())
        object.__setattr__(self, "_values", _values if _values is not None else {})
        for name, value in values.items():
            setattr(self, name, value)

    def __setattr__(self, name: str, value: Any) -> None:
        """Change a quantity or subsection of ELN or custom-schema data; save with ``entry.save_changes()``."""
        from ._schemas import stored_value

        if name.startswith("_"):
            object.__setattr__(self, name, value)
            return
        if self._entry is not None and (not self._path or self._path[0] != "data"):
            raise AttributeError(f"{self.m_path()} is parsed data and read-only. Only data sections "
                                 "(ELN entries and custom schemas) can be changed.")
        stored = stored_value(self._definition(), name, value)
        self._values[name] = stored
        if self._entry is not None:
            self._entry._changes[(*self._path, name)] = stored

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        try:
            return self[name]
        except KeyError:
            raise AttributeError(self._missing(name)) from None

    def __getitem__(self, name: str) -> Any:
        definition = self._definition()
        if name not in self._values:
            self._complete_partial()
        if name in self._values:
            return _wrap(self._entry, self._path + (name,), self._values[name], definition)
        if name == "m_def":
            return definition.qualified_name if definition else None
        if definition is not None:
            sub = definition.all_sub_sections.get(name)
            if sub is not None:
                return SectionList(self._entry, self._path + (name,), [], sub.section) if sub.repeats else None
            if name in definition.all_quantities:
                return None
        raise KeyError(name)

    def __contains__(self, name: object) -> bool:
        if name not in self._values:
            self._complete_partial()
        return name in self._values

    def _complete_partial(self) -> None:
        """If only a branch of this top-level section was loaded, load all of it now (once)."""
        root = self._entry._archive if self._entry is not None and self._path else None
        if root is not None and self._path[0] in root._partial:
            root.m_load(self._path[0])

    def __dir__(self) -> list[str]:
        definition = self._definition()
        defined = set(definition.all_quantities) | set(definition.all_sub_sections) if definition else set()
        return sorted(set(self._values) | defined | {"m_keys", "m_to_dict", "m_path", "m_parent", "m_resolve",
                                                     "m_reference", "m_entry", "m_definition", "describe",
                                                     "m_describe"})

    def _definition(self) -> SectionDefinition | None:
        return getattr(type(self), "_m_definition", None)

    def _missing(self, name: str) -> str:
        definition = self._definition()
        known = sorted(set(self._values) | (set(definition.all_quantities) | set(definition.all_sub_sections)
                                            if definition else set()))
        close = difflib.get_close_matches(name, known, n=3)
        hint = f" Did you mean {', '.join(close)}?" if close else ""
        if definition is not None:
            return f"{definition.name} section {self.m_path()} has no {name!r}.{hint}"
        present = ", ".join(self.m_keys()) or "nothing"
        return f"Section {self.m_path()} of entry {self._entry.id} has no {name!r}. It contains: {present}.{hint}"

    # ── helpers ─────────────────────────────────────────────────────────────
    def m_keys(self) -> list[str]:
        """The names of the quantities and subsections present in this section."""
        self._complete_partial()
        return list(self._values)

    def m_to_dict(self) -> dict[str, Any]:
        """The section as plain JSON-style data, values as stored (in their definitions' units)."""
        self._complete_partial()
        return _copy(self._values)

    def m_path(self) -> str:
        """The section's path inside the archive, such as ``/run/0/calculation/1``."""
        return _format(self._path)

    @property
    def m_entry(self) -> Entry:
        return self._entry

    @property
    def m_definition(self) -> SectionDefinition | None:
        """The NOMAD definition: quantities with types, units, and descriptions; ``None`` if unknown."""
        return self._definition()

    describe = _Describe()
    m_describe = _Describe()
    download = _Download()

    @property
    def m_parent(self) -> Section | None:
        """The containing section; ``None`` for the archive itself."""
        if not self._path:
            return None
        parent = self._path[:-2] if isinstance(self._path[-1], int) else self._path[:-1]
        return self._entry.archive.m_resolve(_format(parent))

    @property
    def m_reference(self) -> str:
        """A portable reference to this section: ``nomad:/uploads/…/archive/…#/path``."""
        entry = self._entry
        return str(Reference(entry.project.id, entry.id, "#" + _format(self._path) if self._path else None))

    def referenced_by(self, *, owner: str = "visible") -> EntryQuery:
        """The entries whose archives reference this section, as a query (one search)."""
        from ._query import F

        target = F.entry_references.target_path == self.m_path()
        return self._entry.referenced_by(owner=owner).filter(target)

    def m_resolve(self, path: str) -> Any:
        """Walk a path such as ``calculation/-1/energy``; a leading ``/`` starts at the archive."""
        node: Any = self._entry.archive if path.startswith("/") else self
        for part in (p for p in path.split("/") if p):
            if re.fullmatch(r"-?\d+", part):
                if not isinstance(node, SectionList):
                    raise ValueError(f"{path!r}: {part} indexes a list, but {_describe(node)} is not one.")
                node = node[int(part)]
            elif isinstance(node, Section):
                node = getattr(node, part)
            else:
                raise ValueError(f"{path!r}: cannot read {part!r} from {_describe(node)}.")
        return node

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Section) and other._entry is self._entry and other._path == self._path

    def __hash__(self) -> int:
        return hash((self._entry.id, self._path))

    def __repr__(self) -> str:
        definition = self._definition()
        kind = definition.name if definition else "Section"
        names = [k for k in self._values if k != "m_def"]
        shown = ", ".join(names[:6]) + (", …" if len(names) > 6 else "")
        where = self.m_path() if self._entry is not None else "(new)"
        return f"<{kind} {where}: {shown}>"


class SectionList:
    """Repeating subsections, such as ``run[0].calculation``. Index, slice, iterate, ``len()``."""

    __slots__ = ("_entry", "_path", "_items", "_hint")

    def __init__(self, entry: Entry, path: tuple, items: list[dict[str, Any]], hint: str | None = None) -> None:
        self._entry, self._path, self._items, self._hint = entry, path, items, hint

    def __len__(self) -> int:
        return len(self._items)

    def __getitem__(self, index: int | slice) -> Any:
        if isinstance(index, slice):
            return [self[i] for i in range(*index.indices(len(self._items)))]
        if not isinstance(index, int):
            raise TypeError(f"{self.m_path()} is a list of sections; index it with a number, such as [0] or [-1].")
        position = index + len(self._items) if index < 0 else index
        if not 0 <= position < len(self._items):
            raise IndexError(f"{self.m_path()} has {len(self._items)} sections; index {index} is out of range.")
        return _section(self._entry, self._path + (position,), self._items[position], self._hint)

    def __iter__(self):
        return (self[i] for i in range(len(self._items)))

    def m_path(self) -> str:
        return _format(self._path)

    def m_to_dict(self) -> list[dict[str, Any]]:
        return _copy(self._items)

    def describe(self, *, inherited: bool = True, depth: int = 0) -> Description:
        """The sections in this list, each with its type and first names; ``depth=1`` describes the first one."""
        from .._describe import Description, Row
        from ..models._definitions import definition_of

        target = definition_of(self._hint)
        rows = []
        for index, item in enumerate(self[:20]):
            names = [k for k in item._values if k != "m_def"]
            rows.append(Row(f"[{index}]", type(item).__name__,
                            ", ".join(names[:5]) + (", …" if len(names) > 5 else "")))
        facts = [("sections", str(len(self._items)))]
        if target is not None:
            facts.append(("type", target.name))
        children = (describe_data(self[0], inherited=inherited, depth=depth - 1),) if depth and self._items else ()
        name = self._path[-1] if self._path else "list"
        return Description(str(name), "list", name=self.m_path(), text=target.description if target else "",
                           facts=tuple(facts), groups=(("Items", tuple(rows)),) if rows else (), children=children)

    def __repr__(self) -> str:
        return f"<SectionList {self.m_path()}: {len(self._items)} sections>"


class ArchiveRoot(Section):
    """``entry.archive``: the whole archive, loaded section by section on first use."""

    __slots__ = ("_absent", "_complete", "_partial")

    def __init__(self, entry: Entry) -> None:
        super().__init__(entry, (), {})
        self._absent: set[str] = set()
        self._complete = False
        self._partial: set[str] = set()     # top-level sections of which only branches are loaded

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        if name not in self._values:            # partly loaded sections complete on a missing name
            self.m_load(name)
        if name in self._absent:
            raise AttributeError(f"Entry {self._entry.id} has no {name!r} section in its archive.")
        return Section.__getattr__(self, name)

    def __getitem__(self, name: str) -> Any:
        if name not in self._values:
            self.m_load(name)
        if name in self._absent:
            raise KeyError(name)
        return super().__getitem__(name)

    def _definition(self) -> SectionDefinition | None:
        cls = section_class(_ROOT)
        return cls._m_definition if cls is not None else None

    def __contains__(self, name: object) -> bool:
        if isinstance(name, str) and name not in self._values:
            self.m_load(name)
        return name in self._values

    def __dir__(self) -> list[str]:
        return sorted(set(super().__dir__()) | set(_SECTIONS) | {"m_load"})

    def m_load(self, *items: Any) -> ArchiveRoot:
        """Read now, in one request: top-level names (``"run"``), branches (``A.run.calculation``),
        or ``"*"`` for the whole archive. Already loaded parts are not read again."""
        from ._select import prefetch_plan

        if self._complete or not items:
            return self
        required, full, partial = prefetch_plan(items)
        if required == "*":
            everything = True
        else:
            everything = False
            required = {key: value for key, value in required.items()
                        if key not in self._absent and (key not in self._values or key in self._partial)}
            if not required:
                return self
        result = self._entry._data._client.entries.get_archive(self._entry.id, required=required)
        if getattr(result, "upload_id", None) and self._entry._upload_id is None:
            self._entry._upload_id = result.upload_id      # saves a metadata read for relative references
        self._store(result.archive, [n for n in full if n in required or everything], complete=everything,
                    partial={p for p in partial if everything is False and p in required})
        return self

    def _store(self, archive: dict[str, Any], wanted: list[str], *, complete: bool = False,
               partial: set[str] = frozenset()) -> None:
        _merge_into(self._values, archive)
        self._absent.update(name for name in wanted if name not in archive)
        self._partial.difference_update(wanted)
        self._partial.update(p for p in partial if p in archive and p not in wanted)
        if complete:
            self._complete = True
            self._partial.clear()

    def __repr__(self) -> str:
        loaded = ", ".join(self._values) or "nothing yet"
        return f"<Archive of entry {self._entry.id}: loaded {loaded}>"


def _describe(node: Any) -> str:
    return node.m_path() if isinstance(node, (Section, SectionList)) else f"the value {node!r}"


def describe_data(section: Section, *, inherited: bool = True, depth: int = 0) -> Description:
    """What a section holds: values with units, subsections, and the members that are empty."""
    from .._describe import Description, Row, preview, quantity_kind
    from ..models._definitions import base_names, sub_kind

    if type(depth) is not int or depth < 0:
        raise ValueError("depth must be 0 or a positive whole number.")
    definition = section._definition()
    quantities = (definition.all_quantities if inherited else definition.quantities) if definition else {}
    subs = (definition.all_sub_sections if inherited else definition.sub_sections) if definition else {}
    root = isinstance(section, ArchiveRoot)
    present = [name for name in (section._values if root else section.m_keys()) if name != "m_def"]
    values, sections, children = [], [], []
    for name in present:
        value = section[name]
        if isinstance(value, (Section, SectionList)):
            sub = subs.get(name)
            count = f"{len(value)} section{'' if len(value) == 1 else 's'}" if isinstance(value, SectionList) else "1 section"
            sections.append(Row(name, sub_kind(sub) if sub else type(value).__name__, count))
            if depth:
                child = value[0] if isinstance(value, SectionList) and len(value) else value
                if isinstance(child, Section):
                    children.append(describe_data(child, inherited=inherited, depth=depth - 1))
        else:
            quantity = quantities.get(name)
            values.append(Row(name, quantity_kind(quantity) if quantity else type(value).__name__, preview(value),
                              quantity.description if quantity else ""))
    facts = []
    if definition is not None:
        bases = base_names(definition)
        if bases:
            facts.append(("extends", ", ".join(bases)))
        empty = [name for name in (*quantities, *subs) if name not in present]
        if root:
            facts.append(("loaded", ", ".join(present) or "nothing yet"))
        elif empty:
            facts.append(("empty", ", ".join(empty[:10]) + (f", … ({len(empty)} in all)" if len(empty) > 10 else "")))
    entry = section._entry
    where = f"{section.m_path()} of {entry.id}" if entry is not None else "(new)"
    groups = tuple(group for group in (("Values", tuple(values)), ("Subsections", tuple(sections))) if group[1])
    title = definition.name if definition is not None else "Section"
    return Description(title, "data", name=where, text=definition.description if definition else "",
                       facts=tuple(facts), groups=groups, children=tuple(children))


def _merge_into(target: dict[str, Any], source: dict[str, Any]) -> None:
    """Add newly loaded data in place, so sections already handed out see it too."""
    for key, value in source.items():
        current = target.get(key)
        if isinstance(current, dict) and isinstance(value, dict):
            _merge_into(current, value)
        elif isinstance(current, list) and isinstance(value, list) and len(current) == len(value):
            for index, (old, new) in enumerate(zip(current, value)):
                if isinstance(old, dict) and isinstance(new, dict):
                    _merge_into(old, new)
                else:
                    current[index] = new
        else:
            target[key] = value


def _copy(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _copy(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_copy(v) for v in value]
    return value
