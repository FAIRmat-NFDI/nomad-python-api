"""Describe custom schemas as Python classes, in your own ``schemas.py``.

A class describes a section of a custom schema. Its annotations are the quantities
and subsections; its built-in base classes (from ``nomad_python_api.models``) are the
NOMAD sections it extends::

    # schemas.py
    from typing import Annotated

    from nomad_python_api.models import data, runschema
    from nomad_python_api.schema import CustomSection, Ref, unit
    from nomad_python_api.units import Quantity

    class LabSample(CustomSection, data.EntryData):
        \"\"\"A wafer sample prepared in the lab.\"\"\"

        sample_id: str
        mass: Annotated[Quantity, unit("mg")]
        anneal_T: Annotated[Quantity, unit("kelvin")]
        simulation: Ref[runschema.System]

When the SDK reads data of a schema with the same section name, it uses your class
(``isinstance(entry.data, LabSample)``) and checks that the class matches the schema
NOMAD has. ``LabSample(...)`` builds data for ``project.create_entry()``, and
``project.schemas.publish(LabSample)`` turns the classes into a NOMAD schema.

A class for a section an Oasis plugin installs takes the plugin class's full name::

    class XPSMeasurement(CustomSection, basesections.Measurement,
                         name="hu_lab.schema_packages.xps.XPSMeasurement"):
        excitation_energy: Annotated[Quantity, unit("eV")]

``normalize()`` runs in your script, on each section from the innermost out, before
``create_entry()`` or ``entry.save_changes()`` uploads the data: use it to fill
derived values. NOMAD itself runs normalizers only of installed plugins, never of an
uploaded YAML schema.
"""

from __future__ import annotations

import typing
from dataclasses import dataclass
from datetime import datetime
from typing import Annotated, Any, Literal, get_args, get_origin, get_type_hints

from . import units
from .data._archive import ArchiveReference, Section
from .models._definitions import QuantityDefinition, SectionDefinition, SubSectionDefinition, register_runtime

__all__ = ["CustomSection", "Ref", "normalize", "unit", "registered"]

_REGISTRY: dict[str, type[CustomSection]] = {}
_PYTHON_TYPES = {str: "str", int: "int", float: "float", bool: "bool", datetime: "datetime"}


@dataclass(frozen=True)
class _Unit:
    name: str


def unit(name: str) -> _Unit:
    """The unit of a quantity: ``mass: Annotated[Quantity, unit("mg")]``."""
    units.unit(name)  # unknown units fail when the class is defined
    return _Unit(name)


@dataclass(frozen=True)
class _Target:
    section: type


class Ref:
    """A reference to another section: ``simulation: Ref[runschema.System]``."""

    def __class_getitem__(cls, target: type) -> Any:
        return Annotated[ArchiveReference, _Target(target)]


def registered(name: str) -> type[CustomSection] | None:
    """The class from your ``schemas.py`` registered for this section name, if any."""
    return _REGISTRY.get(name)


class CustomSection(Section):
    """Base of the classes that describe custom schema sections and Oasis plugin sections.

    Class keyword arguments: ``name`` (the section name in NOMAD; default: the class
    name; for a plugin section its full class name, such as
    ``"hu_lab.schema_packages.xps.XPSMeasurement"``) and ``strict`` (default ``True``:
    a mismatch with NOMAD's schema raises
    :class:`~nomad_python_api.exceptions.SchemaMismatchError`; ``False`` warns).

    Subclasses inherit quantities, subsections, and ``normalize()``: declare a
    variant of a section by subclassing it, in the same file or in another module.
    """

    __slots__ = ()
    _m_strict = True

    def __init_subclass__(cls, *, name: str | None = None, strict: bool = True, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if cls.__module__.startswith(("nomad_python_api.data._schemas", "nomad_python_api.data._plugins")):
            return  # classes the SDK builds from NOMAD's definitions
        section_name = name or cls.__name__
        cls._m_strict = strict
        cls._m_definition = _declared(cls, section_name)
        _REGISTRY[section_name] = cls
        register_runtime(cls._m_definition)

    def normalize(self) -> None:
        """Fill derived values before the data is uploaded. Runs locally; the default does nothing.

        ``create_entry()`` and ``entry.save_changes()`` call it on every section of the
        data, subsections first, so a parent can use values its subsections computed.
        """


def _declared(cls: type, name: str) -> SectionDefinition:
    hints = get_type_hints(cls, include_extras=True)     # each base's names resolve in its own module
    own = cls.__dict__.get("__annotations__", {})
    quantities: dict[str, QuantityDefinition] = {}
    sub_sections: dict[str, SubSectionDefinition] = {}
    for attribute in own:
        kind = _describe(attribute, hints[attribute], cls)
        if isinstance(kind, SubSectionDefinition):
            sub_sections[attribute] = kind
        else:
            quantities[attribute] = kind
    plugin = "." in name                     # a plugin section: its full class name is its qualified name
    qualified = name if plugin else f"custom:{cls.__module__}.{cls.__qualname__}"
    definition = SectionDefinition(qualified, quantities, sub_sections,
                                   (cls.__doc__ or "").strip().split("\n\n", 1)[0], cls,
                                   label=name.rsplit(".", 1)[-1] if plugin else name)
    return definition


def _describe(name: str, hint: Any, owner: type) -> QuantityDefinition | SubSectionDefinition:
    hint, shape = _unwrap_optional(hint), ()
    extras: tuple = ()
    if get_origin(hint) is Annotated:
        hint, *extras = get_args(hint)
        hint = _unwrap_optional(hint)
    if get_origin(hint) in (list, tuple, typing.List):
        (item,) = get_args(hint)[:1]
        item = _unwrap_optional(item)
        if isinstance(item, type) and issubclass(item, Section):
            return SubSectionDefinition(name, _section_name(item), repeats=True)
        hint, shape = item, ("*",)
        if get_origin(hint) is Annotated:
            hint, *more = get_args(hint)
            extras = (*extras, *more)
    if isinstance(hint, type) and issubclass(hint, Section) and hint is not ArchiveReference:
        return SubSectionDefinition(name, _section_name(hint), repeats=False)
    unit_ = next((e.name for e in extras if isinstance(e, _Unit)), None)
    target = next((e.section for e in extras if isinstance(e, _Target)), None)
    if hint is ArchiveReference or target is not None:
        return QuantityDefinition(name, "reference", shape=shape, target=_target_name(target))
    if get_origin(hint) is Literal:
        return QuantityDefinition(name, "enum", shape=shape, values=tuple(str(v) for v in get_args(hint)))
    if hint is units.Quantity:
        if unit_ is None:
            raise TypeError(f"{owner.__name__}.{name}: give the unit, e.g. Annotated[Quantity, unit('mg')].")
        return QuantityDefinition(name, "float", unit=unit_, shape=shape)
    kind = _PYTHON_TYPES.get(hint)
    if kind is None:
        raise TypeError(f"{owner.__name__}.{name}: unsupported annotation {hint!r}. Use str, int, float, bool, "
                        "datetime, Literal[...], Annotated[Quantity, unit(...)], Ref[...], a section class, "
                        "or a list of these.")
    return QuantityDefinition(name, kind, unit=unit_ if kind in ("float", "int") else None, shape=shape)


def _unwrap_optional(hint: Any) -> Any:
    args = get_args(hint)
    if get_origin(hint) in (typing.Union, getattr(__import__("types"), "UnionType", ())) and type(None) in args:
        rest = [a for a in args if a is not type(None)]
        return rest[0] if len(rest) == 1 else hint
    return hint


def _section_name(cls: type) -> str:
    definition = cls.__dict__.get("_m_definition") or getattr(cls, "_m_definition", None)
    return definition.qualified_name if definition is not None else cls.__name__


def _target_name(target: type | None) -> str:
    if target is None:
        return ""
    definition = getattr(target, "_m_definition", None)
    return definition.qualified_name if definition is not None else target.__name__


def normalize(section: Section) -> None:
    """Run ``normalize()`` on a section and everything below it, the innermost sections first."""
    from .models._definitions import definition_of

    definition = getattr(type(section), "_m_definition", None)
    if definition is not None:
        for name, sub in definition.all_sub_sections.items():
            value = section._values.get(name)
            items = value if isinstance(value, list) else [value] if isinstance(value, dict) else []
            target = definition_of(sub.section)
            cls = target.cls if target is not None and target.cls is not None else None
            for index, item in enumerate(items):
                if not isinstance(item, dict):
                    continue
                path = (*section._path, name, index) if isinstance(value, list) else (*section._path, name)
                child = _child(section, cls, item, path)
                if child is not None:
                    normalize(child)
    method = getattr(section, "normalize", None)
    if callable(method):
        method()


def _child(parent: Section, cls: type | None, values: dict, path: tuple) -> Section | None:
    """The subsection as its class, sharing the parent's stored values (changes go to the same data)."""
    from .data._archive import _section

    m_def = values.get("m_def")
    if parent._entry is not None:
        return _section(parent._entry, path, values, cls._m_definition.qualified_name if cls else None)
    chosen = registered(m_def) if isinstance(m_def, str) else None
    chosen = chosen or cls
    return chosen(None, path, values) if chosen is not None else None
