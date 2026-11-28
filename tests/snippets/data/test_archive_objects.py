"""CI-tested examples for "Navigate archive data".

The page shows the setup once (``nav_setup``); the other examples run with the
``client`` and ``entry`` it creates.
"""

import pytest

from nomad_python_api.data import Data, Entry, Project

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def setup(nomad_data, capsys):
    # --8<-- [start:nav_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Data, Entry, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    entry = Entry("E_relax", client=client)
    # --8<-- [end:nav_setup]
    with client:
        yield client, entry
    capsys.readouterr()


def archive_requests(nomad_data):
    return [path for method, path in nomad_data.requests if path.endswith("/archive/query")]


# ── read a value ───────────────────────────────────────────────────────────────
def test_read_forms(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_read_attributes]
    name = entry.run[0].program.name
    # --8<-- [end:nav_read_attributes]
    forms = [name]
    # --8<-- [start:nav_read_keys]
    name = entry.archive["run"][0]["program"]["name"]
    # --8<-- [end:nav_read_keys]
    forms.append(name)
    # --8<-- [start:nav_read_path]
    name = entry.archive.m_resolve("run/0/program/name")
    # --8<-- [end:nav_read_path]
    forms.append(name)
    # --8<-- [start:nav_read_reference]
    program = Data(client=client).resolve("nomad:/uploads/UP1/archive/E_relax#/run/0/program")
    name = program.name
    # --8<-- [end:nav_read_reference]
    forms.append(name)
    # --8<-- [start:nav_read_operation]
    archive = client.entries.get_archive(entry="E_relax", required={"run": {"program": "*"}}).archive
    name = archive["run"][0]["program"]["name"]
    # --8<-- [end:nav_read_operation]
    forms.append(name)
    assert forms == ["VASP"] * 5


def test_chain(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_chain]
    final = entry.run[0].calculation[-1]                 # the last step of the relaxation
    print(f"{final.energy.total.value.eV:.3f} eV")       # a Quantity: read it in eV
    print(final.system_ref.resolve().atoms.labels)       # follow the reference to its structure
    # --8<-- [end:nav_chain]
    assert lines(capsys) == ["-10.800 eV", "['Si', 'Si']"]


# ── explore ────────────────────────────────────────────────────────────────────
def test_explore(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_explore]
    calculation = entry.run[0].calculation[1]
    print(calculation)                                   # path and contents
    print(calculation.m_keys())                          # what this section contains
    print(calculation.m_path())                          # where it is in the archive
    print(calculation.m_parent)                          # the section that contains it
    # --8<-- [end:nav_explore]
    assert lines(capsys) == [
        "<Calculation /run/0/calculation/1: system_ref, method_ref, energy, n_scf_iterations, forces>",
        "['system_ref', 'method_ref', 'energy', 'n_scf_iterations', 'forces']",
        "/run/0/calculation/1",
        "<Run /run/0: program, method, system, calculation>",
    ]


def test_explore_dict(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_to_dict]
    program = entry.run[0].program.m_to_dict()           # plain data, values as stored (SI)
    print(program)
    # --8<-- [end:nav_to_dict]
    assert lines(capsys) == ["{'name': 'VASP', 'version': '6.4.2'}"]


def test_missing(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_missing]
    program = entry.run[0].program
    print(program.compilation_host)          # defined by the schema, not filled by the parser
    try:
        program.versoin                      # not defined: a typo
    except AttributeError as error:
        print(error)
    # --8<-- [end:nav_missing]
    assert lines(capsys) == ["None", "Program section /run/0/program has no 'versoin'. Did you mean version, version_internal?"]


# ── lists ──────────────────────────────────────────────────────────────────────
def test_lists(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_lists]
    steps = entry.run[0].calculation
    print(steps, len(steps))
    for step in steps:                                   # iterate
        print(step.m_path(), step.n_scf_iterations)
    print(steps[-1].m_path())                            # negative indices count from the end
    print([step.n_scf_iterations for step in steps[:1]])  # slices give lists of sections
    # --8<-- [end:nav_lists]
    assert lines(capsys) == ["<SectionList /run/0/calculation: 2 sections> 2",
                             "/run/0/calculation/0 18", "/run/0/calculation/1 7",
                             "/run/0/calculation/1", "[18]"]


# ── units ──────────────────────────────────────────────────────────────────────
def test_units(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_units]
    energy = entry.run[0].calculation[-1].energy.total.value
    print(energy)                                        # stored SI value with its unit
    print(f"{energy.eV:.4f} eV | {energy.to('hartree').magnitude:.5f} Ha")
    print(energy < entry.run[0].calculation[0].energy.total.value)     # compare with units
    # --8<-- [end:nav_units]
    assert lines(capsys) == ["<Quantity -1.7304e-18 J>", "-10.8003 eV | -0.39690 Ha", "True"]


def test_units_arrays(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_units_arrays]
    atoms = entry.run[0].system[-1].atoms
    print(atoms.positions.angstrom)                      # nested lists convert element-wise
    print(atoms.lattice_vectors.angstrom[0])
    # --8<-- [end:nav_units_arrays]
    assert lines(capsys) == ["[[0.0, 0.0, 0.0], [1.3575, 1.3575, 1.3575]]", "[0.0, 2.715, 2.715]"]


def test_units_plain(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_units_plain]
    print(entry.run[0].calculation[-1].n_scf_iterations)   # a count: a plain number
    print(entry.run[0].calculation[-1].energy.total.value.magnitude)   # the stored SI number
    # --8<-- [end:nav_units_plain]
    assert lines(capsys) == ["7", "-1.7304e-18"]


# ── references ─────────────────────────────────────────────────────────────────
def test_reference_resolve(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_reference]
    reference = entry.run[0].calculation[-1].system_ref
    print(reference)                                     # the stored text
    system = reference.resolve()                         # the section it points to
    print(system.m_path(), system.atoms.labels)
    # --8<-- [end:nav_reference]
    assert lines(capsys) == ["#/run/0/system/1", "/run/0/system/1 ['Si', 'Si']"]


def test_reference_portable(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_reference_portable]
    system = entry.run[0].system[-1]
    reference = system.m_reference                       # store or send this string
    print(reference)
    again = Data(client=client).resolve(reference)               # in another script or job
    print(again == system)
    # --8<-- [end:nav_reference_portable]
    assert lines(capsys) == ["nomad:/uploads/UP1/archive/E_relax#/run/0/system/1", "True"]


# ── loading ────────────────────────────────────────────────────────────────────
def test_lazy(setup, nomad_data, capsys):
    client, entry = setup
    # --8<-- [start:nav_lazy]
    print(entry.archive)                                 # nothing loaded yet
    entry.run[0].program.name                            # reads the run section once
    entry.run[0].calculation[-1].energy                  # already in memory
    print(entry.archive)
    # --8<-- [end:nav_lazy]
    assert lines(capsys) == ["<Archive of entry E_relax: loaded nothing yet>",
                             "<Archive of entry E_relax: loaded run>"]
    assert len(archive_requests(nomad_data)) == 1


def test_prefetch(setup, nomad_data, capsys):
    client, entry = setup
    # --8<-- [start:nav_prefetch]
    entry.prefetch("run", "workflow2", "results")        # one request for three sections
    print(entry.workflow2.results.is_converged_geometry, entry.results.material.chemical_formula_hill)
    # --8<-- [end:nav_prefetch]
    assert lines(capsys) == ["True Si2"] and len(archive_requests(nomad_data)) == 1


def test_prefetch_all(setup, nomad_data, capsys):
    client, entry = setup
    # --8<-- [start:nav_prefetch_all]
    entry.prefetch("*")                                  # the whole archive, one request
    print(entry.archive.m_keys())
    # --8<-- [end:nav_prefetch_all]
    assert lines(capsys) == ["['metadata', 'results', 'run', 'workflow2']"]


def test_prefetch_project(setup, nomad_data, capsys):
    client, entry = setup
    # --8<-- [start:nav_prefetch_project]
    project = Project("UPW", client=client)
    for each in project.entries.prefetch("results"):     # one request per page of entries
        print(each.id, each.results.method.workflow_name)
    # --8<-- [end:nav_prefetch_project]
    assert lines(capsys) == ["E_dos SinglePoint", "E_workflow Workflow"]
    assert len(archive_requests(nomad_data)) == 1


def test_absent_section(setup, capsys):
    client, entry = setup
    # --8<-- [start:nav_absent]
    print("data" in entry.archive)                       # asks NOMAD once, then remembers
    try:
        entry.data
    except AttributeError as error:
        print(error)
    # --8<-- [end:nav_absent]
    assert lines(capsys) == ["False", "Entry E_relax has no 'data' section in its archive."]
