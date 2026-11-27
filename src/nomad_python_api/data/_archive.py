"""An entry's archive as connected sections: ``entry.run[0].calculation[-1].energy.total.value``.

Top-level sections load on first use, one request each (or together with
``entry.prefetch``). Inside a loaded section everything is in memory. Values with a
known unit come back as :class:`~nomad_python_api.units.Quantity`; references come
back as :class:`ArchiveReference` and resolve to the section they point to, also in
other entries and projects.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from .. import units
from .._core._references import Reference

if TYPE_CHECKING:
    from ._objects import Entry

# Units of common simulation quantities, by section path without indices. NOMAD stores
# values in SI units and keeps the unit in the schema; typed models (generated from the
# NOMAD schemas) will provide every unit. Quantities not listed come back as plain numbers.
_KNOWN_UNITS = {
    "run.system.atoms.lattice_vectors": "meter",
    "run.system.atoms.positions": "meter",
    "run.system.atoms.velocities": "meter / second",
    "run.calculation.energy.total.value": "joule",
    "run.calculation.energy.free.value": "joule",
    "run.calculation.energy.fermi": "joule",
    "run.calculation.forces.total.value": "newton",
    "run.calculation.stress.total.value": "pascal",
    "run.calculation.band_gap.value": "joule",
    "run.calculation.dos_electronic.energies": "joule",
    "run.calculation.dos_electronic.total.value": "1 / joule",
    "run.calculation.time_calculation": "second",
    "workflow2.method.convergence_tolerance_force_maximum": "newton",
    "workflow2.method.convergence_tolerance_energy_difference": "joule",
    "workflow2.results.final_energy_difference": "joule",
    "workflow2.results.final_force_maximum": "newton",
    "results.properties.electronic.band_gap.value": "joule",
    "results.properties.geometry_optimization.final_energy_difference": "joule",
}
_ID = r"[A-Za-z0-9_-]+"
_REFERENCE = re.compile(r"^(#/|\.\./upload/|\.\./uploads/|/uploads/)")
_TARGET = re.compile(
    rf"^(?:\.\./upload|\.\./uploads/(?P<upload>{_ID})|/uploads/(?P<absolute>{_ID}))"
    rf"/archive/(?:mainfile/(?P<mainfile>[^#]+)|(?P<entry>{_ID}))$")
_SECTIONS = ("metadata", "results", "run", "workflow2", "data")


def _unit_of(path: tuple) -> str | None:
    return _KNOWN_UNITS.get(".".join(p for p in path if isinstance(p, str)))


def _wrap(entry: Entry, path: tuple, value: Any) -> Any:
    if isinstance(value, dict):
        return Section(entry, path, value)
    if isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
        return SectionList(entry, path, value)
    if isinstance(value, str) and _REFERENCE.match(value):
        return ArchiveReference(value, entry)
    if isinstance(value, list) and value and all(isinstance(v, str) and _REFERENCE.match(v) for v in value):
        return [ArchiveReference(v, entry) for v in value]
    unit = _unit_of(path)
    if unit is not None and value is not None and not isinstance(value, (str, bool)):
        return units.Quantity(value, unit)
    return value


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


class Section:
    """One section of an archive. Read quantities and subsections as attributes.

    SDK helpers start with ``m_`` (as in NOMAD's metainfo), so they never hide a
    schema name: ``m_path()``, ``m_parent``, ``m_resolve()``, ``m_reference``,
    ``m_keys()``, ``m_to_dict()``.
    """

    __slots__ = ("_entry", "_path", "_values")

    def __init__(self, entry: Entry, path: tuple, values: dict[str, Any]) -> None:
        self._entry, self._path, self._values = entry, path, values

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        try:
            return self[name]
        except KeyError:
            raise AttributeError(self._missing(name)) from None

    def __getitem__(self, name: str) -> Any:
        return _wrap(self._entry, self._path + (name,), self._values[name])

    def __contains__(self, name: object) -> bool:
        return name in self._values

    def __dir__(self) -> list[str]:
        return sorted(set(self._values) | {"m_keys", "m_to_dict", "m_path", "m_parent", "m_resolve",
                                           "m_reference", "m_entry"})

    def _missing(self, name: str) -> str:
        known = ", ".join(self.m_keys()) or "nothing"
        return f"Section {self.m_path()} of entry {self._entry.id} has no {name!r}. It contains: {known}."

    # ── helpers ─────────────────────────────────────────────────────────────
    def m_keys(self) -> list[str]:
        """The names of the quantities and subsections present in this section."""
        return list(self._values)

    def m_to_dict(self) -> dict[str, Any]:
        """The section as plain JSON-style data, values in SI units as stored."""
        return _copy(self._values)

    def m_path(self) -> str:
        """The section's path inside the archive, such as ``/run/0/calculation/1``."""
        return _format(self._path)

    @property
    def m_entry(self) -> Entry:
        return self._entry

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
        m_def = self._values.get("m_def")
        kind = f" ({m_def})" if isinstance(m_def, str) and not _REFERENCE.match(m_def) else ""
        names = [k for k in self._values if k != "m_def"]
        shown = ", ".join(names[:6]) + (", …" if len(names) > 6 else "")
        return f"<Section {self.m_path()}{kind}: {shown}>"


class SectionList:
    """Repeating subsections, such as ``run[0].calculation``. Index, slice, iterate, ``len()``."""

    __slots__ = ("_entry", "_path", "_items")

    def __init__(self, entry: Entry, path: tuple, items: list[dict[str, Any]]) -> None:
        self._entry, self._path, self._items = entry, path, items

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
        return Section(self._entry, self._path + (position,), self._items[position])

    def __iter__(self):
        return (self[i] for i in range(len(self._items)))

    def m_path(self) -> str:
        return _format(self._path)

    def m_to_dict(self) -> list[dict[str, Any]]:
        return _copy(self._items)

    def __repr__(self) -> str:
        return f"<SectionList {self.m_path()}: {len(self._items)} sections>"


class ArchiveRoot(Section):
    """``entry.archive``: the whole archive, loaded section by section on first use."""

    __slots__ = ("_absent", "_complete")

    def __init__(self, entry: Entry) -> None:
        super().__init__(entry, (), {})
        self._absent: set[str] = set()
        self._complete = False

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        self.m_load(name)
        if name in self._absent:
            raise AttributeError(f"Entry {self._entry.id} has no {name!r} section in its archive.")
        return super().__getattr__(name)

    def __getitem__(self, name: str) -> Any:
        self.m_load(name)
        return super().__getitem__(name)

    def __contains__(self, name: object) -> bool:
        if isinstance(name, str):
            self.m_load(name)
        return name in self._values

    def __dir__(self) -> list[str]:
        return sorted(set(super().__dir__()) | set(_SECTIONS) | {"m_load"})

    def m_load(self, *names: str) -> ArchiveRoot:
        """Read these top-level sections now, in one request; ``"*"`` reads the whole archive."""
        if self._complete:
            return self
        everything = "*" in names
        wanted = [n for n in names if n != "*" and n not in self._values and n not in self._absent]
        if not everything and not wanted:
            return self
        required: Any = "*" if everything else {name: "*" for name in wanted}
        archive = self._entry._data._client.entries.get_archive(self._entry.id, required=required).archive
        self._store(archive, wanted, complete=everything)
        return self

    def _store(self, archive: dict[str, Any], wanted: list[str], *, complete: bool = False) -> None:
        self._values.update(archive)
        self._absent.update(name for name in wanted if name not in archive)
        self._complete = self._complete or complete

    def __repr__(self) -> str:
        loaded = ", ".join(self._values) or "nothing yet"
        return f"<Archive of entry {self._entry.id}: loaded {loaded}>"


def _describe(node: Any) -> str:
    return node.m_path() if isinstance(node, (Section, SectionList)) else f"the value {node!r}"


def _copy(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _copy(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_copy(v) for v in value]
    return value
