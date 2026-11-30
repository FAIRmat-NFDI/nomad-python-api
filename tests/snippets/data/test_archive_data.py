"""Executable archive-loading examples."""

from nomad.datamodel import EntryArchive

from nomad_python_api.data import A, Entry


def test_complete_connected_branch(client):
    # --8<-- [start:archive_prefetch]
    entry = Entry("E_relax", client=client).prefetch("run", "results")

    assert entry.run[0].program.name == "VASP"
    assert entry.archive.native.run is entry.run
    # --8<-- [end:archive_prefetch]


def test_detached_projection(client):
    # --8<-- [start:archive_project]
    from nomad_python_api import units as u

    entry = Entry("E_relax", client=client)
    projected = entry.archive.project(A.run.calculation.energy)

    assert isinstance(projected, EntryArchive)
    print(projected.run[0].calculation[-1].energy.total.value.to(u.eV))
    # --8<-- [end:archive_project]


def test_raw_rest_archive(client):
    # --8<-- [start:archive_rest_json]
    response = client.entries.get_archive("E_relax", required={"results": "*"})
    formula = response.archive["results"]["material"]["chemical_formula_hill"]
    print(formula)
    # --8<-- [end:archive_rest_json]

    assert formula == "Si2"
