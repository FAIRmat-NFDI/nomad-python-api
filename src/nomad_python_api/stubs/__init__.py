"""Generate optional IDE stubs for trusted, installed NOMAD schema classes."""

from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Iterable
from datetime import datetime
from importlib.util import find_spec
from keyword import iskeyword
from pathlib import Path
from typing import Any

from nomad.metainfo import MEnum, MSection
from nomad.metainfo import Quantity as QuantityDefinition
from nomad.metainfo import Section as SectionDefinition

from ..data._metainfo import sub_definition

__all__ = ["generate_stubs"]


def _qualified(cls: type[MSection]) -> str:
    return f"{cls.__module__}.{cls.__name__}"


def _target(root: Path, module: str) -> Path:
    parts = module.split(".")
    if any(not part.isidentifier() or iskeyword(part) for part in parts):
        raise ValueError(f"Model module is not a valid import path: {module!r}.")
    spec = find_spec(module)
    base = root.joinpath(*parts)
    return base / "__init__.pyi" if spec is not None and spec.submodule_search_locations is not None \
        else base.with_suffix(".pyi")


def _quantity_type(quantity: QuantityDefinition) -> str:
    if quantity.unit is not None:
        return "Quantity"
    if quantity.shape:
        return "ndarray[Any, Any]"
    kind = quantity.type
    if isinstance(kind, MEnum):
        values = ", ".join(repr(str(value)) for value in kind)
        return f"Literal[{values}]" if values else "str"
    if kind in (str, int, float, bool):
        return kind.__name__
    if kind is datetime or "datetime" in type(kind).__name__.lower():
        return "datetime"
    name = getattr(kind, "__name__", "")
    if name in {"str", "int", "float", "bool"}:
        return name
    standard = kind.standard_type() if callable(getattr(kind, "standard_type", None)) else ""
    if isinstance(standard, str):
        if standard.startswith(("int", "uint")):
            return "int"
        if standard.startswith("float"):
            return "float"
        if standard.startswith("complex"):
            return "complex"
        if standard in {"bool", "boolean"}:
            return "bool"
        if standard in {"str", "string"}:
            return "str"
    if "reference" in type(kind).__name__.lower():
        return "MSection | MProxy"
    return "Any"


def _subsection_type(definition: SectionDefinition, repeats: bool) -> str:
    cls = definition.section_cls
    name = cls.__name__ if isinstance(cls, type) else "MSection"
    return f"Sequence[{name}]" if repeats else name


def _related(models: Iterable[type[MSection]], *, maximum: int) -> list[type[MSection]]:
    selected = list(dict.fromkeys(models))
    roots = {cls.__module__.partition(".")[0] for cls in selected}
    queue = deque(selected)
    seen = set(selected)
    while queue:
        cls = queue.popleft()
        for subsection in cls.m_def.all_sub_sections.values():
            definition = sub_definition(subsection)
            related = definition.section_cls if definition is not None else None
            if not isinstance(related, type) or not issubclass(related, MSection):
                continue
            if related.__module__.partition(".")[0] not in roots or related in seen:
                continue
            if len(seen) >= maximum:
                raise ValueError(f"Related schema graph exceeds max_models={maximum}.")
            seen.add(related)
            queue.append(related)
    return sorted(seen, key=_qualified)


def _module_source(classes: list[type[MSection]]) -> str:
    local = {cls.__name__ for cls in classes}
    external: dict[tuple[str, str], str] = {}
    for cls in classes:
        for base in cls.__bases__:
            if isinstance(base, type) and issubclass(base, MSection) and base is not MSection:
                if base.__module__ != cls.__module__:
                    external[(base.__module__, base.__name__)] = f"_Base_{len(external)}"
        for subsection in cls.m_def.all_sub_sections.values():
            definition = sub_definition(subsection)
            target = definition.section_cls if definition is not None else None
            if (isinstance(target, type) and target.__name__ not in local
                    and target.__module__ != cls.__module__):
                external.setdefault((target.__module__, target.__name__), f"_Type_{len(external)}")

    lines = [
        '"""Generated from installed NOMAD Metainfo definitions; do not edit."""',
        "",
        "from datetime import datetime",
        "from typing import Any, Literal, Sequence",
        "from numpy import ndarray",
        "from pint import Quantity",
        "from nomad.metainfo import MProxy, MSection  # type: ignore[import-untyped]",
    ]
    for (module, name), alias in sorted(external.items()):
        lines.append(f"from {module} import {name} as {alias}  # type: ignore[import-untyped]")
    lines.append("")

    for cls in classes:
        bases: list[str] = []
        for base in cls.__bases__:
            if not isinstance(base, type) or not issubclass(base, MSection):
                continue
            if base is MSection:
                bases.append("MSection")
            elif base.__module__ == cls.__module__ and base.__name__ in local:
                bases.append(base.__name__)
            elif base.__module__ == cls.__module__:
                bases.append("MSection")
            else:
                bases.append(external[(base.__module__, base.__name__)])
        header = f"class {cls.__name__}({', '.join(bases) or 'MSection'}):  # type: ignore[misc]"
        lines.append(header)
        fields: list[tuple[str, str]] = []
        for name, quantity in sorted(cls.m_def.all_quantities.items()):
            fields.append((name, _quantity_type(quantity)))
        for name, subsection in sorted(cls.m_def.all_sub_sections.items()):
            definition = sub_definition(subsection)
            if definition is None:
                field_type = "MSection"
            else:
                target = definition.section_cls
                if (isinstance(target, type) and target.__name__ not in local
                        and target.__module__ != cls.__module__):
                    field_type = external[(target.__module__, target.__name__)]
                    if subsection.repeats:
                        field_type = f"Sequence[{field_type}]"
                elif isinstance(target, type) and target.__name__ not in local:
                    field_type = "Sequence[MSection]" if subsection.repeats else "MSection"
                else:
                    field_type = _subsection_type(definition, subsection.repeats)
            fields.append((name, field_type))
        if not fields:
            lines.append("    ...")
            lines.append("")
            continue
        for name, field_type in fields:
            lines.append(f"    {name}: {field_type} | None")
        lines.append("")
        lines.append("    def __init__(self, *,")
        for name, field_type in fields:
            lines.append(f"        {name}: {field_type} | None = ...,")
        lines.append("    ) -> None: ...")
        lines.append("")
    lines.append("def __getattr__(name: str) -> Any: ...")
    lines.append("")
    return "\n".join(lines)


def generate_stubs(
    models: Iterable[type[MSection]],
    destination: str | Path,
    *,
    include_related: bool = True,
    overwrite: bool = False,
    max_models: int = 256,
) -> tuple[Path, ...]:
    """Write module-mirroring ``.pyi`` files for installed native model classes.

    The caller must import and pass trusted classes explicitly. No deployment
    response is interpreted as Python and no installed package is modified.
    """
    selected = list(models)
    if not selected or any(not isinstance(cls, type) or not issubclass(cls, MSection) for cls in selected):
        raise TypeError("models must contain at least one native NOMAD MSection class.")
    if type(max_models) is not int or max_models < 1:
        raise ValueError("max_models must be a positive integer.")
    if len(set(selected)) > max_models:
        raise ValueError(f"Selected model count exceeds max_models={max_models}.")
    classes = _related(selected, maximum=max_models) if include_related else sorted(set(selected), key=_qualified)
    by_module: dict[str, list[type[MSection]]] = defaultdict(list)
    for cls in classes:
        by_module[cls.__module__].append(cls)

    root = Path(destination)
    targets = {_target(root, module): values for module, values in by_module.items()}
    if not overwrite:
        existing = [path for path in targets if path.exists()]
        if existing:
            raise FileExistsError(f"Refusing to overwrite generated stub: {existing[0]}")
    written: list[Path] = []
    for path, module_classes in sorted(targets.items(), key=lambda item: str(item[0])):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_module_source(sorted(module_classes, key=lambda cls: cls.__name__)), encoding="utf-8")
        written.append(path)
    return tuple(written)
