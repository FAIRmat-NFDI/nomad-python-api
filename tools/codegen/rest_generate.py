"""Generate the SDK's REST client from NOMAD's own FastAPI app with openapi-python-client.

Run in the project's ``.venv`` with the ``codegen`` group installed (``uv sync --group codegen``):

    python tools/codegen/rest_generate.py            # write src/nomad_python_api/rest/generated/
    python tools/codegen/rest_generate.py --check    # exit 1 if the committed files are stale

Steps, all local (nothing is fetched): take the OpenAPI spec from the installed nomad-lab, name
each operation after NOMAD's route function and tag it with its router group, record the scopes
NOMAD declares in ``Depends(get_current_user([...]))`` (the spec has none), then run
openapi-python-client on the normalised spec.
"""

from __future__ import annotations

import argparse
import filecmp
import importlib.metadata
import inspect
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from fastapi.dependencies.models import Dependant
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from starlette.responses import JSONResponse as StarletteJSON

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "src" / "nomad_python_api" / "rest" / "generated"
CONFIG = HERE / "openapi-client.yaml"
_BODY_KINDS = (("application/json", "json"), ("multipart/form-data", "multipart"),
               ("application/x-www-form-urlencoded", "form"))


# --- what the spec does not say ---------------------------------------------------------------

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


def _binary(route: APIRoute) -> bool:
    if route.response_model is not None or ((route.responses or {}).get(200) or {}).get("model"):
        return False
    cls = route.response_class
    return not (issubclass(cls, (JSONResponse, StarletteJSON)) or "JSON" in cls.__name__)


def _record(route: APIRoute, method: str) -> dict[str, object]:
    home = route.endpoint.__module__
    doc = inspect.getdoc(route.endpoint) or ""
    scopes, login = _security(route)
    record: dict[str, object] = {
        "group": home.split(".routers.", 1)[1].split(".", 1)[0] if ".routers." in home else "default",
        "name": route.name, "method": method, "path": route.path_format,
        "summary": route.summary or (doc.splitlines()[0] if doc else ""),
        "status": route.status_code or 200, "scopes": scopes, "login": login, "binary": _binary(route),
    }
    file_params = re.findall(r"\{(\w+):path\}", route.path)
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
    names = [r["name"] for r in routes]       # operation IDs are global: prefix the group where needed
    for r in routes:
        r["operation_id"] = r["name"] if names.count(r["name"]) == 1 else f"{r['group']}_{r['name']}"


def _unique_titles(spec: dict[str, Any]) -> None:
    """Models are named by title; components whose titles collide are titled by their unique key."""
    schemas = spec.get("components", {}).get("schemas", {})
    titles = [s.get("title", key) for key, s in schemas.items()]
    for key, schema in schemas.items():
        if titles.count(schema.get("title", key)) > 1:
            schema["title"] = "".join(part[:1].upper() + part[1:] for part in re.split(r"[^A-Za-z0-9]+", key))


def _drop_object_defaults(node: object) -> None:
    """Remove object-valued property defaults, which openapi-python-client 0.28 cannot model.

    NOMAD applies them on the server when a client leaves the field out, which generated
    clients do for unset fields, so requests and replies are unchanged.
    """
    if isinstance(node, dict):
        for prop in (node.get("properties") or {}).values():
            if isinstance(prop, dict) and isinstance(prop.get("default"), dict):
                del prop["default"]
        for value in node.values():
            _drop_object_defaults(value)
    elif isinstance(node, list):
        for value in node:
            _drop_object_defaults(value)


def build() -> tuple[dict[str, object], dict[str, object]]:
    """``(spec, routes)``: the normalised OpenAPI spec and the route table the SDK reads."""
    from nomad.app.v1.main import app

    # One schema per model (no Pydantic "-Input"/"-Output" pairs sharing a title).
    spec = get_openapi(title=app.title, version=app.version, openapi_version=app.openapi_version,
                       description=app.description, routes=app.routes, separate_input_output_schemas=False)
    _unique_titles(spec)
    _drop_object_defaults(spec.get("components", {}))
    routes, operations = [], []
    for route in app.routes:
        if isinstance(route, APIRoute) and route.include_in_schema:
            for method in sorted(route.methods - {"HEAD", "OPTIONS"}):
                routes.append(_record(route, method))
                operations.append(spec["paths"][route.path_format][method.lower()])
    _disambiguate(routes)
    for record, operation in zip(routes, operations):
        operation["operationId"], operation["tags"] = record["operation_id"], [record["group"]]
        content = (operation.get("requestBody") or {}).get("content") or {}
        record["body"] = next((kind for media, kind in _BODY_KINDS if media in content), None)
    version = importlib.metadata.version("nomad-lab")
    spec["info"]["version"] = version
    table = {"nomad": version, "routes": sorted(routes, key=lambda r: (str(r["group"]), str(r["name"])))}
    return spec, table


README = """# Generated: do not edit

Every file in this folder is written by `tools/codegen/rest_generate.py` from the pinned
nomad-lab ({version}) with openapi-python-client ({generator}). Edits here are lost on the next
regeneration, and the drift test (`tests/unit/test_rest_layer.py`) fails while the files differ
from what the generator writes.

| Path | What it is |
| --- | --- |
| `api/<group>/<route>.py` | One module per NOMAD route: `sync`, `sync_detailed`, `asyncio`, `asyncio_detailed` |
| `models/` | attrs classes for NOMAD's request and reply schemas |
| `client.py`, `types.py`, `errors.py` | The generated client's support code |
| `openapi.json` | NOMAD's OpenAPI spec, operations named after NOMAD's route functions and tagged by router group |
| `routes.json` | Per route: group, name, method, path, status, NOMAD's declared scopes, login, body kind, binary reply |

Call routes through the SDK so the credential, scope policy, retries, and limits apply:
`client.rest.datasets.get_dataset("DS1")`, or, with static types,
`get_dataset.sync("DS1", client=client.rest.http_client)`.

Customize somewhere else:

- route policy the routes do not declare (retry-safe POSTs, size caps): `nomad_python_api/rest/overrides.py`;
- how calls are sent (credential, scopes, retries, limits): `nomad_python_api/rest/transport.py`;
- behaviour (paging, waiting, objects): the feature modules (`uploads.py`, `datasets.py`, ...)
  and `nomad_python_api/data/`.

Regenerate after changing the nomad-lab or openapi-python-client pin:

```
uv sync --group codegen
python tools/codegen/rest_generate.py          # write
python tools/codegen/rest_generate.py --check  # verify
```
"""


def _dump(value: object) -> str:
    return json.dumps(value, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def render(target: Path) -> list[str]:
    """Write every generated file into ``target`` (replaced); return the generator's output."""
    spec, table = build()
    files = {
        "README.md": README.format(version=table["nomad"], generator=importlib.metadata.version("openapi-python-client")),
        "openapi.json": _dump(spec),
        "routes.json": _dump(table),
    }
    if target.exists():
        shutil.rmtree(target)
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "openapi.json"
        source.write_text(files["openapi.json"], encoding="utf-8", newline="\n")
        output = _generate(source, target)
    for name, text in files.items():
        (target / name).write_text(text, encoding="utf-8", newline="\n")
    return output


def _generate(spec: Path, target: Path) -> list[str]:
    tool = Path(sys.executable).with_name("openapi-python-client" + (".exe" if sys.platform == "win32" else ""))
    result = subprocess.run(
        [str(tool), "generate", "--path", str(spec), "--meta", "none",
         "--config", str(CONFIG), "--output-path", str(target), "--overwrite"],
        capture_output=True, text=True, encoding="utf-8", check=False,
        env={**os.environ, "PATH": f"{tool.parent}{os.pathsep}{os.environ.get('PATH', '')}"})  # post-hook ruff
    output = [line for line in (result.stdout + result.stderr).splitlines() if line.strip()]
    if result.returncode != 0 or any(line.startswith("Warning") for line in output):
        raise SystemExit("openapi-python-client failed or warned:\n" + "\n".join(output))
    return output


def _differences(a: Path, b: Path) -> list[str]:
    cmp = filecmp.dircmp(a, b, ignore=["__pycache__"])
    found = [*cmp.left_only, *cmp.right_only, *cmp.diff_files, *cmp.funny_files]
    for name in cmp.common_dirs:
        found += [f"{name}/{n}" for n in _differences(a / name, b / name)]
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if the committed files are stale")
    parser.add_argument("--verbose", action="store_true", help="print the generator's output")
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            render(Path(tmp) / "generated")
            stale = _differences(OUT, Path(tmp) / "generated")
        if stale:
            print(f"Stale generated files: {sorted(stale)[:20]}. Run tools/codegen/rest_generate.py.")
            return 1
        return 0
    output = render(OUT)
    if args.verbose:
        print("\n".join(output))
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
