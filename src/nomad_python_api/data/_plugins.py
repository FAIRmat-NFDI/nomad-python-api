"""Section classes installed on the deployment by plugins, typed at runtime from ``GET /schemas``.

An Oasis can run plugins whose schema packages the SDK has no generated classes for,
such as ``hu_lab.schema_packages.xps.XPSMeasurement``. When archive data names such a
class in ``m_def`` (or a parent's subsection points to one), the SDK reads its JSON
Schema from the deployment once (``schemas:read``) and builds a typed class: quantities
with units, subsections, references, and base classes. Built-in bases stay the
generated classes, so ``isinstance(entry.data, basesections.Measurement)`` holds.

A class in your ``schemas.py`` with the plugin's full name
(``class XPSMeasurement(CustomSection, …, name="hu_lab.schema_packages.xps.XPSMeasurement")``)
is used for it and checked against the deployment's definition.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from ..exceptions import NomadError, SchemaMismatchError
from ..models._definitions import (QuantityDefinition, SectionDefinition, SubSectionDefinition, definition_of,
                                   register_runtime, section_class)

if TYPE_CHECKING:
    from ._objects import Data

__all__ = ["PluginSchemas", "definition_from_json_schema", "python_source"]

PYTHON_NAME = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+")
_SCHEMA_URL = re.compile(r"/schemas/(?P<name>[^/@]+)(?:@(?P<id>[a-f0-9]+))?$")
_ARCHIVE_SECTION = "nomad.datamodel.data.ArchiveSection"


def split_schema_url(url: str) -> tuple[str, str | None]:
    """``(qualified name, definition ID)`` of a ``$id`` or ``$ref`` URL, or of a bare name."""
    match = _SCHEMA_URL.search(url or "")
    if match:
        return match["name"], match["id"]
    name, _, definition_id = (url or "").partition("@")
    return name, definition_id or None


# ── JSON Schema → definitions ──────────────────────────────────────────────────
def _dimension(spec: dict[str, Any]) -> Any:
    low, high = spec.get("minItems"), spec.get("maxItems")
    if low is not None and low == high:
        return low
    if low is None and high is None:
        return "*"
    if high is None:
        return f"{low}..*"
    return f"{low or 0}..{high}"


def _subsection(spec: dict[str, Any]) -> tuple[str, bool] | None:
    if "$ref" in spec:
        return split_schema_url(spec["$ref"])[0], False
    items = spec.get("items")
    if spec.get("type") == "array" and isinstance(items, dict) and "$ref" in items:
        return split_schema_url(items["$ref"])[0], True
    return None


def _quantity(name: str, spec: dict[str, Any]) -> QuantityDefinition:
    nomad_type = str(spec.get("nomad_type") or "").lower()
    shape, items = [], spec
    while items.get("type") == "array" and isinstance(items.get("items"), dict):
        shape.append(_dimension(items))
        items = items["items"]
    values = tuple(str(v) for v in (items.get("enum") or spec.get("enum") or ()))
    target = ""
    if nomad_type == "reference":
        kind, target = "reference", split_schema_url(str(spec.get("reference_section_def") or ""))[0]
    elif "datetime" in nomad_type or items.get("format") == "date-time":
        kind = "datetime"
    elif nomad_type == "enum" or values:
        kind = "enum"
    elif "bool" in nomad_type:
        kind = "bool"
    elif "int" in nomad_type:
        kind = "int"
    elif "float" in nomad_type or "double" in nomad_type:
        kind = "float"
    elif "json" in nomad_type or "dict" in nomad_type:
        kind = "json"
    elif "str" in nomad_type:
        kind = "str"
    else:
        kind = {"number": "float", "integer": "int", "string": "str", "boolean": "bool",
                "object": "json"}.get(str(items.get("type")), "other")
    return QuantityDefinition(name, kind, unit=spec.get("unit") or items.get("unit") or None, shape=tuple(shape),
                              values=values, description=str(spec.get("description") or "").strip(),
                              target=target)


def definition_from_json_schema(name: str, spec: dict[str, Any]) -> tuple[SectionDefinition, list[str]]:
    """The definition of one section from its JSON Schema, and the full names of its bases."""
    quantities: dict[str, QuantityDefinition] = {}
    sub_sections: dict[str, SubSectionDefinition] = {}
    for member, prop in (spec.get("properties") or {}).items():
        if not isinstance(prop, dict):
            continue
        sub = _subsection(prop)
        if sub is not None:
            sub_sections[member] = SubSectionDefinition(member, sub[0], sub[1])
        else:
            quantities[member] = _quantity(member, prop)
    bases = [split_schema_url(base["$ref"])[0] for base in spec.get("allOf") or [] if "$ref" in base]
    definition = SectionDefinition(name, quantities, sub_sections, str(spec.get("description") or "").strip(),
                                   label=str(spec.get("title") or name.rsplit(".", 1)[-1]),
                                   definition_id=split_schema_url(str(spec.get("$id") or ""))[1])
    return definition, bases


# ── the registry ───────────────────────────────────────────────────────────────
class PluginSchemas:
    """Per client: section classes read from the deployment's ``/schemas``, by full class name."""

    def __init__(self, data: Data) -> None:
        self._data = data
        self._classes: dict[str, type | None] = {}
        self._specs: dict[str, dict[str, Any]] = {}

    def lookup(self, name: str) -> type | None:
        """The class for a full class name: a generated one, or one built from the deployment's schema."""
        if not isinstance(name, str):
            return None
        name = split_schema_url(name)[0]
        if not PYTHON_NAME.fullmatch(name):
            return None
        known = section_class(name)
        if known is not None:
            return known
        if name in self._classes:
            return self._classes[name]
        self._classes[name] = None                      # a miss, or a lookup in progress
        if name not in self._specs:
            try:
                self._absorb(self._data._client.metainfo.get_schema(name))
            except NomadError:
                return None                             # not installed, not allowed, or unreachable
        spec = self._specs.get(name)
        if spec is None:
            return None
        cls = self._build(name, spec)
        self._classes[name] = cls
        for sub in cls._m_definition.sub_sections.values():       # parts already read: build them too
            if sub.section in self._specs and sub.section not in self._classes:
                self.lookup(sub.section)
        return cls

    def _absorb(self, document: dict[str, Any]) -> None:
        root = split_schema_url(str(document.get("$id") or ""))[0]
        if root:
            self._specs.setdefault(root, document)
        for key, spec in (document.get("$defs") or {}).items():
            if isinstance(spec, dict):
                self._specs.setdefault(split_schema_url(str(spec.get("$id") or key))[0] or key, spec)

    def _build(self, name: str, spec: dict[str, Any]) -> type:
        from ..schema import registered
        from ._archive import Section
        from ._schemas import _check

        definition, base_names = definition_from_json_schema(name, spec)
        bases: list[type] = []
        for base_name in base_names:
            base = self.lookup(base_name)
            if base is not None and base not in bases:
                bases.append(base)
        user = registered(name)
        if user is not None:
            _check(user, definition)
            bases = [user, *(b for b in bases if not issubclass(user, b))]
        if not bases:
            bases = [section_class(_ARCHIVE_SECTION) or Section]
        namespace = {"__slots__": (), "_m_definition": definition, "__module__": __name__,
                     "__doc__": definition.description or None}
        try:
            cls = type(definition.name, tuple(bases), namespace)
        except TypeError:                               # inconsistent base order: keep the first base
            cls = type(definition.name, (bases[0],), namespace)
        definition.cls = cls
        register_runtime(definition)
        return cls

    def forget(self) -> None:
        self._classes.clear()
        self._specs.clear()


def plugin_class(entry: Any, name: Any) -> type | None:
    """The plugin class for an ``m_def`` or subsection target, if the deployment has one."""
    if entry is None or not isinstance(name, str):
        return None
    try:
        return entry._data._plugins.lookup(name)
    except SchemaMismatchError:
        raise
    except NomadError:
        return None


# ── schemas.py from the deployment's definitions ───────────────────────────────
_PYTHON_TYPES = {"str": "str", "int": "int", "float": "float", "bool": "bool", "datetime": "datetime"}


def _closure(classes: list[type], resolve: Any) -> list[type]:
    """The classes and the plugin sections they extend or contain, bases and parts first."""
    ordered: list[type] = []

    def visit(cls: type) -> None:
        if cls in ordered or not _is_plugin(cls):
            return
        definition = cls.__dict__["_m_definition"]
        for base in cls.__bases__:
            visit(base)
        for sub in definition.sub_sections.values():
            target = resolve(sub.section)
            if target is not None:
                visit(target)
        for quantity in definition.quantities.values():
            if quantity.type == "reference" and quantity.target:
                target = resolve(quantity.target)
                if target is not None:
                    visit(target)
        ordered.append(cls)

    for cls in classes:
        visit(cls)
    return ordered


def _is_plugin(cls: type) -> bool:
    return cls.__module__ == __name__ and "_m_definition" in cls.__dict__


def _generated(cls: type) -> str | None:
    module = cls.__module__
    prefix = "nomad_python_api.models._generated."
    return f"{module.removeprefix(prefix)}.{cls.__name__}" if module.startswith(prefix) else None


def _quote(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def python_source(classes: list[type], *, title: str, resolve: Any = None) -> str:
    """A ``schemas.py`` with one ``CustomSection`` class per plugin class (and the ones they need).

    ``resolve`` finds the class for a full name (for subsections and reference targets).
    """
    if resolve is None:
        def resolve(name: str) -> type | None:
            found = definition_of(name)
            return found.cls if found is not None else None
    ordered = _closure(classes, resolve)
    local = {cls.__dict__["_m_definition"].qualified_name: cls.__name__ for cls in ordered}
    modules: set[str] = set()
    uses = {"Annotated": False, "Literal": False, "datetime": False, "Quantity": False, "Ref": False, "unit": False}

    def ref_target(target: str) -> str:
        if target in local:
            return local[target]
        cls = section_class(target)
        name = _generated(cls) if cls is not None else None
        if name is None:
            return "Section"
        modules.add(name.split(".", 1)[0])
        return name

    def annotation(q: QuantityDefinition) -> str:
        if q.type == "reference":
            uses["Ref"] = True
            text = f"Ref[{ref_target(q.target)}]" if q.target else "Ref[Section]"
        elif q.type == "enum" and q.values:
            uses["Literal"] = True
            text = "Literal[" + ", ".join(_quote(v) for v in q.values) + "]"
        elif q.unit and q.type in ("float", "int"):
            uses["Annotated"] = uses["Quantity"] = uses["unit"] = True
            text = f"Annotated[Quantity, unit({_quote(q.unit)})]"
        else:
            text = _PYTHON_TYPES.get(q.type, "str")
            uses["datetime"] = uses["datetime"] or text == "datetime"
        return f"list[{text}]" if q.shape else text

    blocks = []
    for cls in ordered:
        definition: SectionDefinition = cls.__dict__["_m_definition"]
        bases = []
        for base in cls.__bases__:
            own = base.__dict__.get("_m_definition")
            if own is None:
                continue
            if own.qualified_name in local:
                bases.append(local[own.qualified_name])
            else:
                generated = _generated(base)
                if generated is not None:
                    modules.add(generated.split(".", 1)[0])
                    bases.append(generated)
        local_base = any(base in local.values() for base in bases)
        head = ", ".join(bases if local_base else ["CustomSection", *bases])   # a local base is a CustomSection
        first = f"class {cls.__name__}({head}, name={_quote(definition.qualified_name)}):"
        if len(first) > 100:
            indent = " " * (len(cls.__name__) + 7)
            first = f"class {cls.__name__}({head},\n{indent}name={_quote(definition.qualified_name)}):"
        lines = [first]
        doc = definition.description.replace('"""', "'''").strip()
        lines.append(f'    """{doc}"""' if doc else f'    """{definition.name}."""')
        members = []
        for q in definition.quantities.values():
            members.append(f"    {q.name}: {annotation(q)}")
        for sub in definition.sub_sections.values():
            target = local.get(sub.section) or ref_target(sub.section)
            members.append(f"    {sub.name}: list[{target}]" if sub.repeats else f"    {sub.name}: {target}")
        if members:
            lines.append("")
            lines += members
        blocks.append("\n".join(lines))

    header = [f'"""{title}"""', ""]
    imports = []
    if uses["datetime"]:
        imports.append("from datetime import datetime")
    typing_names = [n for n in ("Annotated", "Literal") if uses[n]]
    if typing_names:
        imports.append(f"from typing import {', '.join(typing_names)}")
    if imports:
        imports.append("")
    if modules:
        imports.append(f"from nomad_python_api.models import {', '.join(sorted(modules))}")
    schema_names = ["CustomSection", *(n for n in ("Ref", "unit") if uses[n])]
    imports.append(f"from nomad_python_api.schema import {', '.join(schema_names)}")
    if any("Ref[Section]" in block or ": Section" in block for block in blocks):
        imports.append("from nomad_python_api.data import Section")
    if uses["Quantity"]:
        imports.append("from nomad_python_api.units import Quantity")
    return "\n".join(header + imports) + "\n\n\n" + "\n\n\n".join(blocks) + "\n"
