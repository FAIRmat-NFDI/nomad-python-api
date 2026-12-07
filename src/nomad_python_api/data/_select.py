"""Archive selections: ``A.run.calculation.energy`` instead of ``{"run": {"calculation": {"energy": "*"}}}``.

``A`` walks the definitions of NOMAD's ``EntryArchive``: names are checked as you
type them, with suggestions. ``|`` combines selections. ``selection.required`` is the
``required`` dict NOMAD's archive queries take; indices (``A.run[0].calculation[-1]``)
become NOMAD's ``run[0]`` and ``calculation[-1]`` keys.
"""

from __future__ import annotations

import difflib
from functools import lru_cache
from typing import Any

from .._core._typed import merge_required
from ._metainfo import (QuantityDefinition, SectionDefinition, section_class,
                        sub_definition)

_ROOT = "nomad.datamodel.datamodel.EntryArchive"
_ENTRY_DATA = "nomad.datamodel.data.EntryData"


def _definition(name: str) -> SectionDefinition | None:
    cls = section_class(name)
    return cls.m_def if cls is not None else None


@lru_cache(maxsize=4096)
def _subclasses(qualified: str) -> tuple[SectionDefinition, ...]:
    """Every installed native definition that extends this one (including itself)."""
    base = section_class(qualified)
    if base is None:
        return ()
    found: dict[str, SectionDefinition] = {}
    pending = [base.m_def]
    while pending:
        definition = pending.pop()
        name = definition.qualified_name()
        if name in found:
            continue
        found[name] = definition
        pending.extend(definition.inheriting_sections)
    return tuple(found.values())


def _lookup(candidates: tuple[SectionDefinition, ...], name: str) -> tuple[Any, bool] | None:
    """The member ``name`` of any candidate definition or their subclasses.

    Sections such as ``workflow2`` or ``data`` are polymorphic: ``results`` of a
    ``GeometryOptimization`` exists only on that subclass. A path therefore keeps every
    definition it could be, and a section member keeps every definition it could have.
    """
    quantity = None
    sections: dict[str, SectionDefinition] = {}
    repeats = False
    for definition in candidates:
        for each in _subclasses(definition.qualified_name()) or (definition,):
            if name in each.all_quantities and quantity is None:
                quantity = each.all_quantities[name]
            sub = each.all_sub_sections.get(name)
            if sub is not None:
                target = sub_definition(sub)
                if target is not None:
                    sections[target.qualified_name()] = target
                repeats = repeats or sub.repeats
    if sections:
        return tuple(sections.values()), repeats
    if quantity is not None:
        return quantity, False
    return None


def _lookup_exact(candidates: tuple[SectionDefinition, ...], name: str) -> tuple[Any, bool] | None:
    """Like ``_lookup``, but only the injected definitions themselves (no subclasses)."""
    for definition in candidates:
        if name in definition.all_quantities:
            return definition.all_quantities[name], False
        sub = definition.all_sub_sections.get(name)
        if sub is not None:
            target = sub_definition(sub)
            return ((target,) if target is not None else ()), bool(sub.repeats)
    return None


class ArchivePath:
    """A path into an entry's archive, such as ``A.run.calculation.energy.total``."""

    __slots__ = ("_steps", "_node", "_repeats", "_strict")

    def __init__(self, steps: tuple[tuple[str, int | None], ...] = (), node: Any = "root",
                 repeats: bool = False, strict: bool = False) -> None:
        object.__setattr__(self, "_steps", steps)
        object.__setattr__(self, "_node", node)
        object.__setattr__(self, "_repeats", repeats)
        object.__setattr__(self, "_strict", strict)       # names checked against an injected schema

    def of(self, schema: type) -> ArchivePath:
        """Paths below ``data``, checked against an injected class: ``A.of(XRDMeasurement).peaks.position``.

        ``A.data.<name>`` accepts any name, because ``data`` can hold any schema; with the
        schema injected, a misspelled name raises with suggestions.
        """
        from nomad.datamodel.data import EntryData
        from nomad.metainfo import MSection

        if self._steps:
            raise TypeError("Start from A: A.of(LabSample).sample_id.")
        if not isinstance(schema, type) or not issubclass(schema, MSection):
            raise TypeError("A.of() takes a section class, such as A.of(LabSample).")
        if not issubclass(schema, EntryData):
            raise TypeError(f"{schema.__name__} is not an EntryData, so it cannot be the entry's data.")
        return ArchivePath((("data", None),), (schema.m_def,), False, True)

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("Archive paths are fixed; build a new one, e.g. A.run.calculation.")

    def _members(self) -> tuple[SectionDefinition, ...]:
        if isinstance(self._node, str) and self._node == "root":
            root = _definition(_ROOT)
            return (root,) if root is not None else ()
        return self._node if isinstance(self._node, tuple) else ()

    def __getattr__(self, name: str) -> ArchivePath:
        if name.startswith("_"):
            raise AttributeError(name)
        if isinstance(self._node, QuantityDefinition):
            raise AttributeError(f"{self.path} is a quantity; it has no {name!r}.")
        candidates = self._members()
        if not candidates:                            # unknown definitions: accept any name
            return ArchivePath(self._steps + ((name, None),), None)
        found = _lookup(candidates, name) if not self._strict else _lookup_exact(candidates, name)
        if found is not None:
            return ArchivePath(self._steps + ((name, None),), found[0], found[1], self._strict)
        if not self._strict and any(_is_data(d) for d in candidates):   # custom schemas extend EntryData freely
            return ArchivePath(self._steps + ((name, None),), None)
        known = sorted({n for d in candidates for n in (*d.all_quantities, *d.all_sub_sections)})
        close = difflib.get_close_matches(name, known, n=3)
        hint = f" Did you mean {', '.join(close)}?" if close else ""
        raise AttributeError(f"{self.path or 'The archive'} has no {name!r}.{hint}")

    def __getitem__(self, index: int) -> ArchivePath:
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("Select an item of a repeating section with a number, such as A.run[0].")
        if not self._steps or not self._repeats or self._steps[-1][1] is not None:
            raise TypeError(f"{self.path or 'The archive'} is not a repeating section.")
        name, _ = self._steps[-1]
        return ArchivePath(self._steps[:-1] + ((name, index),), self._node, False, self._strict)

    def __dir__(self) -> list[str]:
        names = {n for d in self._members() for n in (*d.all_quantities, *d.all_sub_sections)}
        return sorted(names | {"path", "required", "describe"})

    def describe(self, *, depth: int = 0) -> Any:
        """What this path selects: the section's quantities and subsections, or the quantity's type and unit.

        Polymorphic sections (``workflow2``, ``data``) can be one of several definitions;
        the description lists the others under ``may also be``.
        """
        from .._describe import Description
        from ._metainfo import describe_quantity, describe_section

        title = self.path or "EntryArchive"
        if isinstance(self._node, QuantityDefinition):
            return describe_quantity(self._node, title=title, kind="archive path")
        candidates = self._members()
        if not candidates:
            return Description(title, "archive path", text="NOMAD's definitions do not describe this path.")
        first = candidates[0]
        others = sorted({d.name for c in candidates for d in (_subclasses(c.qualified_name()) or (c,))} - {first.name})
        facts = ()
        if others:
            shown = ", ".join(others[:8]) + (f", … ({len(others)} in all)" if len(others) > 8 else "")
            facts = (("may also be", shown),)
        return describe_section(first, depth=depth, title=title, kind="archive path", facts=facts)

    @property
    def path(self) -> str:
        """The path as text, such as ``run[0].calculation[-1].energy``."""
        return ".".join(f"{name}[{index}]" if index is not None else name for name, index in self._steps)

    @property
    def required(self) -> dict[str, Any] | str:
        """The ``required`` selection NOMAD's archive queries take."""
        return _nested(self._steps)

    @property
    def top(self) -> str | None:
        return self._steps[0][0] if self._steps else None

    def __or__(self, other: ArchivePath | Selection) -> Selection:
        return Selection((self,)) | other

    def __repr__(self) -> str:
        return f"<ArchivePath {self.path or '(whole archive)'}>"


class Selection:
    """Several archive paths, combined with ``|``."""

    __slots__ = ("paths",)

    def __init__(self, paths: tuple[ArchivePath, ...]) -> None:
        self.paths = paths

    def __or__(self, other: ArchivePath | Selection) -> Selection:
        more = other.paths if isinstance(other, Selection) else (other,)
        if not all(isinstance(p, ArchivePath) for p in more):
            raise TypeError("Combine archive paths, such as A.results | A.run.program.")
        return Selection(self.paths + tuple(more))

    @property
    def required(self) -> dict[str, Any] | str:
        merged: Any = None
        for path in self.paths:
            merged = path.required if merged is None else merge_required(merged, path.required)
        return merged

    def __repr__(self) -> str:
        return f"<Selection {' | '.join(p.path or '*' for p in self.paths)}>"


def _nested(steps: tuple[tuple[str, int | None], ...], *, indices: bool = True) -> dict[str, Any] | str:
    value: Any = "*"
    for name, index in reversed(steps):
        key = f"{name}[{index}]" if indices and index is not None else name
        value = {key: value}
    return value


def _is_data(definition: SectionDefinition) -> bool:
    data = section_class(_ENTRY_DATA)
    return definition.section_cls is not None and data is not None and issubclass(definition.section_cls, data)


def prefetch_plan(items: tuple[Any, ...]) -> tuple[Any, list[str], set[str]]:
    """``(required, full top-level names, partially loaded top-level names)`` for ``prefetch``.

    Paths lose their indices: NOMAD returns only the selected items of a list, which
    would shift positions, so objects always load whole lists.
    """
    if not items:
        raise ValueError("Name what to load: prefetch('run'), prefetch(A.run.calculation), or prefetch('*').")
    if "*" in items:
        return "*", ["*"], set()
    required: Any = None
    full: list[str] = []
    partial: set[str] = set()
    for item in items:
        paths = item.paths if isinstance(item, Selection) else (item,)
        for path in paths:
            if isinstance(path, str):
                part = {path: "*"}
                full.append(path)
            elif isinstance(path, ArchivePath) and path.top:
                part = _nested(path._steps, indices=False)
                if len(path._steps) == 1:          # A.run: the whole top-level section
                    full.append(path.top)
                else:                              # A.run.calculation: only a branch of it
                    partial.add(path.top)
            else:
                raise TypeError("prefetch() takes top-level names ('run'), archive paths (A.run.calculation), or '*'.")
            required = part if required is None else merge_required(required, part)
    return required, full, partial - set(full)


A = ArchivePath()
