"""CI-tested examples for "Simulation data"."""

from pathlib import Path

import pytest

from nomad_python_api import units as u
from nomad_python_api.data import A, Entries, Entry, F

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def setup(nomad_data, capsys):
    # --8<-- [start:sim_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.data import A, Entries, Entry, F
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    relax = Entry("E_relax", client=client)       # VASP geometry optimisation (project UP1)
    dos = Entry("E_dos", client=client)           # VASP density of states (project UPW)
    # --8<-- [end:sim_setup]
    with client:
        yield client, relax, dos
    capsys.readouterr()


def test_program_and_method(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_program]
    run = relax.run[0]
    print(run.program.name, run.program.version)
    xc = run.method[0].dft.xc_functional
    print([f.name for f in xc.exchange], [f.name for f in xc.correlation])
    # --8<-- [end:sim_program]
    assert lines(capsys) == ["VASP 6.4.2", "['GGA_X_PBE'] ['GGA_C_PBE']"]


def test_structure(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_structure]
    atoms = relax.run[0].system[-1].atoms              # the last structure: the relaxed one
    for label, position in zip(atoms.labels, atoms.positions.angstrom):
        print(f"{label:2} {position}")
    print("a1 =", atoms.lattice_vectors.angstrom[0], "Å")
    # --8<-- [end:sim_structure]
    assert lines(capsys) == ["Si [0.0, 0.0, 0.0]", "Si [1.3575, 1.3575, 1.3575]", "a1 = [0.0, 2.715, 2.715] Å"]


def test_structure_compare(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_structure_compare]
    first, last = relax.run[0].system[0].atoms, relax.run[0].system[-1].atoms
    a0, a1 = first.lattice_vectors.angstrom[0][1], last.lattice_vectors.angstrom[0][1]
    print(f"lattice component: {a0:.3f} Å → {a1:.3f} Å ({(a1 - a0) / a0:+.1%})")
    # --8<-- [end:sim_structure_compare]
    assert lines(capsys) == ["lattice component: 2.734 Å → 2.715 Å (-0.7%)"]


def test_energies(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_energies]
    for step in relax.run[0].calculation:
        energy = step.energy.total.value
        largest = max(abs(c) for force in step.forces.total.value.to(u.eV / u.angstrom).magnitude for c in force)
        print(f"{step.m_path():22} E = {energy.eV:.4f} eV   max |F| = {largest:.4f} eV/Å   "
              f"SCF steps = {step.n_scf_iterations}")
    # --8<-- [end:sim_energies]
    assert lines(capsys) == [
        "/run/0/calculation/0   E = -10.7916 eV   max |F| = 0.0500 eV/Å   SCF steps = 18",
        "/run/0/calculation/1   E = -10.8003 eV   max |F| = 0.0010 eV/Å   SCF steps = 7",
    ]


def test_convergence(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_convergence]
    workflow = relax.workflow2
    tolerance = workflow.method.convergence_tolerance_force_maximum.to(u.eV / u.angstrom).magnitude
    print(workflow.m_def)
    print("converged:", workflow.results.is_converged_geometry, "| steps:", workflow.results.optimization_steps)
    print(f"force tolerance: {tolerance:.3f} eV/Å | "
          f"energy change: {workflow.results.final_energy_difference.to(u.meV).magnitude:.2f} meV")
    # --8<-- [end:sim_convergence]
    assert lines(capsys) == ["simulationworkflowschema.GeometryOptimization",
                             "converged: True | steps: 2", "force tolerance: 0.010 eV/Å | energy change: -8.74 meV"]


def test_band_gap(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_band_gap]
    calculation = dos.run[0].calculation[0]
    gap = calculation.band_gap[0]
    print(f"band gap: {gap.value.eV:.2f} eV ({gap.type})")
    print(f"Fermi energy: {calculation.energy.fermi.eV:.2f} eV")
    # --8<-- [end:sim_band_gap]
    assert lines(capsys) == ["band gap: 0.60 eV (indirect)", "Fermi energy: 5.62 eV"]


def test_band_gap_results(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_band_gap_results]
    gap = dos.results.properties.electronic.band_gap[0]  # the same value in NOMAD's summary
    print(f"band gap: {gap.value.eV:.2f} eV ({gap.type})")
    # --8<-- [end:sim_band_gap_results]
    assert lines(capsys) == ["band gap: 0.60 eV (indirect)"]


def test_dos(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_dos]
    curve = dos.run[0].calculation[0].dos_electronic[0]
    energies = curve.energies.eV
    states = curve.total[0].value.to(1 / u.eV).magnitude
    for energy, density in zip(energies, states):
        print(f"{energy:.3f} eV  {density:.3f} states/eV")
    # --8<-- [end:sim_dos]
    assert lines(capsys) == ["4.993 eV  0.176 states/eV", "5.305 eV  0.064 states/eV",
                             "5.617 eV  0.000 states/eV", "5.929 eV  0.000 states/eV",
                             "6.242 eV  0.144 states/eV"]


def test_same_structure(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_same_structure]
    relaxed = relax.run[0].system[-1].atoms.lattice_vectors.angstrom
    used = dos.run[0].system[0].atoms.lattice_vectors.angstrom
    print("DOS used the relaxed cell:", relaxed == used)
    # --8<-- [end:sim_same_structure]
    assert lines(capsys) == ["DOS used the relaxed cell: True"]


def test_many_entries(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_many]
    vasp = Entries(client=client).filter(F.results.method.simulation.program_name == "VASP")
    for entry in vasp.prefetch(A.run.calculation.energy | A.results.method):   # one archive request per page
        energy = entry.run[0].calculation[-1].energy.total.value
        print(f"{entry.id:8} {entry.results.method.workflow_name:22} {energy.eV:.4f} eV")
    # --8<-- [end:sim_many]
    assert lines(capsys) == ["E_relax  GeometryOptimization   -10.8003 eV",
                             "E_dos    SinglePoint            -10.8012 eV"]


# ── structure files ────────────────────────────────────────────────────────────
def test_structure_file(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_structure_file]
    from nomad_python_api.data import StructureFormat

    relaxed = relax.run[0].system[-1]
    cif = relaxed.download(format=StructureFormat.CIF)          # bytes
    print(cif.decode().splitlines()[:4])
    # --8<-- [end:sim_structure_file]
    assert lines(capsys) == [
        "['data_Si2', '_cell_length_a       3.83959', '_cell_length_b       3.83959', '_cell_length_c       3.83959']",
    ]


def test_structure_file_xyz(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_structure_file_xyz]
    from nomad_python_api.data import StructureFormat, WrapMode

    saved = relax.run[0].system[-1].download(format=StructureFormat.XYZ, wrap_mode=WrapMode.WRAP,
                                             destination="si_relaxed.xyz")
    print(saved.name)
    print(saved.read_text(encoding="utf-8"), end="")
    # --8<-- [end:sim_structure_file_xyz]
    assert lines(capsys) == [
        'si_relaxed.xyz',
        '2',
        'Lattice="0.000000 2.715000 2.715000 2.715000 0.000000 2.715000 2.715000 2.715000 0.000000" Properties=species:S:1:pos:R:3 pbc="T T T"',
        'Si 0.00000000 0.00000000 0.00000000',
        'Si 1.35750000 1.35750000 1.35750000',
    ]


def test_structure_file_all(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_structure_file_all]
    from nomad_python_api.data import StructureFormat

    for step, system in enumerate(relax.run[0].system):
        system.download(format=StructureFormat.PDB, destination=f"si_step_{step}.pdb")
        print(f"si_step_{step}.pdb", Path(f"si_step_{step}.pdb").read_text(encoding="utf-8").splitlines()[0])
    # --8<-- [end:sim_structure_file_all]
    assert lines(capsys) == [
        'si_step_0.pdb CRYST1    3.866    3.866    3.866  60.00  60.00  60.00 P 1',
        'si_step_1.pdb CRYST1    3.840    3.840    3.840  60.00  60.00  60.00 P 1',
    ]


def test_structure_file_operation(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_structure_file_operation]
    from nomad_python_api.data import A, StructureFormat

    data = client.entries.get_system("E_relax", path=A.run[0].system[-1], format=StructureFormat.XYZ)
    print(data.decode().splitlines()[0], "atoms")
    # --8<-- [end:sim_structure_file_operation]
    assert lines(capsys) == [
        '2 atoms',
    ]


def test_structure_file_only_systems(setup, capsys):
    client, relax, dos = setup
    # --8<-- [start:sim_structure_file_only_systems]
    try:
        relax.run[0].calculation[-1].download()
    except AttributeError as error:
        print(error)
    # --8<-- [end:sim_structure_file_only_systems]
    assert lines(capsys) == [
        "Calculation section /run/0/calculation/1 has no 'download'.",
    ]
