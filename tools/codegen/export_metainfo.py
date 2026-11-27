"""Export NOMAD's section definitions to a JSON snapshot (run once per NOMAD release).

This script needs NOMAD itself, so run it in a separate environment, never in the
SDK's own one. The pinned inputs are listed in ``tools/codegen/README.md``::

    uv venv --python 3.12 .codegen-venv
    uv pip install --python .codegen-venv -r tools/codegen/requirements.txt
    .codegen-venv/Scripts/python -I tools/codegen/export_metainfo.py tools/codegen/snapshot/metainfo-2.0.1.json.gz

It imports every ``nomad.datamodel`` module and the installed schema plugins, walks
all section definitions (including inner ones), and records for each: its base
sections, the quantities and subsections it adds, units, types, shapes, allowed values,
and the names NOMAD uses for it in ``m_def``. ``generate.py`` turns the snapshot into
the SDK's typed classes without needing NOMAD.
"""

from __future__ import annotations

import gzip
import importlib
import importlib.metadata
import json
import pkgutil
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

MODULES = {  # package prefix → generated module of the SDK; the longest prefix wins
    "nomad.metainfo": "metainfo",
    "nomad.datamodel": "datamodel",
    "nomad.datamodel.data": "data",
    "nomad.datamodel.results": "results",
    "nomad.datamodel.metainfo": "metainfo_common",
    "nomad.datamodel.metainfo.basesections.v1": "basesections",
    "nomad.datamodel.metainfo.basesections.v2": "basesections_v2",
    "nomad.datamodel.metainfo.eln": "eln",
    "nomad.datamodel.metainfo.workflow": "workflow",
    "nomad.datamodel.metainfo.simulation": "simulation_legacy",
    "runschema": "runschema",
    "simulationworkflowschema": "simulationworkflowschema",
    "nomad_simulations": "nomad_simulations",
}
DISTRIBUTIONS = ("nomad-lab", "nomad-schema-plugin-run", "nomad-schema-plugin-simulation-workflow",
                 "nomad-simulations")


def load_everything() -> None:
    from nomad.config import config

    config.load_plugins()
    for root in ("nomad.datamodel", "runschema", "simulationworkflowschema", "nomad_simulations"):
        package = importlib.import_module(root)
        modules = [root, *(info.name for info in pkgutil.walk_packages(package.__path__, root + "."))]
        for name in modules:
            try:
                importlib.import_module(name)
            except Exception as error:  # noqa: BLE001  optional modules may need extras
                print(f"skipped {name}: {type(error).__name__}", file=sys.stderr)
        print(f"imported {len(modules)} modules of {root}", file=sys.stderr)


def type_of(quantity) -> dict:
    from nomad.metainfo import MEnum, Reference

    t = quantity.type
    name = type(t).__name__ if not isinstance(t, type) else t.__name__
    if isinstance(t, MEnum):
        return {"type": "enum", "values": sorted(str(v) for v in t)}
    if isinstance(t, Reference):
        return {"type": "reference"}
    low = name.lower().lstrip("m_")
    for key, kind in (("datetime", "datetime"), ("bool", "bool"), ("int", "int"), ("float", "float"),
                      ("json", "json"), ("dict", "json"), ("str", "str"), ("url", "str"), ("bytes", "str")):
        if key in low:
            return {"type": kind}
    text = str(t).lower()
    for key, kind in (("float", "float"), ("int", "int"), ("str", "str"), ("bool", "bool")):
        if key in text:
            return {"type": kind}
    return {"type": "other"}


def first_paragraph(text: str | None) -> str:
    if not text:
        return ""
    para = " ".join(text.strip().split("\n\n", 1)[0].split())
    return para if len(para) <= 240 else para[:237].rsplit(" ", 1)[0] + "…"


def export() -> dict:
    from nomad.metainfo import Package, Section

    load_everything()
    definitions: dict[str, Section] = {}

    def collect(section) -> None:
        name = section.qualified_name()
        if name in definitions:
            return
        definitions[name] = section
        for inner in section.inner_section_definitions:
            collect(inner)
        for base in section.base_sections:
            collect(base)
        for sub in section.all_sub_sections.values():
            collect(sub.sub_section.m_resolved())

    for package in list(Package.registry.values()):
        for section in package.section_definitions:
            collect(section)
    # Not every plugin registers all its classes in a package; take every section class
    # defined in the imported modules as well.
    from nomad.metainfo import MSection

    prefixes = tuple(MODULES)
    for module_name, module in sorted(sys.modules.items()):
        if module is None or not module_name.startswith(prefixes):
            continue
        for obj in list(vars(module).values()):
            if isinstance(obj, type) and issubclass(obj, MSection) and obj.__module__ == module_name:
                definition = getattr(obj, "m_def", None)
                if isinstance(definition, Section):
                    collect(definition)

    sections = {}
    for name, section in sorted(definitions.items()):
        inherited_q = {q for base in section.base_sections for q in base.all_quantities}
        inherited_s = {s for base in section.base_sections for s in base.all_sub_sections}
        quantities = {}
        for qname, q in section.all_quantities.items():
            if qname in inherited_q and q.m_parent is not section:
                continue
            spec = type_of(q)
            if q.unit is not None:
                spec["unit"] = str(q.unit)
            if q.shape:
                spec["shape"] = [s if isinstance(s, int) else str(s) for s in q.shape]
            if q.description:
                spec["description"] = first_paragraph(q.description)
            quantities[qname] = spec
        sub_sections = {
            sname: {"section": s.sub_section.m_resolved().qualified_name(), "repeats": bool(s.repeats)}
            for sname, s in section.all_sub_sections.items()
            if not (sname in inherited_s and s.m_parent is not section)
        }
        cls = section.section_cls
        aliases = sorted({f"{cls.__module__}.{cls.__name__}"} - {name}) if cls is not None else []
        sections[name] = {
            "name": section.name,
            "bases": [b.qualified_name() for b in section.base_sections],
            "description": first_paragraph(section.description),
            "quantities": quantities,
            "sub_sections": sub_sections,
            "aliases": aliases,
        }
    # Archives often name plugin definitions by top-level package and class only
    # (for example "simulationworkflowschema.GeometryOptimization"); add those when unique.
    short: dict[str, list[str]] = {}
    for name, spec in sections.items():
        short.setdefault(f"{name.split('.', 1)[0]}.{spec['name']}", []).append(name)
    for alias, owners in short.items():
        if len(owners) == 1 and alias not in sections:
            sections[owners[0]]["aliases"] = sorted({*sections[owners[0]]["aliases"], alias})
    versions = {d: importlib.metadata.version(d) for d in DISTRIBUTIONS}
    return {"nomad_version": versions["nomad-lab"], "distributions": versions, "modules": MODULES,
            "root": "nomad.datamodel.datamodel.EntryArchive", "sections": sections}


def main(argv: list[str]) -> int:
    target = Path(argv[1])
    snapshot = export()
    target.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(snapshot, indent=0, sort_keys=True, ensure_ascii=False).encode("utf-8")
    target.write_bytes(gzip.compress(data, mtime=0))
    print(f"{len(snapshot['sections'])} sections from {snapshot['distributions']} -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
