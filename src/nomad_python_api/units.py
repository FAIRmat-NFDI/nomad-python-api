"""Physical units for NOMAD quantities.

NOMAD stores every quantity in SI units and keeps the unit in the schema, not in
the data. :class:`Quantity` joins a stored number with its schema unit and
converts it on request. Units come from `pint <https://pint.readthedocs.io>`_,
the library NOMAD itself uses.

Examples::

    from nomad_python_api import units as u
    energy = u.Quantity(-1.7304e-18, u.joule)
    energy.eV                        # -10.80   (unit attribute, energy units only)
    energy.to(u.meV)                 # Quantity in another energy unit
    force.to(u.eV / u.angstrom)      # compound units are unit objects too
    threshold = 0.5 * u.eV           # pint quantity, usable in queries
"""

from __future__ import annotations

from difflib import get_close_matches
from typing import Any

import pint

registry = pint.UnitRegistry()
_RESERVED = {"magnitude", "unit", "dimensionality", "to"}
# Common prefixed or domain units offered for completion next to pint's compatible units.
_COMMON = (
    "eV meV keV hartree rydberg J kJ kcal "
    "angstrom nm pm um mm cm m bohr "
    "fs ps ns us ms s min hour "
    "K degC degF "
    "Pa kPa MPa GPa bar kbar "
    "N nN "
    "mg g kg amu dalton "
    "deg rad "
    "Hz THz "
    "C e "
)
_COMPLETIONS: dict[str, list[str]] = {}


def _completions(target: pint.Unit) -> list[str]:
    key = str(target.dimensionality)
    if key not in _COMPLETIONS:
        names: set[str] = set()
        try:
            for item in registry.get_compatible_units(target):
                names.update((str(item), f"{item:~}"))
        except (pint.UndefinedUnitError, ValueError, KeyError):
            pass
        for name in _COMMON.split():
            try:
                if registry.Unit(name).dimensionality == target.dimensionality:
                    names.add(name)
            except (pint.UndefinedUnitError, ValueError, AttributeError, TypeError):
                continue
        _COMPLETIONS[key] = sorted(name for name in names if name.isidentifier())
    return _COMPLETIONS[key]


def unit(value: str | pint.Unit) -> pint.Unit:
    """Return a pint unit for a unit object or a unit expression such as ``"eV / angstrom"``."""
    if isinstance(value, pint.Unit):
        return value
    if isinstance(value, pint.Quantity) and value.magnitude == 1:     # 1 / u.eV, u.eV / u.angstrom
        return value.units
    if not isinstance(value, str):
        raise TypeError("Use a unit such as u.eV or a unit expression string.")
    try:
        return registry.parse_units(value)
    except (pint.UndefinedUnitError, ValueError, AttributeError, TypeError):
        raise ValueError(f"Unknown unit {value!r}.") from None


def __getattr__(name: str) -> pint.Unit:
    """Return a unit by attribute, e.g. ``units.eV`` or ``units.angstrom``."""
    if name.startswith("_"):
        raise AttributeError(name)
    try:
        return registry.Unit(name)
    except (pint.UndefinedUnitError, ValueError, AttributeError, TypeError):
        close = get_close_matches(name, dir(registry), n=3)
        hint = f" Did you mean {', '.join(close)}?" if close else ""
        raise AttributeError(f"Unknown unit {name!r}.{hint}") from None


def _convert(value: Any, source: pint.Unit, target: pint.Unit) -> Any:
    if isinstance(value, (list, tuple)):
        return [_convert(item, source, target) for item in value]
    return registry.Quantity(value, source).to(target).magnitude


class Quantity:
    """A stored value together with its unit from the schema.

    Read the value in another unit with a unit attribute (``q.eV``) or
    :meth:`to`. Only units of the same dimension are offered and accepted.
    """

    __slots__ = ("_magnitude", "_unit")

    def __init__(self, magnitude: Any, unit_: str | pint.Unit) -> None:
        self._magnitude = magnitude
        self._unit = unit(unit_)

    @classmethod
    def from_pint(cls, value: pint.Quantity) -> Quantity:
        return cls(value.magnitude, value.units)

    @property
    def magnitude(self) -> Any:
        """The number (or nested list or array) in this quantity's own unit."""
        return self._magnitude

    @property
    def unit(self) -> pint.Unit:
        return self._unit

    @property
    def dimensionality(self) -> Any:
        return self._unit.dimensionality

    def to(self, target: str | pint.Unit) -> Quantity:
        """Return the same quantity expressed in ``target``."""
        target_unit = unit(target)
        if target_unit.dimensionality != self._unit.dimensionality:
            raise pint.DimensionalityError(self._unit, target_unit)
        return Quantity(_convert(self._magnitude, self._unit, target_unit), target_unit)

    def as_pint(self) -> pint.Quantity:
        return registry.Quantity(self._magnitude, self._unit)

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_") or name in _RESERVED:
            raise AttributeError(name)
        try:
            target = registry.Unit(name)
        except (pint.UndefinedUnitError, ValueError, AttributeError, TypeError):
            raise AttributeError(f"{name!r} is not a unit.") from None
        if target.dimensionality != self._unit.dimensionality:
            raise AttributeError(
                f"{self._unit:~} cannot be expressed in {name}; it measures {self._unit.dimensionality}."
            )
        return _convert(self._magnitude, self._unit, target)

    def __dir__(self) -> list[str]:
        return sorted(set(_completions(self._unit)) | _RESERVED | {"as_pint", "from_pint"})

    def __float__(self) -> float:
        return float(self._magnitude)

    def _other(self, other: object) -> pint.Quantity:
        if isinstance(other, Quantity):
            return other.as_pint()
        if isinstance(other, pint.Quantity):
            return other
        raise TypeError("Compare or combine with a quantity that has a unit, e.g. 0.5 * u.eV.")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, (Quantity, pint.Quantity)):
            return NotImplemented
        return bool(self.as_pint() == self._other(other))

    def __lt__(self, other: object) -> bool:
        return bool(self.as_pint() < self._other(other))

    def __le__(self, other: object) -> bool:
        return bool(self.as_pint() <= self._other(other))

    def __gt__(self, other: object) -> bool:
        return bool(self.as_pint() > self._other(other))

    def __ge__(self, other: object) -> bool:
        return bool(self.as_pint() >= self._other(other))

    def __add__(self, other: object) -> Quantity:
        return Quantity.from_pint(self.as_pint() + self._other(other))

    def __sub__(self, other: object) -> Quantity:
        return Quantity.from_pint(self.as_pint() - self._other(other))

    def __mul__(self, other: object) -> Quantity:
        return Quantity.from_pint(self.as_pint() * (self._other(other) if not isinstance(other, (int, float)) else other))

    __rmul__ = __mul__

    def __truediv__(self, other: object) -> Quantity:
        return Quantity.from_pint(self.as_pint() / (self._other(other) if not isinstance(other, (int, float)) else other))

    __hash__ = None  # type: ignore[assignment]

    def __len__(self) -> int:
        """The number of values of an array quantity, such as the points of a spectrum."""
        if not hasattr(self._magnitude, "__len__"):
            raise TypeError(f"{self!r} is a single value; it has no length.")
        return len(self._magnitude)

    def __getitem__(self, index: Any) -> Quantity:
        """One value or a slice of an array quantity, with the same unit."""
        if not hasattr(self._magnitude, "__getitem__"):
            raise TypeError(f"{self!r} is a single value; it cannot be indexed.")
        return Quantity(self._magnitude[index], self._unit)

    def __iter__(self) -> Any:
        return (self[i] for i in range(len(self)))

    def __repr__(self) -> str:
        return f"<Quantity {self._magnitude!r} {self._unit:~}>"
