"""A stateful stand-in for NOMAD's data routes, shared by the Data guide examples.

It serves three silicon projects, each built from a fixture folder:

* ``UP1`` "Si PBE relaxation" (unpublished): ``fixtures/si_vasp``, entry ``E_relax``
* ``UPW`` "Si electronic structure" (published): ``fixtures/si_workflow``, entries
  ``E_dos`` (a DOS calculation) and ``E_workflow`` (a workflow linking both projects)
* ``UPL`` "Si wafer samples" (published): ``fixtures/si_eln``, entry ``E_sample``
  (ELN data with a custom schema)

Each ``archive_<entry_id>.json`` in a folder is one entry's archive. New uploads get
``UP2``, ``UP3``, …
"""

import copy
import io
import json
import re
import shutil
import zipfile
from pathlib import Path
from urllib.parse import unquote

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api.uploads import _operations as upload_ops

FIXTURES = Path(__file__).parent / "fixtures"
SI = FIXTURES / "si_vasp"
PROJECTS = {"UP1": ("Si PBE relaxation", SI, False),
            "UPW": ("Si electronic structure", FIXTURES / "si_workflow", True),
            "UPL": ("Si wafer samples", FIXTURES / "si_eln", True)}
ARCHIVES = {path.stem.removeprefix("archive_"): json.loads(path.read_text(encoding="utf-8"))
            for _, folder, _ in PROJECTS.values() for path in sorted(folder.glob("archive_*.json"))}
ARCHIVE = ARCHIVES["E_relax"]
USERS = {uid: {"user_id": uid, "username": name.split()[0].lower(), "name": name}
         for uid, name in (("alice-id", "Alice Example"), ("bob-id", "Bob Example"), ("carol-id", "Carol Example"))}
CREATED = {"UP1": "2026-11-18T09:00:00+00:00", "UPW": "2026-11-19T09:00:00+00:00",
           "UPL": "2026-11-20T09:00:00+00:00"}
PACKAGE = json.loads((FIXTURES / "lab_schema_package.json").read_text(encoding="utf-8"))
INFO = json.loads((FIXTURES / "deployment" / "info.json").read_text(encoding="utf-8"))
# Central's /schemas replies for a few built-in classes (shortened real documents).
SCHEMAS = {path.stem: json.loads(path.read_text(encoding="utf-8"))
           for path in sorted((Path(__file__).parents[2] / "unit" / "fixtures" / "jsonschema").glob("*.json"))}

# A lab's Oasis with its own plugin (hu_lab): one project, served by a second fake deployment.
OASIS = FIXTURES / "hu_oasis"
OASIS_ENDPOINT = "https://nomad.example.org/nomad-oasis/api/v1"
OASIS_PROJECTS = {"UPX": ("XPS of wafer W-03", OASIS / "project", False)}
OASIS_CREATED = {"UPX": "2026-11-27T09:00:00+00:00"}
OASIS_INFO = json.loads((OASIS / "info.json").read_text(encoding="utf-8"))
OASIS_SCHEMAS = {
    path.stem: json.loads(path.read_text(encoding="utf-8"))
    for path in sorted((OASIS / "schemas").glob("*.json"))
}


@pytest.fixture
def client(nomad_data):
    """Authenticated client shared by concise data-guide examples."""
    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential("example-pat")) as value:
        yield value


def _archives(projects):
    return {path.stem.removeprefix("archive_"): json.loads(path.read_text(encoding="utf-8"))
            for _, folder, _ in projects.values() for path in sorted(folder.glob("archive_*.json"))}


def _select(data, required):
    """Apply a simplified NOMAD ``required`` selection to archive data."""
    if required == "*" or not isinstance(data, dict):
        return data
    picked = {}
    for key, sub in required.items():
        if key in data:
            value = data[key]
            picked[key] = [_select(item, sub) for item in value] if isinstance(value, list) else _select(value, sub)
    return picked


def _get(data, dotted):
    """Values at a dotted path; lists along the way are flattened, as NOMAD's search index does."""
    values = [data]
    for part in dotted.split("."):
        found = []
        for value in values:
            value = value.get(part) if isinstance(value, dict) else None
            found.extend(value if isinstance(value, list) else [] if value is None else [value])
        values = found
    return values


def _matches(entry, query):
    """A subset of NOMAD's search: values, lists, any/all/none, ranges, and and/or/not."""
    for key, wanted in (query or {}).items():
        if key == "and":
            if not all(_matches(entry, q) for q in wanted):
                return False
            continue
        if key == "or":
            if not any(_matches(entry, q) for q in wanted):
                return False
            continue
        if key == "not":
            if _matches(entry, wanted):
                return False
            continue
        values = _field_values(entry, key)
        if isinstance(wanted, dict):
            checks = {"all": lambda w: set(w) <= set(values), "any": lambda w: bool(set(w) & set(values)),
                      "none": lambda w: not set(w) & set(values),
                      "gt": lambda w: any(v > w for v in values), "gte": lambda w: any(v >= w for v in values),
                      "lt": lambda w: any(v < w for v in values), "lte": lambda w: any(v <= w for v in values)}
            if not all(checks[op](w) for op, w in wanted.items()):
                return False
        elif isinstance(wanted, list):
            if not set(wanted) <= set(values):
                return False
        elif wanted not in values:
            return False
    return True


def _plugin_names(name, schemas):
    """A plugin class and all the definitions it extends, from its JSON Schema (as NOMAD indexes them)."""
    from nomad_python_api.data._metainfo import section_class

    found, todo = set(), [name]
    while todo:
        current = todo.pop()
        if current in found:
            continue
        found.add(current)
        cls = section_class(current)
        if cls is not None:
            found |= {k._m_definition.qualified_name for k in cls.__mro__ if "_m_definition" in vars(k)}
            continue
        spec = schemas.get(current) or next((d["$defs"][current] for d in schemas.values()
                                             if current in d.get("$defs", {})), {})
        todo += [base["$ref"].rsplit("/", 1)[-1].split("@")[0] for base in spec.get("allOf", [])]
    return found


def _definition_id(qualified):
    """A stable stand-in for NOMAD's definition hash."""
    import hashlib

    return hashlib.sha1(qualified.encode("utf-8")).hexdigest()


def _section_defs(archive, schemas=None, custom=None):
    """NOMAD indexes every definition an archive uses, with its base definitions.

    ``custom`` is ``entry_id:<schema entry>.<Section>`` for data typed by a project's schema
    file — how NOMAD names such classes (checked on Central).
    """
    from nomad_python_api.data._metainfo import section_class

    names, direct = set(), set()
    for key in ("data", "workflow2"):
        m_def = (archive.get(key) or {}).get("m_def")
        if schemas and isinstance(m_def, str) and section_class(m_def) is None and (
                m_def in schemas or any(m_def in d.get("$defs", {}) for d in schemas.values())):
            names |= _plugin_names(m_def, schemas)
            direct.add(m_def)
            continue
        cls = section_class(m_def) if isinstance(m_def, str) else None
        if cls is None and key == "data" and archive.get("data"):
            cls = section_class("nomad.datamodel.data.EntryData")   # custom schemas extend EntryData
        if cls is not None:
            names |= {
                k.m_def.qualified_name()
                for k in cls.__mro__
                if "m_def" in vars(k) and getattr(k.m_def, "qualified_name", None)
            }
            direct.add(cls.m_def.qualified_name())
    if archive.get("run"):
        names.add("runschema.run.Run")
        direct.add("runschema.run.Run")
    if custom:
        names.add(custom)
        direct.add(custom)
    return [{"definition_qualified_name": name, "definition_id": _definition_id(name), "used_directly": name in direct}
            for name in sorted(names)]


def _field_values(entry, key):
    """Indexed values of a search key; datasets are stored as IDs on the entry."""
    if "#" in key:                                  # a plugin quantity: data.<path>#<class>
        return [next(v for k, v in sq.items() if k.endswith("_value"))
                for sq in entry.get("search_quantities") or [] if sq["id"] == key]
    return list(entry.get("datasets") or []) if key == "datasets.dataset_id" else _get(entry, key)


_REF = re.compile(r"^(?:\.\./upload|\.\./uploads/(?P<u>[\w-]+)|/uploads/(?P<a>[\w-]+))"
                  r"/archive/(?:mainfile/(?P<m>[^#]+)|(?P<e>[\w-]+))#(?P<p>.*)$")


def _strings(value, path):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _strings(item, f"{path}/{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _strings(item, f"{path}/{index}")


_YAML_TYPES = {"str": ("python", "str"), "int": ("python", "int"), "bool": ("python", "bool"),
               "float": ("python", "float"), "np.float64": ("numpy", "float64"), "np.int64": ("numpy", "int64"),
               "Datetime": ("custom", "nomad.metainfo.data_type.Datetime")}


def _processed_definitions(definitions):
    """NOMAD's processing turns a YAML schema into its JSON form: lists with names, typed ``type`` objects."""
    def quantity(name, spec):
        kind = spec.get("type")
        if isinstance(kind, dict):
            typed = kind
        elif kind in _YAML_TYPES:
            typed = dict(zip(("type_kind", "type_data"), _YAML_TYPES[kind]))
        else:
            typed = {"type_kind": "reference", "type_data": kind}
        out = {"name": name, "type": typed}
        out.update({k: spec[k] for k in ("unit", "shape", "description") if k in spec})
        return out

    sections = []
    for section in definitions.get("section_definitions", []):
        out = {k: v for k, v in section.items() if k not in ("quantities", "sub_sections")}
        quantities = section.get("quantities") or {}
        out["quantities"] = [quantity(n, q) for n, q in quantities.items()] if isinstance(quantities, dict) \
            else quantities
        subs = section.get("sub_sections") or {}
        if subs:
            out["sub_sections"] = [{"name": n, "sub_section": sub.get("section") or sub.get("sub_section"),
                                    "repeats": bool(sub.get("repeats"))} for n, sub in subs.items()] \
                if isinstance(subs, dict) else subs
        sections.append(out)
    return {**definitions, "section_definitions": sections}


_DTYPES = {"float": "float", "int": "int", "str": "string", "bool": "boolean", "enum": "enum",
           "datetime": "timestamp"}


def _definitions_broken(definitions):
    """Like NOMAD's definition validation, for the fake: a section whose base cannot be resolved."""
    from nomad_python_api.data._metainfo import section_class

    for section in (definitions or {}).get("section_definitions") or []:
        for base in section.get("base_sections") or []:
            if isinstance(base, str) and "." in base and not base.startswith(("#", "../", "/")) \
                    and section_class(base) is None:
                return True
    return False


def _plugin_spec(name, schemas):
    """The JSON Schema of a plugin class (one without a generated class) the deployment serves, or None."""
    from nomad_python_api.data._metainfo import section_class

    if section_class(name) is not None:
        return None
    return schemas.get(name) or next((d["$defs"][name] for d in schemas.values() if name in d.get("$defs", {})), None)


def _dynamic_quantities(root, schemas):
    """The plugin quantities NOMAD indexes for data of class ``root``: (name, path, dtype, unit, description)."""
    found = []

    def walk(name, prefix, seen):
        spec = _plugin_spec(name, schemas)
        if spec is None or name in seen:
            return
        bases = [b["$ref"].rsplit("/", 1)[-1].split("@")[0] for b in spec.get("allOf", [])]
        for base in bases:
            walk(base, prefix, seen | {name})
        for member, prop in (spec.get("properties") or {}).items():
            ref = prop.get("$ref") or (prop.get("items") or {}).get("$ref")
            if ref:
                walk(ref.rsplit("/", 1)[-1].split("@")[0], f"{prefix}.{member}", seen | {name})
                continue
            nomad_type = str(prop.get("nomad_type", "")).lower()
            kind = next((v for k, v in (("datetime", "datetime"), ("enum", "enum"), ("bool", "bool"), ("int", "int"),
                                        ("float", "float"), ("str", "str")) if k in nomad_type), "str")
            found.append((f"{prefix}.{member}#{root}", f"{prefix}.{member}", _DTYPES[kind], prop.get("unit"),
                          prop.get("description")))

    walk(root, "data", frozenset())
    return found


def _structure_file(atoms, fmt, wrap_mode):
    """A small CIF, extended XYZ, or PDB file of a system, lengths in ångström, as GET /systems builds."""
    import math

    cell = [[x * 1e10 for x in row] for row in atoms["lattice_vectors"]]
    positions = [[x * 1e10 for x in row] for row in atoms["positions"]]
    labels = atoms["labels"]
    det = (cell[0][0] * (cell[1][1] * cell[2][2] - cell[1][2] * cell[2][1])
           - cell[0][1] * (cell[1][0] * cell[2][2] - cell[1][2] * cell[2][0])
           + cell[0][2] * (cell[1][0] * cell[2][1] - cell[1][1] * cell[2][0]))
    inverse = [[(cell[(j + 1) % 3][(i + 1) % 3] * cell[(j + 2) % 3][(i + 2) % 3]
                 - cell[(j + 1) % 3][(i + 2) % 3] * cell[(j + 2) % 3][(i + 1) % 3]) / det for j in range(3)]
               for i in range(3)]
    fractional = [[sum(p[k] * inverse[k][i] for k in range(3)) for i in range(3)] for p in positions]
    if wrap_mode == "wrap":
        fractional = [[f % 1.0 for f in row] for row in fractional]
        positions = [[sum(f[k] * cell[k][i] for k in range(3)) for i in range(3)] for f in fractional]
    lengths = [math.sqrt(sum(x * x for x in v)) for v in cell]
    angle = lambda a, b: math.degrees(math.acos(sum(x * y for x, y in zip(cell[a], cell[b])) / lengths[a] / lengths[b]))
    angles = [angle(1, 2), angle(0, 2), angle(0, 1)]
    if fmt == "xyz":
        lattice = " ".join(f"{x:.6f}" for row in cell for x in row)
        lines = [str(len(labels)), f'Lattice="{lattice}" Properties=species:S:1:pos:R:3 pbc="T T T"']
        lines += [f"{label} {x:.8f} {y:.8f} {z:.8f}" for label, (x, y, z) in zip(labels, positions)]
    elif fmt == "pdb":
        lines = ["CRYST1" + "".join(f"{v:9.3f}" for v in lengths) + "".join(f"{v:7.2f}" for v in angles) + " P 1"]
        lines += [f"ATOM  {i:5d} {label:>4} MOL     1    {x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00          {label:>2}"
                  for i, (label, (x, y, z)) in enumerate(zip(labels, positions), start=1)]
    else:
        formula = "".join(f"{label}{labels.count(label)}" for label in dict.fromkeys(labels))
        lines = [f"data_{formula}"]
        lines += [f"_cell_length_{n}       {v:.5f}" for n, v in zip("abc", lengths)]
        lines += [f"_cell_angle_{n}    {v:.5f}" for n, v in zip(("alpha", "beta", "gamma"), angles)]
        lines += ["", "_symmetry_space_group_name_H-M    'P 1'", "", "loop_", "  _atom_site_label",
                  "  _atom_site_type_symbol", "  _atom_site_fract_x", "  _atom_site_fract_y", "  _atom_site_fract_z"]
        lines += [f"  {label}{i} {label} {f[0]:.5f} {f[1]:.5f} {f[2]:.5f}"
                  for i, (label, f) in enumerate(zip(labels, fractional), start=1)]
    return ("\n".join(lines) + "\n").encode()


def _with_upload_id(value, upload_id):
    """Data as Central serves it after processing: ``../upload/<id>/raw/...`` m_defs, each with ``m_def_id``."""
    if isinstance(value, list):
        return [_with_upload_id(item, upload_id) for item in value]
    if not isinstance(value, dict):
        return value
    out = {key: _with_upload_id(item, upload_id) for key, item in value.items()}
    m_def = out.get("m_def")
    if isinstance(m_def, str) and m_def.startswith("../upload/raw/"):
        out["m_def"] = f"../upload/{upload_id}/raw/" + m_def.removeprefix("../upload/raw/")
    if isinstance(out.get("m_def"), str) and "/raw/" in out["m_def"]:
        out.setdefault("m_def_id", _definition_id(out["m_def"]))   # Central adds the deployment's definition ID
    return out


def _sort_key(value):
    return (value is None, value)


class FakeNomad:
    def __init__(self, server: Path, *, projects=None, created=None, info=None, schemas=None):
        self.server = server
        projects = PROJECTS if projects is None else projects
        self.created = CREATED if created is None else created
        self.info = INFO if info is None else info
        self.schemas = SCHEMAS if schemas is None else schemas
        self.missing_plugins: set[str] = set()      # plugins the deployment does not run
        self.plugin_fields: dict[str, set[str]] = {}  # the deployment's fields of a class, when they differ
        self.plugin_properties: dict[str, dict] = {}  # the deployment's JSON Schema of single fields
        self.schemas_status: int | None = None        # /schemas answers this status (403, 500, ...)
        self.schemas_unreachable = False               # /schemas: the connection fails
        archives = ARCHIVES if projects is PROJECTS else _archives(projects)
        self.uploads, self.entries = {}, {}
        self.archives = copy.deepcopy(archives)
        for upload_id, (name, _, published) in projects.items():
            self.uploads[upload_id] = self._upload(upload_id, name, status="SUCCESS")
            self.uploads[upload_id]["published"] = published
        for entry_id, archive in archives.items():
            meta = archive["metadata"]
            self.entries[entry_id] = {
                "entry_id": entry_id, "upload_id": meta["upload_id"], "mainfile": meta["mainfile"],
                "parser_name": meta["parser_name"], "entry_type": meta["entry_type"], "comment": None,
                "published": projects[meta["upload_id"]][2], "results": archive.get("results", {}),
                "upload_create_time": self.created[meta["upload_id"]],
                "entry_create_time": self.created[meta["upload_id"]][:11] + f"10:{len(self.entries):02d}:00+00:00",
                "section_defs": _section_defs(archive, self.schemas)}
            self.uploads[meta["upload_id"]]["entries"] += 1
        self._index_references()
        self._index_search_quantities()
        self.polls: dict[str, int] = {}
        self.requests: list[tuple[str, str]] = []
        self.datasets: dict[str, dict] = {}
        self.transfers: list[dict] = []

    @staticmethod
    def _upload(upload_id, name, *, status="PENDING", entries=0):
        return {"upload_id": upload_id, "upload_name": name, "main_author": "alice-id", "coauthors": [],
                "writers": ["alice-id"], "viewers": ["alice-id"], "published": False, "with_embargo": False,
                "embargo_length": 0, "license": "CC BY 4.0", "entries": entries,
                "process_running": status != "SUCCESS", "process_status": status,
                "current_process": "process_upload", "errors": [], "warnings": []}

    # ── helpers ──────────────────────────────────────────────────────────────
    def _new_upload_id(self):
        return f"UP{1 + sum(bool(re.fullmatch(r'UP\d+', key)) for key in self.uploads)}"

    def _snapshot(self, upload_id):
        return httpx.Response(200, json={"upload_id": upload_id, "data": self.uploads[upload_id]})

    def _start(self, upload_id):
        self.uploads[upload_id].update(process_running=True, process_status="PENDING")
        self.polls[upload_id] = 0

    def _visible(self, owner, query=None):
        hits = [e for e in self.entries.values() if owner in ("visible", "user", "staging", "all")
                or (owner in (None, "public", "shared") and e["published"])]
        if owner in ("user", "staging"):
            hits = [e for e in hits if not e["published"]] if owner == "staging" else hits
        return [e for e in hits if _matches(e, query)]

    def _mainfile_entry(self, upload_id, path):
        return next((e for e in self.entries.values()
                     if e["upload_id"] == upload_id and e["mainfile"] == path), None)

    def _store_files(self, request, target):
        boundary = request.headers["Content-Type"].split("boundary=", 1)[1].encode()
        for chunk in request.content.split(b"--" + boundary)[1:-1]:
            head, _, data = chunk.partition(b"\r\n\r\n")
            name = head.split(b'filename="', 1)[1].split(b'"', 1)[0].decode()
            (target / name).write_bytes(data[:-2])

    def _entry_type(self, upload_id, data, definitions=None):
        """The section name of an archive file's data, as NOMAD reports it in ``entry_type``.

        Raises ``ValueError`` like NOMAD's processing fails when ``m_def`` cannot be resolved.
        """
        from nomad_python_api.data._metainfo import section_class

        m_def = data.get("m_def", "")
        if m_def.startswith("#/definitions/"):              # a class defined in the same file
            sections = (definitions or {}).get("section_definitions") or []
            index = m_def.rstrip("/").rsplit("/", 1)[-1]
            if index.isdigit() and int(index) < len(sections):
                return sections[int(index)]["name"]
            raise ValueError(f"could not resolve m_def {m_def!r} in this file's definitions")
        if "/raw/" in m_def:
            path, _, fragment = m_def.split("/raw/", 1)[1].partition("#")
            schema = self._mainfile_entry(upload_id, path)
            sections = self.archives[schema["entry_id"]]["definitions"]["section_definitions"] if schema else []
            index = fragment.rstrip("/").rsplit("/", 1)[-1]
            return sections[int(index)]["name"] if index.isdigit() and int(index) < len(sections) else "EntryData"
        if m_def and section_class(m_def) is None and not (self.schemas and _plugin_spec(m_def, self.schemas)):
            # Like NOMAD: a dotted m_def must name a class installed on the deployment;
            # classes of a project's schema file need a ../upload/raw/...#/definitions/... reference.
            raise ValueError(f"could not resolve m_def {m_def!r}: no installed class has this name")
        return m_def.rsplit(".", 1)[-1] or "EntryData"

    def _installed_schema(self, name):
        """The deployment runs the plugins installed in the test environment (except ``missing_plugins``)."""
        from nomad_python_api.data._metainfo import section_class

        if name.split(".", 1)[0] in self.missing_plugins:
            return None
        cls = section_class(name)
        if cls is None:
            return None
        document = cls.m_def.m_to_json_schema()                  # what NOMAD's /schemas sends
        properties = document.setdefault("properties", {})
        fields = self.plugin_fields.get(name)
        if fields is not None:                                   # the deployment's version has other fields
            for field in set(properties) - set(fields):
                del properties[field]
            for field in set(fields) - set(properties):
                properties[field] = {"description": field, "nomad_type": "str", "type": "string"}
        for field, spec in self.plugin_properties.get(name, {}).items():
            properties[field] = spec                             # ... or other types, units, shapes
        return document

    def _custom_class(self, upload_id, entry_id, document):
        """``entry_id:<schema entry>.<Section>`` for data typed by a schema file (or the file's own definitions)."""
        m_def = (document.get("data") or {}).get("m_def") if isinstance(document.get("data"), dict) else None
        if not isinstance(m_def, str):
            return None
        if m_def.startswith("#/definitions/"):
            sections = (document.get("definitions") or {}).get("section_definitions") or []
            index = m_def.rstrip("/").rsplit("/", 1)[-1]
            return f"entry_id:{entry_id}.{sections[int(index)]['name']}" if index.isdigit() and int(index) < len(sections) else None
        if "/raw/" not in m_def:
            return None
        prefix, _, rest = m_def.partition("/raw/")
        path, _, fragment = rest.partition("#")
        upload = prefix.rsplit("/", 1)[-1] if prefix.startswith("../uploads/") else upload_id
        schema = self._mainfile_entry(upload, path)
        if schema is None:
            return None
        sections = self.archives[schema["entry_id"]].get("definitions", {}).get("section_definitions") or []
        index = fragment.rstrip("/").rsplit("/", 1)[-1]
        if not (index.isdigit() and int(index) < len(sections)):
            return None
        return f"entry_id:{schema['entry_id']}.{sections[int(index)]['name']}"

    def _parse_archive_files(self, upload_id):
        """Processing of *.archive.json/.yaml files: schemas become Schema entries, data becomes data entries."""
        import yaml

        folder = self.server / upload_id
        files = sorted([*folder.rglob("*.archive.json"), *folder.rglob("*.archive.yaml")],
                       key=lambda p: ("definitions" not in p.read_text("utf-8"), p.as_posix()))
        for path in files:
            mainfile = path.relative_to(folder).as_posix()
            existing = self._mainfile_entry(upload_id, mainfile)
            if path.suffix == ".yaml":
                if existing:
                    continue                    # the example projects' YAML entries come processed
                document = yaml.safe_load(path.read_text(encoding="utf-8"))
                if "definitions" in document:
                    document["definitions"] = _processed_definitions(document["definitions"])
            else:
                document = json.loads(path.read_text(encoding="utf-8"))
            entry_id = existing["entry_id"] if existing else f"E_{upload_id}_{path.name.split('.')[0]}"
            status, errors = "SUCCESS", []
            if "definitions" in document and _definitions_broken(document["definitions"]):
                status, errors = "FAILURE", ["Archive contains definitions that have validation errors"]
            if "data" in document:                     # NOMAD types a file with data by its data class
                try:
                    entry_type = self._entry_type(upload_id, document["data"], document.get("definitions"))
                except ValueError as error:
                    entry_type, status, errors = None, "FAILURE", [str(error)]
            else:
                entry_type = "Schema"
            kept = ("data", "definitions") if status == "SUCCESS" else ()
            archive = {"metadata": {"entry_id": entry_id, "upload_id": upload_id, "mainfile": mainfile,
                                    "parser_name": "parsers/archive", "entry_type": entry_type},
                       "results": {"eln": {"sections": [entry_type]}} if entry_type else {},
                       **{k: v for k, v in document.items() if k in kept}}
            if "data" in archive:                      # like Central: processing names this project in references
                archive["data"] = _with_upload_id(archive["data"], upload_id)
            self.archives[entry_id] = archive
            self.entries[entry_id] = {
                "entry_id": entry_id, "upload_id": upload_id, "mainfile": mainfile, "parser_name": "parsers/archive",
                "entry_type": entry_type, "comment": None, "published": self.uploads[upload_id]["published"],
                "process_status": status, "processing_errors": errors,
                "results": archive["results"],
                "upload_create_time": self.created.get(upload_id, "2026-11-27T09:00:00+00:00"),
                "entry_create_time": "2026-11-27T12:00:00+00:00",
                "section_defs": _section_defs(archive, self.schemas, self._custom_class(upload_id, entry_id, document))}

    def _index_search_quantities(self):
        """NOMAD indexes the quantities of plugin data as ``search_quantities`` (``data.<path>#<class>``)."""
        for entry_id, entry in self.entries.items():
            data = self.archives[entry_id].get("data") or {}
            root = data.get("m_def")
            if not isinstance(root, str) or _plugin_spec(root, self.schemas) is None:
                continue
            found = []
            for name, path, dtype, _, _ in _dynamic_quantities(root, self.schemas):
                key = {"float": "float_value", "int": "int_value", "boolean": "bool_value",
                       "timestamp": "datetime_value"}.get(dtype, "str_value")
                for value in _get({"data": data}, path):
                    found.append({"id": name, "path_archive": path, key: value})
            entry["search_quantities"] = found

    def _index_references(self):
        """NOMAD indexes the references each archive makes as ``entry_references``."""
        for entry_id, entry in self.entries.items():
            archive, found = self.archives[entry_id], []
            for top in ("data", "workflow2"):
                for source, text in _strings(archive.get(top), f"/{top}"):
                    match = _REF.match(text)
                    if match is None:
                        continue
                    upload = match["u"] or match["a"] or entry["upload_id"]
                    target = self._mainfile_entry(upload, match["m"]) if match["m"] else self.entries.get(match["e"])
                    if target is None or target["entry_id"] == entry_id:
                        continue
                    found.append({"source_path": source, "target_entry_id": target["entry_id"],
                                  "target_upload_id": upload, "target_path": "/" + match["p"].lstrip("/"),
                                  "target_reference": text})
            entry["entry_references"] = found

    def _parse(self, upload_id):
        """Processing: each new vasprun.xml becomes an entry with the example relaxation's archive."""
        self._parse_archive_files(upload_id)
        self._index_references()
        self._index_search_quantities()
        folder = self.server / upload_id
        for path in sorted(folder.rglob("vasprun.xml")):
            mainfile = path.relative_to(folder).as_posix()
            if self._mainfile_entry(upload_id, mainfile):
                continue
            entry_id = f"E_{upload_id}" + (f"_{len(self.entries)}" if f"E_{upload_id}" in self.entries else "")
            archive = copy.deepcopy(ARCHIVES["E_relax"])
            archive["metadata"].update(entry_id=entry_id, upload_id=upload_id, mainfile=mainfile)
            self.archives[entry_id] = archive
            self.entries[entry_id] = {**self.entries["E_relax"], "entry_id": entry_id, "upload_id": upload_id,
                                      "mainfile": mainfile, "comment": None, "published": False,
                                      "upload_create_time": "2026-11-27T09:00:00+00:00"}

    def _zip(self, files):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            for name, data in files:
                archive.writestr(name, data)
        return httpx.Response(200, content=buffer.getvalue())

    def _archive(self, entry, required):
        return {"entry_id": entry["entry_id"], "upload_id": entry["upload_id"], "parser_name": entry["parser_name"],
                "archive": _select(self.archives[entry["entry_id"]], required)}

    # ── routing ──────────────────────────────────────────────────────────────
    def __call__(self, request: httpx.Request) -> httpx.Response:
        raw = request.url.raw_path.decode().split("/api/v1", 1)[1].split("?", 1)[0]
        path = unquote(raw)
        self.requests.append((request.method, path))
        body = json.loads(request.read() or b"null") if request.headers.get("Content-Type", "").startswith(
            "application/json") else None
        if path.startswith("/entries"):
            return self._entries(request, path, body)
        if path.startswith("/datasets"):
            return self._datasets(request, path, body)
        if path == "/info":
            return httpx.Response(200, json=self.info)
        if path.startswith("/systems/"):
            entry_id = path.removeprefix("/systems/")
            archive = self.archives.get(entry_id)
            params = request.url.params
            node = archive
            try:
                for part in params["path"].strip("/").split("/"):
                    node = node[int(part)] if isinstance(node, list) else node[part]
                atoms = node["atoms"]
            except (KeyError, IndexError, TypeError, ValueError):
                return httpx.Response(404, json={"detail": "The given path does not point to a system."})
            return httpx.Response(200, content=_structure_file(atoms, params.get("format", "cif"),
                                                               params.get("wrap_mode", "original")))
        if path == "/suggestions":
            text = (body.get("input") or "").lower()
            reply = {}
            for spec in body.get("quantities") or []:
                values = {str(v) for e in self.entries.values() for v in _field_values(e, spec["name"])}
                matching = sorted((v for v in values if v.lower().startswith(text)), key=lambda v: (len(v), v))
                reply[spec["name"]] = [{"value": v, "weight": 1.0} for v in matching[:spec.get("size", 5)]]
            return httpx.Response(200, json=reply)
        if path == "/apps/search-quantities":
            static = [
                {"quantity": "entry_type", "description": "The main schema definition.", "dtype": "string",
                 "aggregatable": True},
                {"quantity": "results.material.elements",
                 "description": "Names of the different elements present in the structure.", "dtype": "enum",
                 "aggregatable": True, "repeats": True},
                {"quantity": "results.eln.lab_ids", "description": "The laboratory specific id for any item.",
                 "dtype": "string", "aggregatable": True, "repeats": True},
            ]
            roots = {(self.archives[e].get("data") or {}).get("m_def") for e in self.entries}
            dynamic = [{"quantity": name, "description": text, "dtype": dtype, "unit": unit, "dynamic": True}
                       for root in sorted(r for r in roots if isinstance(r, str) and _plugin_spec(r, self.schemas))
                       for name, _, dtype, unit, text in _dynamic_quantities(root, self.schemas)]
            wanted = body.get("query") or {}
            hits = [q for q in static + dynamic
                    if (not wanted.get("input") or wanted["input"] in q["quantity"])
                    and (wanted.get("aggregatable") is None or q.get("aggregatable", False) == wanted["aggregatable"])]
            return httpx.Response(200, json=hits[:(body.get("pagination") or {}).get("page_size", 10)])
        if path.startswith("/schemas/"):
            if self.schemas_unreachable:
                raise httpx.ConnectError("connection refused", request=request)
            if self.schemas_status is not None:
                return httpx.Response(self.schemas_status, json={"detail": "not available"})
            name = path.removeprefix("/schemas/").split("@", 1)[0]
            if name in self.schemas:
                return httpx.Response(200, json=self.schemas[name])
            served = self._installed_schema(name)
            if served is not None:
                return httpx.Response(200, json=served)
            return httpx.Response(404, json={"detail": f"Schema {name!r} not found."})
        if path.startswith("/metainfo/"):
            # Like Central: /metainfo serves the stored packages it has, not every schema file's IDs.
            if path.rsplit("/", 1)[-1] in PACKAGE.get("snapshot_section_ids", []):
                return httpx.Response(200, json=PACKAGE)
            return httpx.Response(404, json={"detail": "The package does not exist."})
        if path.startswith("/users"):
            user = USERS.get(path.rsplit("/", 1)[-1] if path != "/users/me" else "alice-id")
            return httpx.Response(200, json=user) if user else httpx.Response(404, json={"detail": "not found"})
        if path == "/ownership-transfers" and request.method == "POST":
            self.transfers.append(body)
            return httpx.Response(200, json={
                "transfer_id": f"T{len(self.transfers)}", "resource_type": body["resource_type"],
                "resource_id": body["resource_id"], "resource_name": self.uploads[body["resource_id"]]["upload_name"],
                "source_user_id": "alice-id", "target_user_id": body["target_user"],
                "requested_at": "2026-11-28T10:00:00Z", "updated_at": "2026-11-28T10:00:00Z"})
        return self._uploads(request, path, body)

    def _datasets(self, request, path, body):
        parts = path.strip("/").split("/")
        if path == "/datasets" and request.method == "GET":
            items = list(self.datasets.values())
            return httpx.Response(200, json={"pagination": {"total": len(items)}, "data": items})
        if path == "/datasets":
            dataset_id = f"DS{len(self.datasets) + 1}"
            selected = body.get("entries") or ([e["entry_id"] for e in self._visible("visible", body["query"])]
                                               if body.get("query") else [])
            self.datasets[dataset_id] = {
                "dataset_id": dataset_id, "dataset_name": body["dataset_name"], "user_id": "alice-id",
                "dataset_type": body.get("dataset_type", "owned"), "entries": list(selected),
                "doi": None, "dataset_create_time": "2026-11-27T10:00:00Z"}
            for entry_id in selected:                      # NOMAD records the dataset on each entry
                self.entries[entry_id]["datasets"] = [*(self.entries[entry_id].get("datasets") or []), dataset_id]
            return httpx.Response(200, json={"dataset_id": dataset_id, "data": self.datasets[dataset_id]})
        dataset = self.datasets.get(parts[1])
        if dataset is None:
            return httpx.Response(404)
        if parts[2:] == ["action", "doi"]:
            dataset["doi"] = "10.17172/NOMAD/2026.11.27-1"
        elif request.method == "DELETE":
            if dataset["doi"]:
                return httpx.Response(400, json={"detail": "Datasets with a DOI cannot be deleted."})
            del self.datasets[parts[1]]
        return httpx.Response(200, json={"dataset_id": parts[1], "data": dataset})

    def _uploads(self, request, path, body):
        parts = path.strip("/").split("/")
        if path == "/uploads/bundle":
            upload_id = self._new_upload_id()
            self.uploads[upload_id] = self._upload(upload_id, "Si PBE relaxation (imported)")
            (self.server / upload_id).mkdir(parents=True)
            return self._snapshot(upload_id)
        if path == "/uploads":
            if request.method == "GET":
                items = list(self.uploads.values())
                if request.url.params.get("is_published") == "false":
                    items = [u for u in items if not u["published"]]
                return httpx.Response(200, json={"query": {}, "pagination": {"total": len(items)}, "data": items})
            upload_id = self._new_upload_id()
            self.uploads[upload_id] = self._upload(upload_id, request.url.params.get("upload_name"))
            (self.server / upload_id).mkdir(parents=True)
            if "multipart" in request.headers.get("Content-Type", ""):
                self._store_files(request, self.server / upload_id)
            self.polls[upload_id] = 0
            return self._snapshot(upload_id)
        upload_id, rest = parts[1], parts[2:]
        upload = self.uploads.get(upload_id)
        if upload is None:
            return httpx.Response(404, json={"detail": "The specified upload_id was not found."})
        folder = self.server / upload_id
        if not rest:
            if request.method == "DELETE":
                if upload["published"]:
                    return httpx.Response(400, json={"detail": "Published uploads cannot be deleted."})
                upload.update(process_status="DELETED", process_running=False)
                return self._snapshot(upload_id)
            self.polls[upload_id] = self.polls.get(upload_id, 0) + 1
            if upload["process_running"] and self.polls[upload_id] >= 2:
                self._parse(upload_id)
                upload.update(process_running=False, process_status="SUCCESS",
                              entries=sum(e["upload_id"] == upload_id for e in self.entries.values()))
            return self._snapshot(upload_id)
        if rest == ["bundle"]:
            files = [("bundle_info.json", json.dumps({"upload_id": upload_id, "source": "nomad-lab.eu"}))]
            files += [(f"raw/{p.relative_to(folder).as_posix()}", p.read_bytes())
                      for p in sorted(folder.rglob("*")) if p.is_file()]
            return self._zip(files)
        if rest == ["entries"]:
            data = [{"entry_id": e["entry_id"], "upload_id": upload_id, "mainfile": e["mainfile"],
                     "parser_name": e["parser_name"], "process_status": "SUCCESS", "process_running": False,
                     "errors": [], "warnings": []} for e in self.entries.values() if e["upload_id"] == upload_id]
            return httpx.Response(200, json={"pagination": {"total": len(data)}, "processing_successful": len(data),
                                             "processing_failed": 0, "data": data})
        if rest[:1] == ["entries"]:
            entry = self.entries[rest[1]]
            return httpx.Response(200, json={"entry_id": entry["entry_id"], "data": {
                "entry_id": entry["entry_id"], "upload_id": upload_id, "mainfile": entry["mainfile"],
                "parser_name": entry["parser_name"], "process_status": "SUCCESS", "process_running": False}})
        if rest == ["edit"]:
            if not body.get("verify_only"):
                for key, value in body.get("metadata", {}).items():
                    if isinstance(value, dict) and "add" in value:
                        upload[key] = upload.get(key, []) + value["add"]
                    elif isinstance(value, dict) and "remove" in value:
                        upload[key] = [v for v in upload.get(key, []) if v not in value["remove"]]
                    else:
                        upload[key] = value
            return self._snapshot(upload_id)
        if rest[:1] == ["action"]:
            action = rest[1]
            if action == "process":
                self._start(upload_id)
            elif action == "stop-processing":
                upload.update(process_running=False, process_status="FAILURE",
                              last_status_message="Process stopped by the user")
            elif action == "publish":
                months = int(request.url.params.get("embargo_length", upload["embargo_length"]))
                upload.update(published=True, embargo_length=months, with_embargo=months > 0)
                for entry in self.entries.values():
                    entry["published"] = entry["upload_id"] == upload_id or entry["published"]
            elif action == "lift-embargo":
                upload.update(with_embargo=False, embargo_length=0)
            return self._snapshot(upload_id)
        if rest[0] == "rawdir":
            target = folder.joinpath(*rest[1:])
            if not target.exists():
                return httpx.Response(404)
            relative = "/".join(rest[1:])

            def info(child, child_path):
                entry = self._mainfile_entry(upload_id, child_path)
                return {"entry_id": entry["entry_id"], "parser_name": entry["parser_name"]} if entry else {}

            if target.is_file():
                return httpx.Response(200, json={"path": relative, "access": "unpublished", "file_metadata": {
                    "name": target.name, "size": target.stat().st_size, **info(target, relative)}})
            children = sorted(target.iterdir(), key=lambda child: child.name)
            content = []
            for c in children:
                child_path = f"{relative}/{c.name}" if relative else c.name
                content.append({"name": c.name, "is_file": c.is_file(),
                                "size": c.stat().st_size if c.is_file() else None,
                                "entry_id": None, "parser_name": None, **info(c, child_path)})
            return httpx.Response(200, json={"path": relative, "access": "unpublished",
                                             "directory_metadata": {"name": target.name, "content": content}})
        if rest == ["raw"] and request.method == "GET":
            return self._zip((str(p.relative_to(folder)).replace("\\", "/"), p.read_bytes())
                             for p in sorted(folder.rglob("*")) if p.is_file())
        if rest[0] == "raw" and request.method == "GET":
            target = folder.joinpath(*rest[1:])
            if not target.exists():
                return httpx.Response(404)
            if target.is_dir():
                return self._zip((str(p.relative_to(folder)).replace("\\", "/"), p.read_bytes())
                                 for p in sorted(target.rglob("*")) if p.is_file())
            data = target.read_bytes()
            offset = int(request.url.params.get("offset", 0))
            length = int(request.url.params.get("length", -1))
            return httpx.Response(200, content=data[offset:] if length < 0 else data[offset:offset + length])
        if rest[0] == "raw" and request.method == "PUT":
            target = folder.joinpath(*rest[1:])
            target.mkdir(parents=True, exist_ok=True)
            self._store_files(request, target)
            if request.url.params.get("trigger_processing") != "false":
                self._start(upload_id)
            return self._snapshot(upload_id)
        if rest[0] == "raw" and request.method == "DELETE":
            target = folder.joinpath(*rest[1:])
            shutil.rmtree(target) if target.is_dir() else target.unlink()
            if request.url.params.get("trigger_processing") != "false":
                self._start(upload_id)
            return self._snapshot(upload_id)
        if rest[0] == "raw-create-dir":
            folder.joinpath(*rest[1:]).mkdir(parents=True)
            return self._snapshot(upload_id)
        return httpx.Response(404)

    def _entry_files(self, entry):
        folder = self.server / entry["upload_id"] / Path(entry["mainfile"]).parent
        prefix = Path(entry["mainfile"]).parent.as_posix()
        files = sorted((p for p in folder.iterdir() if p.is_file()), key=lambda p: p.name)
        return [(f"{prefix}/{p.name}" if prefix != "." else p.name, p) for p in files]

    def _entries(self, request, path, body):
        body = body or {}
        owner = body.get("owner")
        query = body.get("query")
        if path == "/entries/query":
            hits = self._visible(owner, query)
            pagination = body.get("pagination") or {}
            if pagination.get("order_by"):
                hits = sorted(hits, key=lambda e: _sort_key((_get(e, pagination["order_by"]) or [None])[0]),
                              reverse=pagination.get("order") == "desc")
            aggregations = None
            if body.get("aggregations"):
                aggregations = {}
                for name, spec in body["aggregations"].items():
                    counts = {}
                    for e in hits:
                        for value in set(_field_values(e, spec["terms"]["quantity"])):
                            if spec["terms"].get("include") and spec["terms"]["include"] not in str(value):
                                continue                     # NOMAD: values must contain the include text
                            counts[value] = counts.get(value, 0) + 1
                    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0])))[:spec["terms"].get("size", 10)]
                    aggregations[name] = {"terms": {"data": [{"value": k, "count": v} for k, v in ranked]}}
            include = (body.get("required") or {}).get("include")
            size = pagination.get("page_size")
            data = [{k: v for k, v in e.items() if not include or k in include or k.split(".")[0] in
                     {i.split(".")[0] for i in include}} for e in hits]
            return httpx.Response(200, json={"owner": owner or "public", "pagination": {"total": len(data)},
                                             "data": data[:size] if size is not None else data,
                                             "aggregations": aggregations})
        if path == "/entries/archive/query":
            hits = self._visible(owner, query)
            return httpx.Response(200, json={"pagination": {"total": len(hits)},
                                             "data": [self._archive(e, body["required"]) for e in hits]})
        if path == "/entries/archive/download/query":
            return self._zip((f"{e['entry_id']}.json", json.dumps(self.archives[e["entry_id"]]))
                             for e in self._visible(owner, query))
        if path == "/entries/edit":
            explicit = body.get("entries")
            changes = explicit or {
                e["entry_id"]: body["metadata"] for e in self._visible("visible", query)
            }
            if not body.get("verify_only"):
                for entry_id, actions in changes.items():
                    for key, value in actions.items():
                        if isinstance(value, dict) and "add" in value:
                            self.entries[entry_id][key] = self.entries[entry_id].get(key) or []
                            self.entries[entry_id][key] += value["add"]
                            if key == "datasets":
                                for dataset_id in value["add"]:
                                    self.datasets[dataset_id]["entries"].append(entry_id)
                        elif isinstance(value, dict) and "remove" in value:
                            self.entries[entry_id][key] = [v for v in self.entries[entry_id].get(key) or []
                                                           if v not in value["remove"]]
                            if key == "datasets":
                                for dataset_id in value["remove"]:
                                    self.datasets[dataset_id]["entries"].remove(entry_id)
                        else:
                            self.entries[entry_id][key] = value
            return httpx.Response(200, json=body)
        if path == "/entries/rawdir/query":
            data = [{"entry_id": e["entry_id"], "upload_id": e["upload_id"], "mainfile": e["mainfile"],
                     "files": [{"path": name, "size": p.stat().st_size} for name, p in self._entry_files(e)]}
                    for e in self._visible(owner, query)]
            return httpx.Response(200, json={"owner": owner or "public", "pagination": {"total": len(data)},
                                             "data": data})
        if path == "/entries/raw/query":
            return self._zip((f"{e['upload_id']}/{e['mainfile']}", (self.server / e["upload_id"] / e["mainfile"])
                              .read_bytes()) for e in self._visible(owner, query))
        parts = path.strip("/").split("/")
        entry = self.entries.get(parts[1])
        if entry is None:
            return httpx.Response(404)
        rest = parts[2:]
        folder = self.server / entry["upload_id"] / Path(entry["mainfile"]).parent
        if not rest:
            return httpx.Response(200, json={"entry_id": entry["entry_id"], "data": entry})
        if rest == ["archive", "query"]:
            return httpx.Response(200, json={"entry_id": entry["entry_id"],
                                             "data": self._archive(entry, body["required"])})
        if rest == ["archive", "download"]:
            return httpx.Response(200, content=json.dumps(self.archives[entry["entry_id"]], indent=1).encode())
        if rest == ["rawdir"]:
            files = sorted(self._entry_files(entry), key=lambda item: item[0] != entry["mainfile"])
            return httpx.Response(200, json={"entry_id": entry["entry_id"], "data": {
                "entry_id": entry["entry_id"], "upload_id": entry["upload_id"], "mainfile": entry["mainfile"],
                "files": [{"path": name, "size": p.stat().st_size} for name, p in files]}})
        if rest == ["raw"]:
            return self._zip((name, p.read_bytes()) for name, p in self._entry_files(entry))
        if rest[0] == "raw":
            data = folder.joinpath(*rest[1:]).read_bytes()
            offset = int(request.url.params.get("offset", 0))
            length = int(request.url.params.get("length", -1))
            return httpx.Response(200, content=data[offset:] if length < 0 else data[offset:offset + length])
        return httpx.Response(404)


@pytest.fixture
def nomad_data(nomad_http, monkeypatch, tmp_path):
    """Run an example in a fresh working folder against the fake NOMAD."""
    server, work = tmp_path / "server", tmp_path / "work"
    for upload_id, (_, folder, _) in PROJECTS.items():
        shutil.copytree(folder, server / upload_id, ignore=shutil.ignore_patterns("archive_*.json"))
    shutil.copytree(SI / "relax", work / "relax")
    (work / "notes.md").write_text("# Relaxation notes\n")
    with zipfile.ZipFile(work / "unsafe.zip", "w") as archive:
        archive.writestr("../outside.txt", "x")
    monkeypatch.chdir(work)
    monkeypatch.setenv("NOMAD_PAT", "example-pat")
    monkeypatch.setenv("NOMAD_ADMIN_PAT", "example-admin-pat")
    monkeypatch.setattr(upload_ops.time, "sleep", lambda seconds: None)
    fake = FakeNomad(server)
    nomad_http.respond = fake
    return fake


@pytest.fixture
def oasis_data(nomad_http, monkeypatch, tmp_path):
    """Run an example against a fake Oasis with the lab plugin ``hu_lab`` installed."""
    server, work = tmp_path / "server", tmp_path / "work"
    for upload_id, (_, folder, _) in OASIS_PROJECTS.items():
        shutil.copytree(folder, server / upload_id, ignore=shutil.ignore_patterns("archive_*.json"))
    work.mkdir()
    monkeypatch.chdir(work)
    monkeypatch.setenv("NOMAD_OASIS_PAT", "example-oasis-pat")
    monkeypatch.setattr(upload_ops.time, "sleep", lambda seconds: None)
    fake = FakeNomad(server, projects=OASIS_PROJECTS, created=OASIS_CREATED, info=OASIS_INFO,
                     schemas=OASIS_SCHEMAS)
    nomad_http.respond = fake
    return fake
