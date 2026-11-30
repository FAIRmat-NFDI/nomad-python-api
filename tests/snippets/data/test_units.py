"""Executable examples for NOMAD's native Pint registry."""

import numpy as np
import pint
import pytest


def test_read_stored_values_in_any_unit(capsys):
    # --8<-- [start:units_read]
    from nomad_python_api import units as u

    energy = u.Quantity(-1.7304e-18, u.joule)
    print(energy)
    print(round(energy.to(u.eV).magnitude, 3))
    # --8<-- [end:units_read]

    assert capsys.readouterr().out.splitlines() == ["-1.7304e-18 joule", "-10.8"]


def test_units_in_comparisons_and_conversions():
    # --8<-- [start:units_compare]
    from nomad_python_api import units as u

    energy = u.Quantity(-1.7304e-18, u.joule)
    lattice = u.Quantity([[0.0, 2.715e-10, 2.715e-10]], u.meter)

    assert energy < -10 * u.eV
    assert np.allclose(lattice.to(u.angstrom).magnitude, [[0.0, 2.715, 2.715]])
    # --8<-- [end:units_compare]


def test_incompatible_units_raise_pint_error():
    # --8<-- [start:units_errors]
    from nomad_python_api import units as u

    with pytest.raises(pint.DimensionalityError):
        u.Quantity(1, u.joule).to(u.angstrom)
    # --8<-- [end:units_errors]
