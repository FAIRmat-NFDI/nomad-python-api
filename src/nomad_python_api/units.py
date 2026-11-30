"""NOMAD's native Pint registry and quantity type.

This module belongs to the optional ``data`` extra. Values created by NOMAD's
Metainfo therefore use the same registry as query values created through this
module; no cross-registry conversion or SDK quantity wrapper is involved.
"""

from __future__ import annotations

from difflib import get_close_matches
from typing import Any

import pint
from nomad.units import ureg as registry

# These are the concrete classes bound to NOMAD's registry. Using Pint's global
# application-registry classes here would create quantities that cannot interact
# with values deserialized by Metainfo.
Quantity = registry.Quantity
Unit = registry.Unit


def unit(value: str | pint.Unit | pint.Quantity) -> pint.Unit:
    """Return a unit from NOMAD's registry."""
    if isinstance(value, pint.Unit):
        return value
    if isinstance(value, pint.Quantity) and value.magnitude == 1:
        return value.units
    if not isinstance(value, str):
        raise TypeError("Use a unit object or a unit expression string.")
    try:
        return registry.parse_units(value)
    except (pint.UndefinedUnitError, ValueError, AttributeError, TypeError):
        raise ValueError(f"Unknown unit {value!r}.") from None


def __getattr__(name: str) -> Any:
    """Return a NOMAD unit by attribute, for example ``units.eV``."""
    if name.startswith("_"):
        raise AttributeError(name)
    try:
        return registry.Unit(name)
    except (pint.UndefinedUnitError, ValueError, AttributeError, TypeError):
        close = get_close_matches(name, dir(registry), n=3)
        hint = f" Did you mean {', '.join(close)}?" if close else ""
        raise AttributeError(f"Unknown unit {name!r}.{hint}") from None


__all__ = ["Quantity", "Unit", "registry", "unit"]
