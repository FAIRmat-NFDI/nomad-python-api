"""Generate the typed archive classes from a metainfo snapshot.

Usage (from the repository root, no NOMAD installation needed)::

    python tools/codegen/generate.py tools/codegen/snapshot/metainfo-2.0.1.json.gz
    python tools/codegen/generate.py --check      # CI: fail if the committed code is stale

Reads the snapshot written by ``export_metainfo.py`` and writes
``src/nomad_python_api/models/_generated/``: one module per group of NOMAD packages,
plus ``_index.py`` that maps every name used in ``m_def`` to its class. The output is
deterministic, so CI can check that the committed code matches the snapshot.
"""

from __future__ import annotations

import gzip
import json
import keyword
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src" / "nomad_python_api" / "models" / "_generated"
BASE = "nomad.metainfo.metainfo.MSection"   # NOMAD's root class → the SDK's Section
_PY_TYPES = {"str": "str", "int": "int", "float": "float", "bool": "bool", "datetime": "datetime",
             "enum": "str", "reference": "ArchiveReference", "json": "dict[str, Any]"}


def module_of(qualified: str, groups: dict[str, str]) -> str:
    """The generated module for a definition: the longest matching package prefix."""
    best = max((prefix for prefix in groups if qualified == prefix or qualified.startswith(prefix + ".")),
               key=len, default=None)
    return groups[best] if best else "other"


def python_name(name: str) -> str:
    name = re.sub(r"\W", "_", name)
    return name + "_" if keyword.iskeyword(name) or not name or name[0].isdigit() else name


def order(sections: dict[str, dict]) -> list[str]:
    """Definitions with every base before its subclasses; ties sorted by name."""
    done: list[str] = []
    seen: set[str] = set()

    def visit(name: str, stack: tuple[str, ...] = ()) -> None:
        if name in seen or name not in sections:
            return
        if name in stack:
            raise ValueError(f"Inheritance cycle at {name}")
        for base in sections[name]["bases"]:
            visit(base, stack + (name,))
        seen.add(name)
        done.append(name)

    for name in sorted(sections):
        visit(name)
    return done


def literal(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)


def quantity_line(name: str, q: dict) -> str:
    parts = [literal(name), literal(q["type"])]
    extra = []
    if q.get("unit"):
        extra.append(f"unit={literal(q['unit'])}")
    if q.get("shape"):
        extra.append(f"shape={tuple(q['shape'])!r}")
    if q.get("values"):
        extra.append(f"values={tuple(q['values'])!r}")
    if q.get("description"):
        extra.append(f"description={literal(q['description'])}")
    return f"Q({', '.join(parts + extra)})"


def annotation(q: dict) -> str:
    kind = _PY_TYPES.get(q["type"], "Any")
    if q.get("unit"):
        kind = "Quantity"
    return f"list[{kind}]" if q.get("shape") and kind not in ("Quantity",) else kind


def generate(snapshot: dict) -> dict[str, str]:
    sections: dict[str, dict] = snapshot["sections"]
    groups: dict[str, str] = snapshot["modules"]
    names: dict[str, str] = {}
    used: dict[str, set[str]] = defaultdict(set)
    for qualified in sorted(sections):
        module = module_of(qualified, groups)
        candidate = python_name(sections[qualified]["name"])
        while candidate in used[module]:
            candidate += "_"
        used[module].add(candidate)
        names[qualified] = candidate

    bodies: dict[str, list[str]] = defaultdict(list)
    imports: dict[str, set[str]] = defaultdict(set)
    index: dict[str, tuple[str, str]] = {}
    for qualified in order(sections):
        spec = sections[qualified]
        module = module_of(qualified, groups)
        bases = []
        for base in spec["bases"]:
            if base == BASE or base not in sections:
                continue
            base_module = module_of(base, groups)
            if base_module == module:
                bases.append(names[base])
            else:
                imports[module].add(base_module)
                bases.append(f"_{base_module}.{names[base]}")
        bases = bases or ["Section"]
        cls = names[qualified]
        doc = (spec.get("description") or f"NOMAD section ``{qualified}``.").strip()
        doc = doc.replace("\\", "\\\\").replace('"""', "'''")
        lines = [f"class {cls}({', '.join(bases)}):", f'    """{doc}"""', "", "    __slots__ = ()"]
        for name, q in spec["quantities"].items():
            if name.isidentifier() and not keyword.iskeyword(name):
                lines.append(f"    {name}: {annotation(q)}")
        for name, sub in spec["sub_sections"].items():
            if name.isidentifier() and not keyword.iskeyword(name):
                target = names.get(sub["section"], "Section")
                same = sub["section"] in sections and module_of(sub["section"], groups) == module
                kind = target if same else "Section"
                lines.append(f"    {name}: {'SectionList' if sub['repeats'] else kind}")
        quantities = ",\n        ".join(f"{literal(n)}: {quantity_line(n, q)}" for n, q in spec["quantities"].items())
        subs = ",\n        ".join(f"{literal(n)}: S({literal(n)}, {literal(s['section'])}, {s['repeats']})"
                                   for n, s in spec["sub_sections"].items())
        lines.append(f"    _m_definition = D(\n        {literal(qualified)},\n"
                     f"        {{{quantities}}},\n        {{{subs}}},\n"
                     f"        {literal(spec.get('description') or '')},\n    )")
        lines.append("")
        lines.append(f"{cls}._m_definition.cls = {cls}")
        bodies[module].append("\n".join(lines))
        for alias in [qualified, *spec.get("aliases", [])]:
            index.setdefault(alias, (module, cls))

    files: dict[str, str] = {}
    header = (f'"""Generated from NOMAD {snapshot["nomad_version"]} by tools/codegen/generate.py. Do not edit."""\n\n'
              "# ruff: noqa\n# fmt: off\nfrom __future__ import annotations\n\nfrom datetime import datetime\n"
              "from typing import Any\n\n"
              "from ...data._archive import ArchiveReference, Section, SectionList\n"
              "from ...units import Quantity\n"
              "from .._definitions import QuantityDefinition as Q\n"
              "from .._definitions import SectionDefinition as D\n"
              "from .._definitions import SubSectionDefinition as S\n")
    for module, body in bodies.items():
        extra = "".join(f"from . import {m} as _{m}\n" for m in sorted(imports[module]))
        files[f"{module}.py"] = header + extra + "\n\n" + "\n\n\n".join(body) + "\n"
    lines = [f'"""Generated from NOMAD {snapshot["nomad_version"]}: definition name → (module, class)."""',
             "", "# fmt: off", f"NOMAD_VERSION = {literal(snapshot['nomad_version'])}",
             f"DISTRIBUTIONS = {snapshot['distributions']!r}", "", "INDEX = {"]
    lines += [f"    {literal(alias)}: ({literal(m)}, {literal(c)})," for alias, (m, c) in sorted(index.items())]
    lines += ["}", ""]
    files["_index.py"] = "\n".join(lines)
    files["__init__.py"] = '"""Generated typed archive classes. Do not edit; see tools/codegen."""\n'
    return files


def main(argv: list[str]) -> int:
    check = "--check" in argv
    args = [a for a in argv[1:] if a != "--check"]
    source = Path(args[0]) if args else sorted((ROOT / "tools/codegen/snapshot").glob("*.json.gz"))[-1]
    snapshot = json.loads(gzip.decompress(source.read_bytes()))
    files = generate(snapshot)
    if check:
        current = {p.name: p.read_text(encoding="utf-8") for p in OUT.glob("*.py")} if OUT.exists() else {}
        stale = sorted(set(files) ^ set(current) | {n for n in files if current.get(n) != files[n]})
        if stale:
            print(f"Generated code is out of date ({', '.join(stale)}). Run: python tools/codegen/generate.py")
            return 1
        print(f"Generated code matches {source.name}.")
        return 0
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(files)} files, {len(snapshot['sections'])} sections, to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
