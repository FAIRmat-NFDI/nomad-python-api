"""Private reflection helpers for installed native NOMAD Metainfo classes.

The SDK never imports a module named by server data.  Known Central schema
packages are initialized explicitly and Oasis classes become available after
their installed plugin package has registered them with NOMAD Metainfo."""

from __future__ import annotations

import sys
from datetime import datetime
from functools import lru_cache
from typing import Any
import numpy as np
from nomad.metainfo import MEnum, MSection, Package
from nomad.metainfo import Quantity as QuantityDefinition
from nomad.metainfo import Section as SectionDefinition
from nomad.metainfo import SubSection as SubSectionDefinition
from .._describe import Description, Row
from ..units import registry
import re


_SHORT_NAME_ROOTS = ("runschema", "simulationworkflowschema", "nomad_simulations")
_SUPPORTED_MODULE_ROOTS = ("nomad.datamodel", *_SHORT_NAME_ROOTS)


def _initialize_supported_packages() -> None:
    """Register nomad-lab's own packages, and Central's schema plugins when they are installed.

    With ``nomad-python-api[core]`` only nomad-lab is installed: the plugins are skipped, exactly as
    nomad-lab itself skips them (``EntryArchive`` then has no ``run`` slot). ``[data]`` installs them.
    Users' own models register themselves when imported.
    """
    import nomad.datamodel  # noqa: F401
    from nomad.datamodel import data, results  # noqa: F401
    from nomad.datamodel.metainfo import eln, simulation, workflow  # noqa: F401
    from nomad.datamodel.metainfo.basesections import v1, v2  # noqa: F401

    for load in (_load_runschema, _load_simulationworkflowschema, _load_nomad_simulations):
        try:
            load()
        except ImportError:
            continue                                   # plugin not installed: core mode


def _load_runschema() -> None:
    from runschema import load_module

    load_module()


def _load_simulationworkflowschema() -> None:
    from simulationworkflowschema import load_modules

    load_modules()


def _load_nomad_simulations() -> None:
    # The new simulation package exposes its Metainfo through its NOMAD entry
    # point rather than importing schema modules from the distribution root.
    from nomad_simulations.schema_packages import nomad_simulations_plugin

    nomad_simulations_plugin.load()


def plugin_installed(module: str) -> bool:
    """Whether an optional schema plugin (``runschema``…) can be imported here."""
    import importlib.util

    try:
        return importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):
        return False


@lru_cache(maxsize=1)
def _initialize_once() -> None:
    _initialize_supported_packages()


def _registry_signature() -> tuple[tuple[int, int], ...]:
    return tuple(
        sorted((id(package), len(package.section_definitions)) for package in Package.registry.values())
    )


@lru_cache(maxsize=8)
def _registered_classes(signature: tuple[tuple[int, int], ...]) -> dict[str, type[MSection]]:
    del signature
    classes: dict[str, type[MSection]] = {}
    ambiguous: set[str] = set()
    for package in Package.registry.values():
        for definition in package.section_definitions:
            cls = definition.section_cls
            if not isinstance(cls, type) or not issubclass(cls, MSection):
                continue
            names = {definition.qualified_name(), f"{cls.__module__}.{cls.__name__}"}
            root = cls.__module__.partition(".")[0]
            if root in _SHORT_NAME_ROOTS:
                names.add(f"{root}.{cls.__name__}")
            for name in names:
                previous = classes.get(name)
                if previous is not None and previous is not cls:
                    ambiguous.add(name)
                else:
                    classes[name] = cls

    # A few abstract/core definitions (notably EntryData and Activity) are
    # intentionally absent from Package.registry in NOMAD 2.0.1. Inspect only
    # modules that the SDK initialized from its pinned, trusted data extra.
    # This does not import anything and never follows a server-provided name.
    for module_name, module in tuple(sys.modules.items()):
        if module is None or not any(
            module_name == root or module_name.startswith(root + ".")
            for root in _SUPPORTED_MODULE_ROOTS
        ):
            continue
        for cls in vars(module).values():
            if (
                not isinstance(cls, type)
                or not issubclass(cls, MSection)
                or cls.__module__ != module_name
            ):
                continue
            definition = getattr(cls, "m_def", None)
            if not isinstance(definition, SectionDefinition):
                continue
            names = {definition.qualified_name(), f"{cls.__module__}.{cls.__name__}"}
            root = cls.__module__.partition(".")[0]
            if root in _SHORT_NAME_ROOTS:
                names.add(f"{root}.{cls.__name__}")
            for name in names:
                previous = classes.get(name)
                if previous is not None and previous is not cls:
                    ambiguous.add(name)
                else:
                    classes[name] = cls
    for name in ambiguous:
        classes.pop(name, None)

    # simulationworkflowschema intentionally publishes stable short m_def names
    # such as ``simulationworkflowschema.SinglePoint``. Its loader places the
    # authoritative class behind each public root attribute, which disambiguates
    # same-named helper definitions in submodules.
    workflow_module = sys.modules.get("simulationworkflowschema")
    if workflow_module is not None:
        for name in getattr(workflow_module, "__all__", ()):
            cls = getattr(workflow_module, name, None)
            if isinstance(cls, type) and issubclass(cls, MSection):
                classes[f"simulationworkflowschema.{name}"] = cls
    return classes


def section_class(name: str | None) -> type[MSection] | None:
    """Return an already registered native class without importing from ``name``."""
    if not isinstance(name, str) or not name:
        return None
    _initialize_once()
    return _registered_classes(_registry_signature()).get(name)


def definition_of(name: str | None) -> SectionDefinition | None:
    cls = section_class(name)
    return cls.m_def if cls is not None else None


def convert_value(definition: QuantityDefinition | None, value: Any) -> Any:
    """Present a REST search value according to an upstream quantity definition."""
    if definition is None or value is None:
        return value
    if definition.unit is not None:
        magnitude = np.asarray(value) if isinstance(value, list) else value
        return registry.Quantity(magnitude, definition.unit)
    kind = type(definition.type).__name__.lower()
    if "datetime" in kind and isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return value
    return value


def quantity_values(definition: QuantityDefinition) -> tuple[str, ...]:
    return tuple(str(value) for value in definition.type) if isinstance(definition.type, MEnum) else ()


def quantity_kind(definition: QuantityDefinition | None) -> str:
    if definition is None:
        return "value"
    kind = type(definition.type).__name__.removeprefix("M").lower()
    return f"{kind}{' [' + str(definition.unit) + ']' if definition.unit is not None else ''}"


def sub_definition(subsection: SubSectionDefinition) -> SectionDefinition | None:
    target = subsection.sub_section
    try:
        return target.m_resolved()
    except AttributeError:
        return target if isinstance(target, SectionDefinition) else None


def sub_kind(subsection: SubSectionDefinition | None) -> str:
    if subsection is None:
        return "section"
    target = sub_definition(subsection)
    label = target.name if target is not None else "section"
    return f"list[{label}]" if subsection.repeats else label


def base_names(definition: SectionDefinition) -> list[str]:
    return [base.qualified_name() for base in definition.base_sections]


def describe_quantity(
    definition: QuantityDefinition, *, title: str | None = None, kind: str = "quantity"
) -> Description:
    facts = [("type", type(definition.type).__name__)]
    if definition.unit is not None:
        facts.append(("unit", str(definition.unit)))
    if definition.shape:
        facts.append(("shape", str(list(definition.shape))))
    values = quantity_values(definition)
    if values:
        facts.append(("values", ", ".join(values)))
    return Description(title or definition.name, kind, text=definition.description or "", facts=tuple(facts))


def describe_section(
    definition: SectionDefinition,
    *,
    inherited: bool = True,
    depth: int = 0,
    title: str | None = None,
    kind: str = "section definition",
    facts: tuple[tuple[str, str], ...] = (),
) -> Description:
    quantities = definition.all_quantities if inherited else {q.name: q for q in definition.quantities}
    subsections = definition.all_sub_sections if inherited else {s.name: s for s in definition.sub_sections}
    qrows = tuple(Row(name, quantity_kind(item), text=item.description or "") for name, item in quantities.items())
    srows = tuple(Row(name, sub_kind(item)) for name, item in subsections.items())
    groups = tuple(group for group in (("Quantities", qrows), ("Subsections", srows)) if group[1])
    inherited_facts = (("extends", ", ".join(base_names(definition))),) if definition.base_sections else ()
    children = ()
    if depth:
        children = tuple(
            describe_section(target, depth=depth - 1)
            for sub in subsections.values()
            if (target := sub_definition(sub)) is not None
        )
    return Description(
        title or definition.name,
        kind,
        text=definition.description or "",
        facts=(*inherited_facts, *facts),
        groups=groups,
        children=children,
    )




def resolve_definition_proxies(package: Any) -> Any:
    """Point base sections and subsections of a package built from a document at their definitions.

    ``Package.m_from_dict`` leaves these references as proxies. Reading ``section_cls`` on a proxy
    makes nomad-lab build a *new* class from the proxy, so a subsection's class and a subclass's
    base would not be the package's own classes (a nested section would not be an instance of the
    class you import, and nomad-lab warns that it "is not derived from its definition"). Call this
    before the first ``section_cls``; a reference that cannot be resolved (a plugin that is not
    installed) stays a proxy, as before.
    """
    from nomad.metainfo import Section

    def resolved(proxy: Any) -> Any:
        try:
            return proxy.m_resolved()
        except Exception:
            return proxy

    for section in [package, *package.m_all_contents()]:
        if not isinstance(section, Section):
            continue
        if section.base_sections:
            section.base_sections = [resolved(base) for base in section.base_sections]
        for sub in section.sub_sections:
            if sub.sub_section is not None:
                sub.sub_section = resolved(sub.sub_section)
    return package


_SCHEMA_URL = re.compile(r"/schemas/(?P<name>[^/@]+)(?:@(?P<id>[a-f0-9]+))?$")


def split_schema_url(url: str) -> tuple[str, str | None]:
    """Return the qualified name and optional definition ID from a schema URL."""
    match = _SCHEMA_URL.search(url or "")
    if match:
        return match["name"], match["id"]
    name, _, definition_id = (url or "").partition("@")
    return name, definition_id or None


def installed_class(name: Any) -> type | None:
    """The locally installed class for a qualified name or schema URL, or ``None``.

    Deliberately uncached here: ``section_class`` caches per registry state, so a
    plugin imported later in the session is found on the next lookup.
    """
    if not isinstance(name, str) or not name:
        return None
    return section_class(split_schema_url(name)[0])


def python_source(classes: list[type], *, title: str) -> str:
    """Return explicit imports for native classes already installed locally.

    This intentionally does not synthesize classes from deployment JSON Schema.
    Oasis users install the matching plugin distribution and import its classes.
    """
    lines = [f'"""{title}"""', ""]
    for cls in sorted(set(classes), key=lambda item: (item.__module__, item.__name__)):
        lines.append(f"from {cls.__module__} import {cls.__name__}")
    return "\n".join(lines) + "\n"

__all__ = ["QuantityDefinition", "SectionDefinition", "SubSectionDefinition", "base_names", "convert_value", "definition_of", "describe_quantity", "describe_section", "installed_class", "python_source", "quantity_kind", "quantity_values", "section_class", "split_schema_url", "sub_definition", "sub_kind"]
