"""NOMAD's REST API: the client openapi-python-client generates from nomad-lab's spec.

``client.rest.<group>.<name>(...)`` calls a route through the client's request pipeline. See
``rest/generated/README.md`` for what is generated, ``rest/overrides.py`` for hand-written route
policy, and ``rest/transport.py`` for how generated calls reach the pipeline.

Names load on first use, so importing ``rest.generated`` does not import NOMAD's server models.
"""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .client import RestClient, RestGroup, RestOperation, call, parsed
    from .models import Pagination, empty_if_none, nomad_model, record
    from .routes import operation

_HOMES = {
    "RestClient": "client", "RestGroup": "client", "RestOperation": "client", "call": "client", "parsed": "client",
    "Pagination": "models", "empty_if_none": "models", "nomad_model": "models", "record": "models",
    "operation": "routes",
}


def __getattr__(name: str) -> Any:
    if name not in _HOMES:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(importlib.import_module(f"{__name__}.{_HOMES[name]}"), name)
    globals()[name] = value
    return value


__all__ = sorted(_HOMES)
