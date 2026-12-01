from typing import assert_type

from runschema.calculation import Calculation

from nomad_python_api.data import Entry


def inspect_calculation(entry: Entry) -> None:
    calculation = entry.data_as_model(Calculation)
    assert_type(calculation, Calculation)
    assert_type(calculation.n_scf_iterations, int | None)
