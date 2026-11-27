"""Section definitions from NOMAD's schemas, as used by the typed archive classes.

The generated modules in ``models/_generated`` register one class per NOMAD section
definition. Each class carries a :class:`SectionDefinition` with the section's own
quantities and subsections; inherited members come from its base classes, exactly as
in NOMAD's metainfo.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from datetime import datetime
from functools import cached_property, lru_cache
from typing import Any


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

    def _bases(self) -> list[SectionDefinition]:
        if self.cls is None:
            return [self]
        return [klass._m_definition for klass in self.cls.__mro__ if "_m_definition" in vars(klass)]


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
