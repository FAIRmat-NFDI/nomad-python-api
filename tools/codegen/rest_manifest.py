"""Generate the SDK's REST manifest and typing stub from NOMAD's own FastAPI routes.

Run with an environment that has the pinned nomad-lab installed (the project's ``.venv``):

    python tools/codegen/rest_manifest.py            # write src/nomad_python_api/rest/_generated/
    python tools/codegen/rest_manifest.py --check    # exit 1 if the committed files are stale

Nothing here runs at SDK runtime. The SDK reads the committed ``manifest.json`` and imports
NOMAD's model classes lazily by the references recorded in it.
"""

from __future__ import annotations

import argparse
import enum
import importlib.metadata
import inspect
import json
import re
import sys
import types
import typing
from collections.abc import Iterator
from pathlib import Path

from fastapi import params as fastapi_params
from fastapi.dependencies.models import Dependant
from fastapi.dependencies.utils import get_flat_dependant
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel
from starlette.responses import JSONResponse as StarletteJSON

OUT = Path(__file__).resolve().parents[2] / "src" / "nomad_python_api" / "rest" / "_generated"
_BUILTINS = {str: "str", int: "int", float: "float", bool: "bool", bytes: "bytes", type(None): "None"}


# --- where a class can be imported from -----------------------------------------------------

def reference(cls: type, *homes: str) -> str | None:
    """``module:attr`` from which ``cls`` itself can be imported, or ``None``.

    Some NOMAD models are built at runtime (``nomad.metainfo.pydantic_extension``); those are
    found under the name a router module binds them to.
    """
    module = sys.modules.get(cls.__module__)
    if module is not None and getattr(module, cls.__qualname__, None) is cls:
        return f"{cls.__module__}:{cls.__qualname__}"
    for name in (*homes, *sorted(m for m in sys.modules if m.startswith("nomad.app."))):
        for attr, value in vars(sys.modules.get(name) or types.SimpleNamespace()).items():
            if value is cls:
                return f"{name}:{attr}"
    return None


def type_tree(tp: object, *homes: str) -> object:
    """A JSON description of a Python type that the SDK can rebuild at runtime."""
    origin, args = typing.get_origin(tp), typing.get_args(tp)
    if tp in _BUILTINS:
        return _BUILTINS[tp]
    if tp is typing.Any or tp is object:
        return "Any"
    if origin is typing.Annotated:
        return type_tree(args[0], *homes)
    if origin in (typing.Union, types.UnionType):
        return {"union": [type_tree(a, *homes) for a in args]}
    if origin is typing.Literal:
        return {"literal": [a.value if isinstance(a, enum.Enum) else a for a in args]}
    if origin in (list, set, frozenset, tuple, typing.Sequence, dict, typing.Mapping) or (
            origin is not None and getattr(origin, "__module__", "") == "collections.abc"):
        name = {set: "set", frozenset: "set", dict: "dict", typing.Mapping: "dict"}.get(origin, "list")
        if getattr(origin, "__name__", "") in ("Mapping", "MutableMapping"):
            name = "dict"
        parts = [a for a in args if a is not Ellipsis]
        return {name: [type_tree(a, *homes) for a in parts]}
    if isinstance(tp, type) and (issubclass(tp, (BaseModel, enum.Enum))):
        ref = reference(tp, *homes)
        return {"model": ref} if ref else ("str" if issubclass(tp, str) else "Any")
    if isinstance(tp, type) and tp.__module__ == "datetime":
        return tp.__name__                       # datetime, date: sent as ISO text
    return "Any"


# --- one route -------------------------------------------------------------------------------

def _dependencies(dependant: Dependant) -> Iterator[Dependant]:
    for dependency in dependant.dependencies:
        yield dependency
        yield from _dependencies(dependency)


def _security(route: APIRoute) -> tuple[list[str] | None, bool]:
    """Scopes and login requirement, read from NOMAD's ``get_current_user([...], allow_anonymous=…)``."""
    for dependency in _dependencies(route.dependant):
        call = dependency.call
        if call is not None and getattr(call, "__name__", "") == "current_user":
            values = inspect.getclosurevars(call).nonlocals
            scopes = sorted(str(getattr(s, "value", s)) for s in values.get("required_scopes", ()))
            return scopes, not values.get("allow_anonymous", True)
    return None, False


def _parameter(field: object, home: str) -> dict[str, object]:
    info = field.field_info                                         # type: ignore[attr-defined]
    record: dict[str, object] = {"name": field.name, "type": type_tree(info.annotation, home)}  # type: ignore[attr-defined]
    if field.alias != field.name:                                  # type: ignore[attr-defined]
        record["alias"] = field.alias                              # type: ignore[attr-defined]
    if info.is_required():
        record["required"] = True
    elif isinstance(info.default, (str, int, float, bool)) and not isinstance(info.default, enum.Enum):
        record["default"] = info.default
    return record


def _body(flat: Dependant, home: str) -> dict[str, object] | None:
    fields = flat.body_params
    if not fields:
        return None
    if any(isinstance(f.field_info, (fastapi_params.File, fastapi_params.Form)) for f in fields):
        return {"kind": "multipart", "fields": [
            {**_parameter(f, home), "file": isinstance(f.field_info, fastapi_params.File)} for f in fields]}
    if len(fields) == 1 and not getattr(fields[0].field_info, "embed", False):
        return {"kind": "json", "type": type_tree(fields[0].field_info.annotation, home),
                **({"required": True} if fields[0].field_info.is_required() else {})}
    return {"kind": "json-fields", "fields": [_parameter(f, home) for f in fields]}


def _response(route: APIRoute, home: str) -> dict[str, object]:
    model = route.response_model
    if model is None:
        documented = (route.responses or {}).get(200) or (route.responses or {}).get("200") or {}
        model = documented.get("model") if isinstance(documented, dict) else None
    if model is not None:
        return {"kind": "model", "type": type_tree(model, home)}
    json_like = issubclass(route.response_class, (JSONResponse, StarletteJSON)) or "JSON" in route.response_class.__name__
    return {"kind": "json" if json_like else "binary"}


def route_record(route: APIRoute, method: str) -> dict[str, object]:
    home = route.endpoint.__module__
    group = home.split(".routers.", 1)[1].split(".", 1)[0] if ".routers." in home else "default"
    flat = get_flat_dependant(route.dependant)
    file_params = re.findall(r"\{(\w+):path\}", route.path)
    scopes, login = _security(route)
    doc = inspect.getdoc(route.endpoint) or ""
    record: dict[str, object] = {
        "group": group, "name": route.name, "method": method,
        "path": re.sub(r"\{(\w+):path\}", r"{\1}", route.path),
        "summary": route.summary or (doc.splitlines()[0] if doc else ""),
        "status": route.status_code or 200,
        "scopes": scopes, "login": login,
        "path_params": [_parameter(f, home) for f in flat.path_params],
        "query_params": [_parameter(f, home) for f in flat.query_params],
        "body": _body(flat, home),
        "response": _response(route, home),
    }
    if file_params:
        record["file_path_params"] = file_params
    return record


def _disambiguate(routes: list[dict[str, object]]) -> None:
    """NOMAD binds some functions to two paths (``/uploads/bundle`` and ``/uploads/import``).

    The route whose last literal path segment already appears in the function name keeps the
    name; the others get that segment appended (``post_upload_bundle_import``).
    """
    by_key: dict[str, list[dict[str, object]]] = {}
    for r in routes:
        by_key.setdefault(f"{r['group']}.{r['name']}", []).append(r)
    for same in (v for v in by_key.values() if len(v) > 1):
        for r in same:
            segment = [p for p in str(r["path"]).split("/") if p and not p.startswith("{")][-1]
            if segment.replace("-", "_") not in str(r["name"]):
                r["name"] = f"{r['name']}_{segment.replace('-', '_')}"
    keys = [f"{r['group']}.{r['name']}" for r in routes]
    clashes = sorted({k for k in keys if keys.count(k) > 1})
    if clashes:
        raise SystemExit(f"Route names are not unique within their group: {clashes}")


def build_manifest() -> dict[str, object]:
    from nomad.app.v1.main import app

    routes = []
    for route in app.routes:
        if isinstance(route, APIRoute) and route.include_in_schema:
            methods = sorted(route.methods - {"HEAD", "OPTIONS"})
            routes += [route_record(route, m) for m in methods]
    _disambiguate(routes)
    version = importlib.metadata.version("nomad-lab")
    return {"nomad": version, "routes": sorted(routes, key=lambda r: (r["group"], r["name"]))}


# --- typing stub -----------------------------------------------------------------------------

class _Stub:
    def __init__(self) -> None:
        self.imports: dict[str, str] = {}

    def model(self, ref: str) -> str:
        """The class's own name, prefixed with its module only when two classes share a name."""
        if ref not in self.imports:
            module, attr = ref.split(":")
            taken = set(self.imports.values())
            alias = attr if attr not in taken else f"{module.rsplit('.', 1)[-1].title().replace('_', '')}{attr}"
            self.imports[ref] = alias
        return self.imports[ref]

    def optional(self, tree: object) -> str:
        hint = self.render(tree)
        return hint if hint == "Any" or hint.endswith("| None") else f"{hint} | None"

    def render(self, tree: object) -> str:
        if isinstance(tree, str):
            return {"Any": "Any", "datetime": "datetime", "date": "date"}.get(tree, tree)
        assert isinstance(tree, dict)
        (kind, value), = tree.items()
        if kind == "model":
            return self.model(value)
        if kind == "union":
            return " | ".join(dict.fromkeys(self.render(v) for v in value))
        if kind == "literal":
            return f"Literal[{', '.join(repr(v) for v in value)}]"
        inner = ", ".join(self.render(v) for v in value) or "Any"
        return {"list": f"Sequence[{inner}]", "set": f"Sequence[{inner}]", "dict": f"Mapping[{inner}]"}[kind]

    def method(self, route: dict[str, object]) -> str:
        args = ["self"]
        for p in route["path_params"]:                                       # type: ignore[union-attr]
            args.append(f"{p['name']}: str")
        args += ["/", "*"]
        optional = []
        for p in route["query_params"]:                                      # type: ignore[union-attr]
            hint = self.render(p["type"])
            optional.append(f"{p['name']}: {hint}" if p.get("required") else f"{p['name']}: {self.optional(p['type'])} = ...")
        body = route["body"]
        if isinstance(body, dict):
            if body["kind"] == "json":
                hint = f"{self.render(body['type'])} | Mapping[str, Any]"
                optional.append(f"body: {hint}" if body.get("required") else f"body: {hint} | None = ...")
            elif body["kind"] == "json-fields":
                optional += [f"{p['name']}: {self.optional(p['type'])} = ..." for p in body["fields"]]
            else:
                optional += ["files: UploadFiles | None = ...", "content: Iterable[bytes] | None = ..."]
        response = route["response"]
        if response["kind"] == "binary":                                    # type: ignore[index]
            optional.append("sink: Callable[[bytes], object]")
            returns = "int"
        else:
            optional += ["max_response_bytes: int | None = ..."]
            returns = self.render(response["type"]) if response["kind"] == "model" else "Any"  # type: ignore[index]
        optional += ["validate: bool = ...", "overall_timeout: float | None = ..."]
        args += sorted(optional, key=lambda a: "=" in a)                    # required keywords first
        if args[-1] == "*":
            args.pop()
        summary = str(route["summary"]).replace('"""', "'")
        return (f"    def {route['name']}({', '.join(args)}) -> {returns}:\n"
                f'        """``{route["method"]} {route["path"]}``: {summary}"""\n')


def _class_name(group: str) -> str:
    return "".join(part.title() for part in group.split("_")) + "Api"


def build_stub(manifest: dict[str, object]) -> str:
    stub = _Stub()
    groups: dict[str, list[str]] = {}
    for route in manifest["routes"]:                                         # type: ignore[union-attr]
        groups.setdefault(route["group"], []).append(stub.method(route))
    body = []
    for group, methods in groups.items():
        body.append(f"class {_class_name(group)}(RestGroup):\n" + "".join(methods))
    body.append("class RestApi(RestClient):\n" + "".join(
        f"    {group}: {_class_name(group)}\n" for group in groups))
    imports = "".join(f"from {ref.split(':')[0]} import {ref.split(':')[1]} as {alias}\n"
                      for ref, alias in sorted(stub.imports.items(), key=lambda i: i[1]))
    return (f"# GENERATED from nomad-lab {manifest['nomad']} by tools/codegen/rest_manifest.py. DO NOT EDIT.\n"
            "from collections.abc import Callable, Iterable, Mapping, Sequence\n"
            "from datetime import date, datetime\n"
            "from typing import Any, Literal\n\n"
            "from ..._core._pipeline import UploadFiles\n"
            "from ..client import RestClient, RestGroup\n"
            + imports + "\n\n" + "\n\n".join(body))


README = """# Generated: do not edit

Every file in this folder is written by `tools/codegen/rest_manifest.py` from the routes of the
pinned nomad-lab ({version}). Edits here are lost on the next regeneration, and the drift test
(`tests/unit/test_rest_layer.py`) fails while the files differ from what the generator writes.

| File | What it is |
| --- | --- |
| `manifest.json` | One record per NOMAD route: group, name, method, path, parameters, body, response, scopes |
| `api.pyi` | Static types for `client.rest` (NOMAD's own model classes) |
| `api.py` | Runtime alias of the dynamic client that `api.pyi` describes |

Customize somewhere else:

- route policy the routes do not declare (retry-safe POSTs, size caps, typed errors):
  `nomad_python_api/rest/overrides.py`;
- behaviour (paging, waiting, objects): the feature modules (`uploads.py`, `datasets.py`, ...)
  and `nomad_python_api/data/`.

Regenerate after changing the nomad-lab pin:

```
python tools/codegen/rest_manifest.py          # write
python tools/codegen/rest_manifest.py --check  # verify
```
"""


def render_all() -> dict[str, str]:
    manifest = build_manifest()
    return {
        "README.md": README.format(version=manifest["nomad"]),
        "manifest.json": json.dumps(manifest, indent=1, sort_keys=True) + "\n",
        "api.pyi": build_stub(manifest),
        "api.py": (f"# GENERATED from nomad-lab {manifest['nomad']} by tools/codegen/rest_manifest.py. DO NOT EDIT.\n"
                   '"""Runtime side of ``api.pyi``: the typed names are the dynamic client."""\n'
                   "from ..client import RestClient as RestApi\n\n__all__ = [\"RestApi\"]\n"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if the committed files are stale")
    args = parser.parse_args()
    files = render_all()
    if args.check:
        stale = [n for n, text in files.items() if not (OUT / n).is_file()
                 or (OUT / n).read_text(encoding="utf-8") != text]
        if stale:
            print(f"Stale generated files: {stale}. Run tools/codegen/rest_manifest.py.")
            return 1
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {', '.join(files)} to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
