"""CI-tested examples for the Units and quantities guide."""

import pytest

pytestmark = pytest.mark.snippet


def test_read_stored_values_in_any_unit(capsys):
    # --8<-- [start:units_read]
    from nomad_python_api import units as u

    # NOMAD stores this energy in joules; the unit comes from the schema.
    energy = u.Quantity(-1.7304e-18, u.joule)

    print(energy)                          # the stored value with its unit
    print(round(energy.eV, 3))             # read it in electronvolts
    print(round(energy.hartree, 4))        # or in hartree
    print(energy.magnitude)                # the stored SI number
    # --8<-- [end:units_read]

    assert capsys.readouterr().out.splitlines() == [
        "<Quantity -1.7304e-18 J>", "-10.8", "-0.3969", "-1.7304e-18",
    ]


def test_units_in_comparisons_and_conversions(capsys):
    # --8<-- [start:units_compare]
    from nomad_python_api import units as u

    energy = u.Quantity(-1.7304e-18, u.joule)
    lattice = u.Quantity([[0.0, 2.715e-10, 2.715e-10]], u.meter)
    anneal = u.Quantity(723.0, u.kelvin)

    print(energy < -10 * u.eV)                              # compare across units
    print(lattice.angstrom)                                 # nested lists convert element by element
    print(round(anneal.degC, 2))                            # offset units such as °C work too
    print(energy.to(u.meV).magnitude > -10900)              # .to() keeps a Quantity
    # --8<-- [end:units_compare]

    out = capsys.readouterr().out.splitlines()
    assert out[0] == "True" and out[1].startswith("[[0.0, 2.715") and out[2] == "449.85" and out[3] == "True"


def test_unit_errors_explain_the_dimension(capsys):
    # --8<-- [start:units_errors]
    from nomad_python_api import units as u

    energy = u.Quantity(-1.7304e-18, u.joule)
    try:
        energy.angstrom                    # a length unit on an energy
    except AttributeError as error:
        print(error)
    # --8<-- [end:units_errors]

    assert "cannot be expressed in angstrom" in capsys.readouterr().out
