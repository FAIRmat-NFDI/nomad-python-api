"""Executable simulation examples using native schema classes."""

from nomad_python_api import units as u
from nomad_python_api.data import Entry, StructureFormat, WrapMode


def test_program_energy_and_structure(client, capsys):
    # --8<-- [start:simulation_read]
    entry = Entry("E_relax", client=client)
    run = entry.run[0]
    calculation = run.calculation[-1]

    print(run.program.name)
    print(calculation.energy.total.value.to(u.eV))
    print(client.data.resolve(calculation.system_ref).atoms.labels)
    # --8<-- [end:simulation_read]

    output = capsys.readouterr().out
    assert "VASP" in output and "electron_volt" in output


def test_download_structure_via_operation(client, tmp_path):
    # --8<-- [start:simulation_download]
    entry = Entry("E_relax", client=client)
    system_path = client.data.context(entry.run[0].system[-1]).path

    xyz = client.entries.get_system(entry, path=system_path, format=StructureFormat.XYZ)
    saved = client.entries.download_system(
        entry,
        path=system_path,
        format=StructureFormat.CIF,
        wrap_mode=WrapMode.WRAP,
        destination=tmp_path / "relaxed.cif",
    )
    # --8<-- [end:simulation_download]

    assert xyz and saved.exists()
