"""CI-tested examples for "Work with data objects".

The page shows the setup once (``objects_setup``); the other examples run with the
``client`` it creates. Tabs show equivalent forms of the same call.
"""

import pytest

from nomad_python_api.data import Data, Entry, F, Project

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:objects_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Data, Entry, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:objects_setup]
    with client:
        yield client
    capsys.readouterr()


# ── two ways ───────────────────────────────────────────────────────────────────
def test_two_ways(client, capsys):
    # --8<-- [start:objects_two_ways_constructor]
    from nomad_python_api.data import Entries, Entry, Project

    project = Project("UP1", client=client)
    entry = Entry("E_relax", client=client)
    silicon = Entries(client=client).filter(F.results.material.elements.contains("Si"))
    # --8<-- [end:objects_two_ways_constructor]
    constructed = (project, entry)
    # --8<-- [start:objects_two_ways_chained]
    project = client.data.project("UP1")
    entry = client.data.entry("E_relax")
    silicon = client.data.entries.filter(F.results.material.elements.contains("Si"))
    # --8<-- [end:objects_two_ways_chained]
    # --8<-- [start:objects_two_ways_same]
    print(Project("UP1", client=client) is client.data.project("UP1"))
    print(Entry("E_relax", client=client) is project["relax/vasprun.xml"].entry)
    # --8<-- [end:objects_two_ways_same]
    assert constructed == (project, entry)
    assert lines(capsys) == ["True", "True"]


# ── projects ───────────────────────────────────────────────────────────────────
def test_open_project(client, nomad_data, capsys):
    # --8<-- [start:objects_open_project]
    project = Project("UP1", client=client)       # no request yet
    print(project)
    print(project.name)                        # first use reads the project once
    print(project)
    # --8<-- [end:objects_open_project]
    assert lines(capsys) == ["<Project UP1>", "Si PBE relaxation",
                             "<Project 'Si PBE relaxation' UP1 · 1 entries · SUCCESS · unpublished>"]
    assert nomad_data.requests == [("GET", "/uploads/UP1")]


def test_project_forms(client, capsys):
    # --8<-- [start:objects_project_by_id]
    project = Project("UP1", client=client)
    # --8<-- [end:objects_project_by_id]
    by_id = project
    # --8<-- [start:objects_project_by_reference]
    project = Project("nomad:/uploads/UP1", client=client)
    # --8<-- [end:objects_project_by_reference]
    assert project is by_id
    # --8<-- [start:objects_project_by_record]
    upload = client.uploads.get("UP1")         # an Upload record from an operation
    project = Project(upload, client=client)
    # --8<-- [end:objects_project_by_record]
    assert project is by_id
    # --8<-- [start:objects_project_by_entry]
    project = Entry("E_relax", client=client).project
    # --8<-- [end:objects_project_by_entry]
    assert project is by_id


def test_list_projects(client, capsys):
    # --8<-- [start:objects_list_projects]
    for project in Project.list(client=client, published=False):
        print(project.id, project.name, project.metadata.process_status)
    # --8<-- [end:objects_list_projects]
    assert lines(capsys) == ["UP1 Si PBE relaxation SUCCESS"]


def test_list_projects_limit(client, capsys):
    # --8<-- [start:objects_list_projects_limit]
    first_ten = list(Project.list(client=client, limit=10))
    print(len(first_ten))
    # --8<-- [end:objects_list_projects_limit]
    assert lines(capsys) == ["3"]


def test_list_projects_operation(client, capsys):
    # --8<-- [start:objects_list_projects_operation]
    for upload in client.uploads.list(is_published=False):
        print(upload.upload_id, upload.upload_name, upload.process_status)
    # --8<-- [end:objects_list_projects_operation]
    assert lines(capsys) == ["UP1 Si PBE relaxation SUCCESS"]


def test_create_project(client, capsys):
    # --8<-- [start:objects_create_project]
    project = Project.create(
        client=client,
        name="Si PBE relaxation, run 2",
        files=["relax/INCAR", "relax/KPOINTS", "relax/POSCAR", "relax/vasprun.xml"],
        embargo_months=0,
        timeout=600,                           # waits until NOMAD has processed the files
    )
    print(project.id, project.metadata.process_status)
    # --8<-- [end:objects_create_project]
    assert lines(capsys) == ["UP2 SUCCESS"]


def test_create_project_no_wait(client, capsys):
    # --8<-- [start:objects_create_project_no_wait]
    project = Project.create(client=client, name="Si PBE relaxation, run 2", files=["relax/vasprun.xml"],
                                         wait=False)
    print(project.metadata.process_status)     # still processing
    project.wait_until_processed(timeout=600)
    print(project.metadata.process_status)
    # --8<-- [end:objects_create_project_no_wait]
    assert lines(capsys) == ["PENDING", "SUCCESS"]


def test_create_project_operation(client, capsys):
    # --8<-- [start:objects_create_project_operation]
    upload = client.uploads.create(upload_name="Si PBE relaxation, run 2", files=["relax/vasprun.xml"])
    upload = client.uploads.wait(upload).result(timeout=600)
    print(upload.upload_id, upload.process_status)
    # --8<-- [end:objects_create_project_operation]
    assert lines(capsys) == ["UP2 SUCCESS"]


def test_reprocess(client, capsys):
    # --8<-- [start:objects_reprocess]
    status = Project("UP1", client=client).reprocess(timeout=600).metadata.process_status
    print(status)
    # --8<-- [end:objects_reprocess]
    assert lines(capsys) == ["SUCCESS"]


# ── entries ────────────────────────────────────────────────────────────────────
def test_entries_chain(client, capsys):
    # --8<-- [start:objects_entries]
    project = Project("UP1", client=client)
    print("entries:", len(project.entries))
    for entry in project.entries:
        print(entry.id, entry.mainfile)
        print(entry.project is project)        # one object per ID
    # --8<-- [end:objects_entries]
    assert lines(capsys) == ["entries: 1", "E_relax relax/vasprun.xml", "True"]


def test_entries_iterate_project(client, capsys):
    # --8<-- [start:objects_entries_iterate_project]
    for entry in Project("UP1", client=client):  # iterating a project gives its entries
        print(entry.id, entry.mainfile)
    # --8<-- [end:objects_entries_iterate_project]
    assert lines(capsys) == ["E_relax relax/vasprun.xml"]


def test_entries_operation(client, capsys):
    # --8<-- [start:objects_entries_operation]
    for record in client.uploads.list_entries(upload="UP1"):
        print(record.entry_id, record.mainfile)
    # --8<-- [end:objects_entries_operation]
    assert lines(capsys) == ["E_relax relax/vasprun.xml"]


def test_entry_forms(client, capsys):
    # --8<-- [start:objects_entry_by_id]
    entry = Entry("E_relax", client=client)
    # --8<-- [end:objects_entry_by_id]
    by_id = entry
    # --8<-- [start:objects_entry_in_project]
    entry = Project("UP1", client=client).entries["E_relax"]
    # --8<-- [end:objects_entry_in_project]
    assert entry is by_id
    # --8<-- [start:objects_entry_by_reference]
    entry = Entry("nomad:/uploads/UP1/archive/E_relax", client=client)
    # --8<-- [end:objects_entry_by_reference]
    assert entry is by_id
    # --8<-- [start:objects_entry_by_mainfile]
    entry = Project("UP1", client=client)["relax/vasprun.xml"].entry
    # --8<-- [end:objects_entry_by_mainfile]
    assert entry is by_id


def test_entry_metadata(client, capsys):
    # --8<-- [start:objects_metadata]
    metadata = Entry("E_relax", client=client).metadata
    print(metadata.mainfile, metadata.parser_name)
    # --8<-- [end:objects_metadata]
    # --8<-- [start:objects_metadata_key]
    print(metadata.results.material.chemical_formula_hill)    # typed: results.Material
    # --8<-- [end:objects_metadata_key]
    # --8<-- [start:objects_metadata_rest]
    values = metadata.to_rest()                # a plain dict, as NOMAD returned it
    print(sorted(values)[:3])
    # --8<-- [end:objects_metadata_rest]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp", "Si2", "['comment', 'entry_create_time', 'entry_id']"]


def test_entry_metadata_operation(client, capsys):
    # --8<-- [start:objects_metadata_operation_rest_json]
    result = client.entries.get("E_relax")
    print(result.data["mainfile"], result.data["parser_name"])
    # --8<-- [end:objects_metadata_operation_rest_json]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp"]


def test_edit_metadata(client, nomad_data, capsys):
    # --8<-- [start:objects_edit_metadata]
    metadata = Entry("E_relax", client=client).metadata
    metadata.comment = "Converged: forces below 0.01 eV/Å"
    metadata.references = ["https://doi.org/10.1103/PhysRevB.54.11169"]
    print(metadata.unsaved_changes)
    metadata = metadata.save_changes()         # sends the edit, then reads again
    print(metadata.comment)
    print(metadata.unsaved_changes)
    # --8<-- [end:objects_edit_metadata]
    out = lines(capsys)
    assert out[0].startswith("{'comment': 'Converged") and out[1:] == ["Converged: forces below 0.01 eV/Å", "{}"]
    assert nomad_data.entries["E_relax"]["references"] == ["https://doi.org/10.1103/PhysRevB.54.11169"]


def test_edit_metadata_verify(client, nomad_data, capsys):
    # --8<-- [start:objects_edit_metadata_verify]
    metadata = Entry("E_relax", client=client).metadata
    metadata.comment = "Converged"
    metadata.save_changes(verify_only=True)    # NOMAD checks the change; nothing is stored
    print(metadata.unsaved_changes)
    # --8<-- [end:objects_edit_metadata_verify]
    assert lines(capsys) == ["{'comment': 'Converged'}"] and nomad_data.entries["E_relax"]["comment"] is None


def test_edit_metadata_operation(client, nomad_data, capsys):
    # --8<-- [start:objects_edit_metadata_operation_rest_json]
    client.entries.edit(metadata={"comment": "Converged"}, entries=["E_relax"])
    print(client.entries.get("E_relax").data["comment"])
    # --8<-- [end:objects_edit_metadata_operation_rest_json]
    assert lines(capsys) == ["Converged"]


# ── references and rebinding ──────────────────────────────────────────────────
def test_references(client, capsys):
    # --8<-- [start:objects_references]
    reference = Project("UP1", client=client).entries["E_relax"].reference
    print(reference)                           # a plain string: store it, send it, log it
    # --8<-- [end:objects_references]
    # --8<-- [start:objects_resolve]
    entry = Data(client=client).resolve(reference)
    print(entry.metadata.mainfile)
    # --8<-- [end:objects_resolve]
    # --8<-- [start:objects_resolve_call]
    entry = Entry(reference, client=client)
    # --8<-- [end:objects_resolve_call]
    # --8<-- [start:objects_resolve_nomad_form]
    entry = Entry("/uploads/UP1/archive/E_relax", client=client)     # NOMAD's own form
    # --8<-- [end:objects_resolve_nomad_form]
    assert lines(capsys) == ["nomad:/uploads/UP1/archive/E_relax", "relax/vasprun.xml"]
    assert entry is Entry("E_relax", client=client)


def test_rebind(client, capsys):
    # --8<-- [start:objects_rebind]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    project = Project("UP1", client=client)
    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_ADMIN_PAT"])) as admin:
        same_project = Project(project, client=admin)   # same ID, now using the admin token
        print(same_project.id, same_project is project)
    # --8<-- [end:objects_rebind]
    assert lines(capsys) == ["UP1 False"]
