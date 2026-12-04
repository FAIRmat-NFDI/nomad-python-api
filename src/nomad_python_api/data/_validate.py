"""Checks against an injected schema, before anything is written to NOMAD.

nomad-lab already rejects values it cannot convert (``mass="heavy"``). It does not
reject two things, which these checks add:

- **unknown names**: a misspelled attribute (``sample.masss = 10``) or dict key is
  dropped silently when the archive is written;
- **converted types** (strict mode, the default for dict input): ``"12.5"`` into a float
  field or ``42`` into a text field would be converted instead of refused.

nomad-lab converts values the moment an attribute is set and drops unknown constructor
arguments before the SDK sees them, so for section *instances* only unknown attributes
can be checked; pass a dict with ``schema=`` to have every value checked.
"""

from __future__ import annotations

import difflib
from collections.abc import Mapping
from datetime import date, datetime
from typing import Any

import numpy as np
from nomad.metainfo import MSection, Reference
from nomad.metainfo.util import MSubSectionList

__all__ = ["check_data_section", "check_instance", "check_values"]

_NUMBER_KINDS = ("float", "int", "uint", "complex")


def _suggest(name: str, known: list[str]) -> str:
    close = difflib.get_close_matches(name, known, n=1)
    return f" (did you mean {close[0]!r}?)" if close else ""


def _kind(quantity: Any) -> str | None:
    if isinstance(quantity.type, Reference):
        return "reference"
    standard = getattr(quantity.type, "standard_type", None)
    return standard() if callable(standard) else None


def _number(value: Any) -> bool:
    return isinstance(value, (int, float, np.integer, np.floating)) and not isinstance(value, (bool, np.bool_))


def _scalar_problem(kind: str, value: Any, quantity: Any, where: str) -> str | None:
    """Why ``value`` is not an exact value of this kind (strict mode), or None."""
    if kind.startswith("float") or kind.startswith("complex"):
        ok = _number(value) or hasattr(value, "magnitude")              # plain number or unit object
    elif kind.startswith(("int", "uint")):
        ok = isinstance(value, (int, np.integer)) and not isinstance(value, (bool, np.bool_))
    elif kind == "str":
        ok = isinstance(value, str)
    elif kind == "bool":
        ok = isinstance(value, (bool, np.bool_))
    elif kind == "enum":
        allowed = list(getattr(quantity.type, "_list", None) or getattr(quantity.type, "values", ()) or ())
        if isinstance(value, str) and (not allowed or value in allowed):
            return None
        return f"{where}: {value!r} is not one of {', '.join(map(repr, allowed))}"
    elif kind == "datetime":
        ok = isinstance(value, (str, datetime, date))
    elif kind == "reference":
        ok = isinstance(value, (str, MSection))
    else:
        return None                                    # JSON, any, complex shapes: left to nomad-lab
    if ok:
        return None
    expected = {"str": "text", "bool": "True or False", "datetime": "a date/time or ISO text",
                "reference": "a section or a reference string"}.get(kind, kind.rstrip("0123456789") or kind)
    return f"{where}: expects {expected}, got {type(value).__name__} {value!r}"


def _unit_problem(quantity: Any, value: Any, where: str) -> str | None:
    unit = getattr(quantity, "unit", None)
    if unit is None or not hasattr(value, "to"):
        return None
    try:
        value.to(unit)
    except Exception:
        return f"{where}: unit {getattr(value, 'units', '?')} cannot be converted to {unit}"
    return None


def check_values(cls: type[MSection], values: Mapping[str, Any], *, strict: bool = True,
                 where: str | None = None) -> list[str]:
    """Problems of dict ``values`` against the section class ``cls`` (and its subsections), empty if none."""
    from ._metainfo import section_class

    where = where or cls.m_def.name
    problems: list[str] = []
    properties = cls.m_def.all_properties
    known = sorted(properties)
    for name, value in values.items():
        if name.startswith("m_"):
            continue
        prop = properties.get(name)
        here = f"{where}.{name}"
        if prop is None:
            problems.append(f"{here}: no such field{_suggest(name, known)}")
            continue
        sub = getattr(prop, "sub_section", None)
        if sub is not None:
            items = value if isinstance(value, (list, tuple)) else [value]
            target = sub.m_resolved().section_cls
            for index, item in enumerate(items):
                label = f"{here}[{index}]" if isinstance(value, (list, tuple)) else here
                if isinstance(item, MSection):
                    problems.extend(check_instance(item, where=label))
                elif isinstance(item, Mapping):
                    item_cls = section_class(item.get("m_def")) if isinstance(item.get("m_def"), str) else None
                    problems.extend(check_values(item_cls or target, item, strict=strict, where=label))
                elif item is not None:
                    problems.append(f"{label}: expects a section (dict), got {type(item).__name__}")
            continue
        if value is None:
            continue
        kind = _kind(prop)
        unit_problem = _unit_problem(prop, value, here)
        if unit_problem:
            problems.append(unit_problem)
            continue
        if not strict or kind is None:
            continue
        if prop.shape and isinstance(value, (list, tuple, np.ndarray)):
            flat = np.asarray(value, dtype=object).ravel().tolist() if not isinstance(value, np.ndarray) \
                else value.ravel().tolist()
            for index, item in enumerate(flat):
                problem = _scalar_problem(kind, item, prop, f"{here}[{index}]")
                if problem:
                    problems.append(problem)
                    break
            continue
        problem = _scalar_problem(kind, value, prop, here)
        if problem:
            problems.append(problem)
    return problems


def check_instance(section: MSection, *, where: str | None = None) -> list[str]:
    """Unknown attributes set on ``section`` or any section below it (nomad-lab would not save them)."""
    problems: list[str] = []
    for current in (section, *section.m_all_contents()):
        properties = current.m_def.all_properties
        label = current.m_path() if current is not section else (where or current.m_def.name)
        if current is not section and where:
            label = f"{where}{current.m_path()[len(section.m_path()):] if section.m_path() != '/' else current.m_path()}"
        for name in vars(current):
            if name.startswith(("m_", "_")) or name in properties:
                continue
            problems.append(f"{label}.{name}: no such field in {current.m_def.name}"
                            f"{_suggest(name, sorted(properties))}")
    return problems


def check_data_section(cls: type[MSection]) -> str | None:
    """Why ``cls`` cannot be stored in an entry's ``data`` slot (nomad-lab only warns), or None."""
    from nomad.datamodel.data import EntryData

    if isinstance(cls, type) and issubclass(cls, EntryData):
        return None
    return (f"{cls.__name__} does not derive from EntryData, which the archive's 'data' slot requires; "
            f"add EntryData (or a NOMAD concept such as BaseSection subclasses) to its bases")


def raise_problems(name: str, problems: list[str]) -> None:
    if problems:
        from ..exceptions import SchemaMismatchError

        raise SchemaMismatchError(name, problems)


def section_items(value: Any) -> list[Any]:
    return list(value) if isinstance(value, (list, tuple, MSubSectionList)) else [value]
