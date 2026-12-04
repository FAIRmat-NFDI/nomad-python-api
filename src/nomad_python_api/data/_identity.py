"""Which schema version a section class is: a fingerprint over what NOMAD's definition ID hashes.

NOMAD's ``definition_id`` hashes a definition's content *and* its package path, so a class in your
notebook, a generated module, and the stored schema file never share it, and the deployment's
IDs cannot be recomputed locally (schema files do not carry them). The fingerprint hashes the same
content without the path: names, aliases, types (enum values included), shapes, units, defaults,
dimensionality, virtual flags, base sections, subsections, inner sections, and reference targets.
Descriptions and annotations (how the GUI shows a field) are left out: they do not change the data.

Sections from nomad-lab or an installed NOMAD plugin are identified by their qualified name; sections
of a schema file or your own code (also a lab package installed here) are compared by content, recursively, so a base section or a
reference target that changed changes the fingerprint too.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any
from weakref import WeakKeyDictionary

_FINGERPRINTS: WeakKeyDictionary[Any, tuple[int, str]] = WeakKeyDictionary()

__all__ = ["definition_fingerprint", "definition_structure", "structure_differences"]


def definition_fingerprint(cls: Any) -> str:
    """A 40-character hash of ``cls``'s definition that does not depend on where the class lives.

    Kept per class until its definition changes (``m_mod_count``), so reading many entries of one
    schema computes it once.
    """
    definition = getattr(cls, "m_def", cls)
    count = getattr(definition, "m_mod_count", 0)
    try:
        known = _FINGERPRINTS.get(cls)
    except TypeError:
        known = None
    if known is not None and known[0] == count:
        return known[1]
    text = json.dumps(definition_structure(cls), sort_keys=True, default=str, separators=(",", ":"))
    found = hashlib.sha1(text.encode("utf-8")).hexdigest()
    try:
        _FINGERPRINTS[cls] = (count, found)
    except TypeError:
        pass
    return found


def definition_structure(cls: Any) -> dict[str, Any]:
    """The content the fingerprint hashes, as plain data (for diagnostics)."""
    definition = getattr(cls, "m_def", cls)
    return _section(definition, {}, root=True)


def _external(section: Any) -> str | None:
    """The qualified name of a section NOMAD imports by name (nomad-lab or an installed plugin)."""
    from ._schemas import _upstream

    cls = getattr(section, "section_cls", None)
    try:
        return section.qualified_name() if cls is not None and _upstream(cls) else None
    except Exception:                       # a definition that cannot name itself is compared by content
        return None


def _section(section: Any, seen: dict[int, str], *, root: bool = False) -> dict[str, Any]:
    section = section.m_resolved() if hasattr(section, "m_resolved") else section
    if id(section) in seen:
        return {"cycle": seen[id(section)]}
    external = None if root else _external(section)
    if external is not None:
        return {"class": external}
    seen[id(section)] = f"{section.name}#{len(seen)}"
    return {
        "name": section.name,
        "aliases": sorted(section.aliases or []),
        "extends_base_section": bool(section.extends_base_section),
        "base_sections": [_section(base, seen) for base in section.base_sections],
        "quantities": {q.name: _quantity(q, seen) for q in sorted(section.quantities, key=lambda q: q.name)},
        "sub_sections": {s.name: {"repeats": bool(s.repeats), "variable": bool(s.variable),
                                  "aliases": sorted(s.aliases or []), "section": _section(s.sub_section, seen)}
                         for s in sorted(section.sub_sections, key=lambda s: s.name)},
        "inner_sections": {i.name: _section(i, seen)
                           for i in sorted(section.inner_section_definitions, key=lambda i: i.name)},
    }


def _quantity(quantity: Any, seen: dict[int, str]) -> dict[str, Any]:
    from nomad.metainfo.metainfo import QuantityType, Reference

    kind = quantity.type
    type_: Any
    if isinstance(kind, Reference):
        target = getattr(kind, "target_section_def", None)
        type_ = {"reference": _section(target, seen) if target is not None else None}
    else:
        try:
            type_ = QuantityType().serialize(kind, section=quantity)
        except Exception:
            type_ = {"python": str(kind)}
    return {
        "type": type_,
        "shape": [str(dimension) for dimension in (quantity.shape or [])],
        "unit": str(quantity.unit) if quantity.unit is not None else None,
        "default": quantity.default,
        "dimensionality": quantity.dimensionality,
        "virtual": bool(quantity.virtual),
        "variable": bool(quantity.variable),
        "aliases": sorted(quantity.aliases or []),
    }


def structure_differences(mine: Any, theirs: Any, where: str = "", limit: int = 10) -> list[str]:
    """Where two classes' definitions differ, as ``path: yours …, stored …`` (at most ``limit``)."""
    a = mine if isinstance(mine, dict) else definition_structure(mine)
    b = theirs if isinstance(theirs, dict) else definition_structure(theirs)
    found: list[str] = []
    _diff(a, b, where or str(a.get("name", "")), found, limit)
    return found


def _diff(a: Any, b: Any, path: str, found: list[str], limit: int) -> None:
    if len(found) >= limit or a == b:
        return
    if isinstance(a, dict) and isinstance(b, dict) and not ({"cycle", "class"} & (a.keys() | b.keys())):
        for key in sorted(a.keys() | b.keys()):
            if key == "name":
                continue
            if key not in a:
                found.append(f"{path}.{key}: only in the stored schema")
            elif key not in b:
                found.append(f"{path}.{key}: only in your class")
            else:
                step = path if key in ("quantities", "sub_sections", "inner_sections", "section", "type") else f"{path}.{key}"
                _diff(a[key], b[key], step, found, limit)
            if len(found) >= limit:
                return
        return
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and all(isinstance(x, dict) for x in a + b):
        for index, (x, y) in enumerate(zip(a, b)):
            _diff(x, y, f"{path}[{index}]", found, limit)
        return
    found.append(f"{path}: yours is {_short(a)}, stored is {_short(b)}")


def _short(value: Any) -> str:
    text = json.dumps(value, sort_keys=True, default=str)
    return text if len(text) <= 80 else text[:77] + "..."
