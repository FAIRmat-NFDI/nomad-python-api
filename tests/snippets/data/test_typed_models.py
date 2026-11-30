"""Executable examples showing that SDK data is native NOMAD data."""

from nomad.metainfo import MSection


def test_model_package_ownership():
    # --8<-- [start:model_packages]
    from nomad.datamodel import EntryArchive
    from nomad.datamodel.metainfo.eln import ELNSample
    from nomad_simulations.schema_packages.general import Simulation
    from runschema.calculation import Calculation
    from simulationworkflowschema.single_point import SinglePoint

    model_types = (EntryArchive, ELNSample, Calculation, SinglePoint, Simulation)
    assert all(model_type.m_def is not None for model_type in model_types)
    # --8<-- [end:model_packages]


def test_native_archive_classes(client, capsys):
    # --8<-- [start:typed_classes]
    from nomad.datamodel import EntryArchive
    from runschema.run import Run

    entry = client.data.entry("E_relax")
    entry.prefetch("run")

    print(isinstance(entry.archive.native, EntryArchive))
    print(isinstance(entry.run[0], Run))
    print(entry.run[0].m_def.qualified_name())
    # --8<-- [end:typed_classes]

    assert capsys.readouterr().out.splitlines() == ["True", "True", "runschema.run.Run"]


def test_direct_imports_are_exact(client):
    # --8<-- [start:typed_import]
    from runschema.calculation import Calculation

    calculation = client.data.entry("E_relax").run[0].calculation[-1]
    assert type(calculation) is Calculation
    assert calculation.m_def is Calculation.m_def
    # --8<-- [end:typed_import]


def test_native_units_and_definitions(client, capsys):
    # --8<-- [start:typed_definition]
    from nomad_python_api import units as u

    calculation = client.data.entry("E_relax").run[0].calculation[-1]
    energy = calculation.energy.total.value
    definition = type(calculation).m_def

    print(energy.to(u.eV))
    print(definition.all_sub_sections["energy"].sub_section.name)
    print(definition.all_quantities["n_scf_iterations"].type)
    # --8<-- [end:typed_definition]

    output = capsys.readouterr().out
    assert "electron_volt" in output and "Energy" in output


def test_unset_native_values_are_none(client):
    # --8<-- [start:typed_unset]
    run = client.data.entry("E_relax").run[0]
    assert run.time_run is None
    # --8<-- [end:typed_unset]


def test_unknown_schema_is_mapping_or_native(client):
    # --8<-- [start:typed_unknown]
    value = client.data.entry("E_sample").data

    if isinstance(value, MSection):
        print(value.m_def.qualified_name())
    else:
        print(value["sample_id"])
    # --8<-- [end:typed_unknown]

    assert isinstance(value, (MSection, dict))
