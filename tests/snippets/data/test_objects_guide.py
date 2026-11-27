"""CI-tested examples for "Work with data objects"."""

import pytest

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


def test_open_project(nomad_data, capsys):
    # --8<-- [start:objects_open_project]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        project = client.data.project("UP1")       # no request yet
        print(project)
        print(project.name)                        # first use reads the upload once
        print(project)
    # --8<-- [end:objects_open_project]
    assert lines(capsys) == ["<Project UP1>", "Si PBE relaxation",
                             "<Project 'Si PBE relaxation' UP1 · 1 entries · SUCCESS · unpublished>"]
    assert nomad_data.requests == [("GET", "/uploads/UP1")]


def test_list_projects(nomad_data, capsys):
    # --8<-- [start:objects_list_projects]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        for project in client.data.projects(published=False):
            print(project.id, project.name, project.metadata.process_status)
    # --8<-- [end:objects_list_projects]
    assert lines(capsys) == ["UP1 Si PBE relaxation SUCCESS"]


def test_create_project(nomad_data, capsys):
    # --8<-- [start:objects_create_project]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        project = client.data.create_project(
            name="Si PBE relaxation, run 2",
            files=["relax/INCAR", "relax/KPOINTS", "relax/POSCAR", "relax/vasprun.xml"],
            embargo_months=0,
            timeout=600,                           # waits until NOMAD has processed the files
        )
        print(project.id, project.metadata.process_status)
    # --8<-- [end:objects_create_project]
    assert lines(capsys) == ["UP2 SUCCESS"]


def test_entries_chain(nomad_data, capsys):
    # --8<-- [start:objects_entries]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        project = client.data.project("UP1")
        print("entries:", len(project.entries))
        for entry in project.entries:              # or: for entry in project
            print(entry.id, entry.mainfile)
            print(entry.project is project)        # one object per ID
    # --8<-- [end:objects_entries]
    assert lines(capsys) == ["entries: 1", "E_relax relax/vasprun.xml", "True"]


def test_entry_metadata(nomad_data, capsys):
    # --8<-- [start:objects_metadata]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        metadata = client.data.entry("E_relax").metadata
        print(metadata.mainfile, metadata.parser_name)
        print(metadata["results"]["material"]["chemical_formula_hill"])
    # --8<-- [end:objects_metadata]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp", "Si2"]


def test_edit_metadata(nomad_data, capsys):
    # --8<-- [start:objects_edit_metadata]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        metadata = client.data.entry("E_relax").metadata
        metadata.comment = "Converged: forces below 0.01 eV/Å"
        metadata.references = ["https://doi.org/10.1103/PhysRevB.54.11169"]
        print(metadata.unsaved_changes)
        metadata.save_changes(verify_only=True)    # NOMAD checks, nothing changes
        metadata = metadata.save_changes()         # sends the edit, then reads again
        print(metadata.comment)
        print(metadata.unsaved_changes)
    # --8<-- [end:objects_edit_metadata]
    out = lines(capsys)
    assert out[0].startswith("{'comment': 'Converged") and out[1:] == ["Converged: forces below 0.01 eV/Å", "{}"]
    assert nomad_data.entries["E_relax"]["references"] == ["https://doi.org/10.1103/PhysRevB.54.11169"]


def test_references(nomad_data, capsys):
    # --8<-- [start:objects_references]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        entry = client.data.project("UP1").entries["E_relax"]
        reference = entry.reference                # a plain string: store it, send it, log it
        print(reference)

    # Later, in another script, process, or job:
    with NomadClient(credential=credential) as client:
        entry = client.data.resolve(reference)
        print(entry.metadata.mainfile)
        print(client.data("/uploads/UP1/archive/E_relax") is entry)   # NOMAD's own form works too
    # --8<-- [end:objects_references]
    assert lines(capsys) == ["nomad:/uploads/UP1/archive/E_relax", "relax/vasprun.xml", "True"]


def test_rebind(nomad_data, capsys):
    # --8<-- [start:objects_rebind]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    reader = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    admin = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_ADMIN_PAT"]))
    with reader, admin:
        project = reader.data.project("UP1")
        same_project = admin.data(project)         # same ID, now using the admin token
        print(same_project.id, same_project is project)
    # --8<-- [end:objects_rebind]
    assert lines(capsys) == ["UP1 False"]
