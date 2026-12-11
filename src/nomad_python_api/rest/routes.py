"""NOMAD's routes as the SDK sees them: ``generated/routes.json`` plus ``overrides``.

``operation("datasets.get_dataset")`` is the pipeline ``Operation`` for a route: method, path,
success status, and the scopes NOMAD declares. Keys are ``"<group>.<name>"``.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any

from .._core.http import Operation, OperationInfo
from .._scopes import Scope
from . import overrides

_TABLE = Path(__file__).with_name("generated") / "routes.json"


@cache
def table() -> dict[str, Any]:
    """The generated route table (read once; no NOMAD import)."""
    data: dict[str, Any] = json.loads(_TABLE.read_text(encoding="utf-8"))
    return data


@cache
def routes() -> dict[str, dict[str, Any]]:
    """Every route by ``"<group>.<name>"``."""
    return {f"{r['group']}.{r['name']}": r for r in table()["routes"]}


@cache
def operation(key: str, name: str | None = None, description: str | None = None,
              extra_scopes: frozenset[Scope] = frozenset()) -> Operation:
    """The pipeline ``Operation`` for a route: method, path, status and scopes from NOMAD.

    ``name`` and ``description`` label it for the SDK feature that uses it (``"datasets.get"``);
    ``extra_scopes`` are scopes the SDK asks for beyond NOMAD's declaration.
    """
    route = routes()[key]
    scopes = frozenset(Scope(s) for s in route["scopes"] or ()) | extra_scopes
    files = frozenset(route.get("file_path_params", ())) | overrides.FILE_PATH_PARAMS.get(key, frozenset())
    info = OperationInfo(name or key, description or route["summary"], scopes)
    return Operation(info, route["method"], route["path"],
                     success_status=route["status"], retryable=True if key in overrides.RETRY_SAFE else None,
                     file_path_parameters=files)


__all__ = ["operation", "routes", "table"]
