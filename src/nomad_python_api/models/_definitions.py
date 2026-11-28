"""Section definitions from NOMAD's schemas, as used by the typed archive classes.

The generated modules in ``models/_generated`` register one class per NOMAD section
definition. Each class carries a :class:`SectionDefinition` with the section's own
quantities and subsections; inherited members come from its base classes, exactly as
in NOMAD's metainfo.
"""

from __future__ import annotations

import importlib
import weakref
from dataclasses import dataclass, field
from datetime import datetime
from functools import cached_property, lru_cache
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .._describe import Description


@dataclass(frozen=True)
class QuantityDefinition:
    """One quantity: its NOMAD type, unit (``None`` if unitless), shape, and allowed values."""

    name: str
    type: str
    unit: str | None = None
    shape: tuple[Any, ...] = ()
    values: tuple[str, ...] = ()
    description: str = ""
    target: str = ""        # for references: the qualified name of the section they point to

    def describe(self) -> Description:
        """Type, unit, shape, allowed values, and the description NOMAD has for this quantity."""
        return describe_quantity(self)


@dataclass(frozen=True)
class SubSectionDefinition:
    name: str
    section: str
    repeats: bool = False


@dataclass
class SectionDefinition:
    """A NOMAD section definition: names, base sections, own quantities and subsections."""

    qualified_name: str
    quantities: dict[str, QuantityDefinition] = field(default_factory=dict)
    sub_sections: dict[str, SubSectionDefinition] = field(default_factory=dict)
    description: str = ""
    cls: type | None = field(default=None, repr=False)
    label: str = ""
    definition_id: str | None = None   # NOMAD's ID of this definition, when the deployment reported it

    @property
    def name(self) -> str:
        """The section name, such as ``ELNSample`` or a custom schema's ``LabSample``."""
        return self.label or self.qualified_name.rsplit(".", 1)[-1]

    @cached_property
    def all_quantities(self) -> dict[str, QuantityDefinition]:
        merged: dict[str, QuantityDefinition] = {}
        for base in reversed(self._bases()):
            merged.update(base.quantities)
        return merged

    @cached_property
    def all_sub_sections(self) -> dict[str, SubSectionDefinition]:
        merged: dict[str, SubSectionDefinition] = {}
        for base in reversed(self._bases()):
            merged.update(base.sub_sections)
        return merged

    def describe(self, *, inherited: bool = True, depth: int = 0) -> Description:
        """The section's description, bases, quantities, and subsections.

        ``inherited=False`` lists only the members this definition adds; ``depth=1``
        also describes the sections its subsections contain (and so on).
        """
        return describe_section(self, inherited=inherited, depth=depth)

    def _bases(self) -> list[SectionDefinition]:
        if self.cls is None:
            return [self]
        return [klass._m_definition for klass in self.cls.__mro__ if "_m_definition" in vars(klass)]


# definitions built at runtime (custom schemas, Oasis plugins), by qualified name
_RUNTIME: weakref.WeakValueDictionary[str, SectionDefinition] = weakref.WeakValueDictionary()


def register_runtime(definition: SectionDefinition) -> None:
    """Make a definition built from NOMAD's data findable by its qualified name (for describe())."""
    _RUNTIME[definition.qualified_name] = definition


def definition_of(name: str | None) -> SectionDefinition | None:
    """The definition for a qualified name: a generated class's, or one built at runtime."""
    cls = section_class(name)
    if cls is not None:
        return cls._m_definition
    return _RUNTIME.get(name) if name else None


# qualified name or alias → (generated module, class name); filled by _generated/_index.py
_INDEX: dict[str, tuple[str, str]] = {}


def _load_index() -> dict[str, tuple[str, str]]:
    if not _INDEX:
        try:
            from ._generated._index import INDEX
        except ImportError:  # generated code not present (e.g. while regenerating)
            return _INDEX
        _INDEX.update(INDEX)
    return _INDEX


@lru_cache(maxsize=4096)
def section_class(name: str | None) -> type | None:
    """The generated class for a definition name as it appears in ``m_def``, or ``None``."""
    if not name:
        return None
    location = _load_index().get(name)
    if location is None:
        return None
    module = importlib.import_module(f"{__package__}._generated.{location[0]}")
    return getattr(module, location[1])


def convert_value(definition: QuantityDefinition, value: Any) -> Any:
    """Turn a stored JSON value into the Python value its NOMAD type describes."""
    from .. import units

    if value is None:
        return None
    if definition.type == "datetime" and isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return value
    if definition.unit and not isinstance(value, (str, bool)):
        return units.Quantity(value, definition.unit)
    return value


# ── describe() ─────────────────────────────────────────────────────────────────
def describe_quantity(quantity: QuantityDefinition, *, title: str | None = None,
                      kind: str = "quantity") -> Description:
    from .._describe import Description

    facts = [("type", quantity.type)]
    if quantity.unit:
        facts.append(("unit", quantity.unit))
    if quantity.shape:
        facts.append(("shape", "[" + ", ".join(str(s) for s in quantity.shape) + "]"))
    if quantity.values:
        shown = ", ".join(quantity.values[:12])
        facts.append(("allowed", shown + (f", … ({len(quantity.values)} values)" if len(quantity.values) > 12 else "")))
    if quantity.target:
        target = definition_of(quantity.target)
        facts.append(("references", target.name if target is not None else quantity.target))
    return Description(title or quantity.name, kind, text=quantity.description, facts=tuple(facts))


def section_rows(definition: SectionDefinition, *, inherited: bool = True) -> tuple[tuple[str, tuple], ...]:
    """The "Quantities" and "Subsections" tables of a definition."""
    from .._describe import Row, quantity_kind

    quantities = definition.all_quantities if inherited else definition.quantities
    subs = definition.all_sub_sections if inherited else definition.sub_sections
    groups = []
    if quantities:
        groups.append(("Quantities", tuple(Row(name, quantity_kind(q), text=q.description)
                                           for name, q in quantities.items())))
    if subs:
        groups.append(("Subsections", tuple(Row(name, sub_kind(sub), text=_text_of(sub.section))
                                            for name, sub in subs.items())))
    return tuple(groups)


def sub_kind(sub: SubSectionDefinition) -> str:
    target = definition_of(sub.section)
    name = target.name if target is not None else sub.section.rsplit("/", 1)[-1].rsplit(".", 1)[-1]
    return name + ("[]" if sub.repeats else "")


def _text_of(name: str) -> str:
    target = definition_of(name)
    return target.description if target is not None else ""


def base_names(definition: SectionDefinition) -> list[str]:
    """The names of the sections a definition extends, nearest first (``isinstance`` holds for each)."""
    if definition.cls is None:
        return []
    names: list[str] = []
    for klass in definition.cls.__mro__[1:]:
        own = vars(klass).get("_m_definition")
        if own is not None and own.name != definition.name and own.name not in names:
            names.append(own.name)
    return names


def describe_section(definition: SectionDefinition, *, inherited: bool = True, depth: int = 0,
                     title: str | None = None, kind: str = "section",
                     facts: tuple[tuple[str, str], ...] = (), _seen: frozenset[str] = frozenset()) -> Description:
    from .._describe import Description

    if type(depth) is not int or depth < 0:
        raise ValueError("depth must be 0 or a positive whole number.")
    all_facts = list(facts)
    bases = base_names(definition)
    if bases:
        all_facts.append(("extends", ", ".join(bases)))
    children = []
    if depth:
        seen = _seen | {definition.qualified_name}
        subs = definition.all_sub_sections if inherited else definition.sub_sections
        for sub in subs.values():
            target = definition_of(sub.section)
            if target is not None and target.qualified_name not in seen:
                seen = seen | {target.qualified_name}
                children.append(describe_section(target, inherited=inherited, depth=depth - 1, _seen=seen))
    name = definition.qualified_name if not definition.qualified_name.startswith(("custom:", "../")) else ""
    return Description(title or definition.name, kind, name=name, text=definition.description,
                       facts=tuple(all_facts), groups=section_rows(definition, inherited=inherited),
                       children=tuple(children))
