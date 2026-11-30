"""CI-tested examples for "Upload and process data".

The page shows the setup once (``upload_setup``); the other examples run with the
``client`` it creates. Tabs show equivalent forms of the same call.
"""

import itertools

import pytest

from nomad_python_api.data import Project

from nomad_python_api.uploads import _operations as upload_ops

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:upload_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:upload_setup]
    with client:
        yield client
    capsys.readouterr()


# ── name an upload ─────────────────────────────────────────────────────────────
def test_upload_forms(client, capsys):
    # --8<-- [start:upload_form_id]
    upload = client.uploads.get(upload="UP1")
    # --8<-- [end:upload_form_id]
    # --8<-- [start:upload_form_reference]
    upload = client.uploads.get(upload="nomad:/uploads/UP1")
    # --8<-- [end:upload_form_reference]
    # --8<-- [start:upload_form_record]
    first = client.uploads.get(upload="UP1")
    upload = client.uploads.get(upload=first)         # any Upload record
    # --8<-- [end:upload_form_record]
    # --8<-- [start:upload_form_project]
    project = Project("UP1", client=client)
    upload = client.uploads.get(upload=project)       # a Project object
    # --8<-- [end:upload_form_project]
    # --8<-- [start:upload_form_dict]
    upload = client.uploads.get(upload={"upload_id": "UP1"})   # a REST-shaped mapping
    # --8<-- [end:upload_form_dict]
    print(upload.upload_id)
    assert lines(capsys) == ["UP1"]


# ── create and wait ────────────────────────────────────────────────────────────
def test_create_object(client, capsys):
    # --8<-- [start:upload_create_object]
    project = Project.create(
        client=client,
        name="Si PBE relaxation",
        files=["relax/vasprun.xml", "relax/INCAR", "relax/POSCAR", "relax/KPOINTS"],
    )                                                  # waits until processed
    print(project.id, project.name, project.metadata.process_status)
    # --8<-- [end:upload_create_object]
    assert lines(capsys) == ["UP2 Si PBE relaxation SUCCESS"]


def test_create(client, capsys):
    # --8<-- [start:upload_create]
    upload = client.uploads.create(
        files=["relax/vasprun.xml", "relax/INCAR", "relax/POSCAR", "relax/KPOINTS"],
        upload_name="Si PBE relaxation",
    )                                                  # returns at once
    print(upload.upload_id, upload.upload_name, upload.process_status)
    # --8<-- [end:upload_create]
    assert lines(capsys) == ["UP2 Si PBE relaxation PENDING"]


def test_create_embargo(client, capsys):
    # --8<-- [start:upload_create_embargo]
    upload = client.uploads.create(
        files=["relax/vasprun.xml"],
        upload_name="Si PBE relaxation",
        embargo_length=12,                             # months, applied when published
    )
    print(upload.upload_id, upload.process_status)
    # --8<-- [end:upload_create_embargo]
    assert lines(capsys) == ["UP2 PENDING"]


def test_wait_object(client, capsys):
    # --8<-- [start:upload_wait_object]
    project = Project.create(client=client, name="Si PBE relaxation", files=["relax/vasprun.xml"], wait=False)
    project.wait_until_processed(timeout=600)
    print(project.metadata.process_status, project.metadata.succeeded)
    # --8<-- [end:upload_wait_object]
    assert lines(capsys) == ["SUCCESS True"]


def test_wait(client, capsys):
    # --8<-- [start:upload_wait]
    upload = client.uploads.create(files=["relax/vasprun.xml"], upload_name="Si PBE relaxation")
    upload = client.uploads.wait(upload=upload).result(timeout=600)
    print(upload.process_status, upload.succeeded)
    # --8<-- [end:upload_wait]
    assert lines(capsys) == ["SUCCESS True"]


def test_wait_timeout(client, capsys, monkeypatch):
    clock = itertools.count(0, 1000)
    monkeypatch.setattr(upload_ops.time, "monotonic", lambda: next(clock))
    # --8<-- [start:upload_wait_timeout]
    from nomad_python_api.exceptions import ProcessingTimeoutError

    upload = client.uploads.create(files=["relax/vasprun.xml"], upload_name="Si PBE relaxation")
    try:
        client.uploads.wait(upload=upload).result(timeout=60)
    except ProcessingTimeoutError as error:
        print("still", error.last.process_status, "- check again later")
    # --8<-- [end:upload_wait_timeout]
    assert lines(capsys) == ["still PENDING - check again later"]


# ── list and look up ───────────────────────────────────────────────────────────
def test_list_object(client, capsys):
    # --8<-- [start:upload_list_object]
    for project in Project.list(client=client, published=False):
        print(project.id, project.name, project.metadata.entries, "entries")
    # --8<-- [end:upload_list_object]
    assert lines(capsys) == ["UP1 Si PBE relaxation 1 entries"]


def test_list(client, capsys):
    # --8<-- [start:upload_list]
    for upload in client.uploads.list(is_published=False, roles=["main_author"]):
        print(upload.upload_id, upload.upload_name, upload.entries, "entries")
    # --8<-- [end:upload_list]
    assert lines(capsys) == ["UP1 Si PBE relaxation 1 entries"]


def test_list_pages(client, capsys):
    # --8<-- [start:upload_list_pages]
    page = next(client.uploads.list(page_size=20).pages())
    print("total:", page.pagination.total, "| on this page:", len(page.data))
    # --8<-- [end:upload_list_pages]
    assert lines(capsys) == ["total: 3 | on this page: 3"]


def test_get_object(client, capsys):
    # --8<-- [start:upload_get_object]
    metadata = Project("UP1", client=client).metadata
    print(metadata.upload_name, "| published:", metadata.published, "| license:", metadata.license)
    # --8<-- [end:upload_get_object]
    assert lines(capsys) == ["Si PBE relaxation | published: False | license: CC BY 4.0"]


def test_get(client, capsys):
    # --8<-- [start:upload_get]
    upload = client.uploads.get(upload="UP1")
    print(upload.upload_name, "| published:", upload.published, "| license:", upload.license)
    # --8<-- [end:upload_get]
    assert lines(capsys) == ["Si PBE relaxation | published: False | license: CC BY 4.0"]


def test_entries_object(client, capsys):
    # --8<-- [start:upload_entries_object]
    for entry in Project("UP1", client=client).entries:
        print(entry.id, entry.mainfile)
    # --8<-- [end:upload_entries_object]
    assert lines(capsys) == ["E_relax relax/vasprun.xml"]


def test_entries(client, capsys):
    # --8<-- [start:upload_entries]
    for entry in client.uploads.list_entries(upload="UP1"):
        print(entry.entry_id, entry.mainfile, entry.parser_name, entry.process_status)
    # --8<-- [end:upload_entries]
    assert lines(capsys) == ["E_relax relax/vasprun.xml parsers/vasp SUCCESS"]


def test_entry_one(client, capsys):
    # --8<-- [start:upload_entry_one]
    entry = client.uploads.get_entry(upload="UP1", entry_id="E_relax")
    print(entry.mainfile, entry.process_status)
    # --8<-- [end:upload_entry_one]
    assert lines(capsys) == ["relax/vasprun.xml SUCCESS"]


# ── edit ───────────────────────────────────────────────────────────────────────
def test_edit_set(client, capsys):
    # --8<-- [start:upload_edit_set_rest_json]
    upload = client.uploads.edit(upload="UP1", metadata={"upload_name": "Si PBE relaxation (520 eV)"})
    print(upload.upload_name)
    # --8<-- [end:upload_edit_set_rest_json]
    assert lines(capsys) == ["Si PBE relaxation (520 eV)"]


def test_edit_add(client, capsys):
    # --8<-- [start:upload_edit_add_rest_json]
    upload = client.uploads.edit(upload="UP1", metadata={"coauthors": {"add": ["bob-user-id"]}})
    print(upload.coauthors)
    # --8<-- [end:upload_edit_add_rest_json]
    assert lines(capsys) == ["('bob-user-id',)"]


def test_edit_remove(client, capsys):
    client.uploads.edit(upload="UP1", metadata={"coauthors": {"add": ["bob-user-id"]}})
    # --8<-- [start:upload_edit_remove_rest_json]
    upload = client.uploads.edit(upload="UP1", metadata={"coauthors": {"remove": ["bob-user-id"]}})
    print(upload.coauthors)
    # --8<-- [end:upload_edit_remove_rest_json]
    assert lines(capsys) == ["()"]


def test_edit_verify(client, nomad_data, capsys):
    # --8<-- [start:upload_edit_verify]
    change = {"upload_name": "Si PBE relaxation (520 eV)", "coauthors": {"add": ["bob-user-id"]}}
    client.uploads.edit(upload="UP1", metadata=change, verify_only=True)   # NOMAD checks, stores nothing
    print(client.uploads.get(upload="UP1").upload_name)
    # --8<-- [end:upload_edit_verify]
    assert lines(capsys) == ["Si PBE relaxation"]


# ── processing ─────────────────────────────────────────────────────────────────
def test_reprocess_object(client, capsys):
    # --8<-- [start:upload_reprocess_object]
    project = Project("UP1", client=client).reprocess(timeout=600)
    print("finished:", project.metadata.process_status)
    # --8<-- [end:upload_reprocess_object]
    assert lines(capsys) == ["finished: SUCCESS"]


def test_reprocess(client, capsys):
    # --8<-- [start:upload_reprocess]
    poller = client.uploads.begin_process(upload="UP1")
    print("started:", poller.snapshot.process_status)
    print("finished:", poller.result(timeout=600).process_status)
    # --8<-- [end:upload_reprocess]
    assert lines(capsys) == ["started: PENDING", "finished: SUCCESS"]


def test_stop(client, capsys):
    client.uploads.begin_process(upload="UP1")
    # --8<-- [start:upload_stop]
    upload = client.uploads.stop_processing(upload="UP1")
    print(upload.process_status, "-", upload.last_status_message)
    # --8<-- [end:upload_stop]
    assert lines(capsys) == ["FAILURE - Process stopped by the user"]


def test_stop_project(client, capsys):
    client.uploads.begin_process(upload="UP1")
    # --8<-- [start:upload_stop_project]
    project = Project("UP1", client=client)
    upload = client.uploads.stop_processing(upload=project)
    print(upload.process_status)
    # --8<-- [end:upload_stop_project]
    assert lines(capsys) == ["FAILURE"]


# ── publish ────────────────────────────────────────────────────────────────────
def test_publish(client, capsys):
    # --8<-- [start:upload_publish]
    upload = client.uploads.begin_publish(upload="UP1").result(timeout=600)
    print("published:", upload.published, "| embargo:", upload.with_embargo)
    # --8<-- [end:upload_publish]
    assert lines(capsys) == ["published: True | embargo: False"]


def test_publish_embargo(client, capsys):
    # --8<-- [start:upload_publish_embargo]
    upload = client.uploads.begin_publish(upload="UP1", embargo_length=6).result(timeout=600)
    print("published:", upload.published, "| embargo:", upload.embargo_length, "months")
    # --8<-- [end:upload_publish_embargo]
    assert lines(capsys) == ["published: True | embargo: 6 months"]


def test_publish_directly(client, nomad_data, capsys):
    # --8<-- [start:upload_publish_directly_ok]
    upload = client.uploads.create(files=["relax/vasprun.xml"], upload_name="Si PBE relaxation",
                                   publish_directly=True)
    print(upload.upload_id, upload.process_status)     # NOMAD publishes after processing
    # --8<-- [end:upload_publish_directly_ok]
    assert lines(capsys) == ["UP2 PENDING"]


def test_direct_publishing_guard(nomad_data, capsys):
    # --8<-- [start:upload_publish_directly]
    import os

    from nomad_python_api import NomadClient, Scope
    from nomad_python_api.exceptions import ScopeNotAllowedError
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential, enforced_scopes={Scope.UPLOADS_READ, Scope.UPLOADS_WRITE}) as client:
        try:
            client.uploads.create(files=["relax/vasprun.xml"], publish_directly=True)
        except ScopeNotAllowedError as error:
            print(error)
    # --8<-- [end:upload_publish_directly]
    assert "uploads:publish" in capsys.readouterr().out


def test_lift_embargo(client, capsys):
    client.uploads.begin_publish(upload="UP1", embargo_length=6)
    # --8<-- [start:upload_lift_embargo]
    upload = client.uploads.lift_embargo(upload="UP1")
    print("embargo:", upload.with_embargo)
    # --8<-- [end:upload_lift_embargo]
    assert lines(capsys) == ["embargo: False"]


def test_lift_embargo_project(client, capsys):
    client.uploads.begin_publish(upload="UP1", embargo_length=6)
    # --8<-- [start:upload_lift_embargo_project]
    project = Project("UP1", client=client)
    client.uploads.lift_embargo(upload=project)
    print("embargo:", project.refresh().metadata.with_embargo)
    # --8<-- [end:upload_lift_embargo_project]
    assert lines(capsys) == ["embargo: False"]


# ── delete ─────────────────────────────────────────────────────────────────────
def test_delete(client, capsys):
    client.uploads.wait(upload=client.uploads.create(files=["notes.md"], upload_name="scratch")).result(timeout=600)
    # --8<-- [start:upload_delete]
    deleted = client.uploads.delete(upload="UP2")
    print(deleted.upload_id, deleted.process_status)
    # --8<-- [end:upload_delete]
    assert lines(capsys) == ["UP2 DELETED"]


def test_delete_record(client, capsys):
    # --8<-- [start:upload_delete_record]
    scratch = client.uploads.create(files=["notes.md"], upload_name="scratch")
    client.uploads.wait(upload=scratch).result(timeout=600)
    deleted = client.uploads.delete(upload=scratch)
    print(deleted.upload_id, deleted.process_status)
    # --8<-- [end:upload_delete_record]
    assert lines(capsys) == ["UP2 DELETED"]


def test_delete_project(client, capsys):
    # --8<-- [start:upload_delete_project]
    scratch = Project.create(client=client, name="scratch", files=["notes.md"])
    deleted = client.uploads.delete(upload=scratch)
    print(deleted.upload_id, deleted.process_status)
    # --8<-- [end:upload_delete_project]
    assert lines(capsys) == ["UP2 DELETED"]


# ── bundles ────────────────────────────────────────────────────────────────────
def test_bundle_export(client, capsys):
    # --8<-- [start:upload_bundle_export]
    import zipfile

    saved = client.uploads.download_bundle(upload="UP1", destination="out/UP1.bundle.zip")
    print(sorted(zipfile.ZipFile(saved).namelist())[:3])
    # --8<-- [end:upload_bundle_export]
    assert lines(capsys) == ["['bundle_info.json', 'raw/relax/INCAR', 'raw/relax/KPOINTS']"]


def test_bundle_export_choose(client, capsys):
    # --8<-- [start:upload_bundle_export_choose]
    import zipfile

    saved = client.uploads.download_bundle(
        upload="UP1",
        destination="out/UP1.bundle.zip",
        include_raw_files=True,
        include_archive_files=True,
        include_datasets=True,
        include_schemas=True,
    )
    print(sorted(zipfile.ZipFile(saved).namelist())[:3])
    # --8<-- [end:upload_bundle_export_choose]
    assert lines(capsys) == ["['bundle_info.json', 'raw/relax/INCAR', 'raw/relax/KPOINTS']"]


def test_bundle_import(nomad_data, client, capsys):
    client.uploads.download_bundle(upload="UP1", destination="UP1.bundle.zip")
    # --8<-- [start:upload_bundle_import]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_ADMIN_PAT"])     # an administrator's token
    with NomadClient(credential=credential) as admin:
        upload = admin.uploads.import_bundle(file="UP1.bundle.zip", embargo_length=0)
        upload = admin.uploads.wait(upload=upload).result(timeout=600)
        print(upload.upload_id, upload.upload_name, upload.process_status)
    # --8<-- [end:upload_bundle_import]
    assert lines(capsys) == ["UP2 Si PBE relaxation (imported) SUCCESS"]


# ── project changes through objects ────────────────────────────────────────────
def test_rename_object(client, capsys):
    # --8<-- [start:upload_rename_object]
    project = Project("UP1", client=client).rename("Si PBE relaxation (520 eV)")
    print(project.name)
    # --8<-- [end:upload_rename_object]
    assert lines(capsys) == ["Si PBE relaxation (520 eV)"]


def test_publish_object(client, capsys):
    # --8<-- [start:upload_publish_object]
    project = Project("UP1", client=client).publish(embargo_months=6, confirm=True)
    print(project)
    # --8<-- [end:upload_publish_object]
    assert lines(capsys) == ["<Project 'Si PBE relaxation' UP1 · 1 entries · SUCCESS · published>"]


def test_publish_confirm(client, capsys):
    # --8<-- [start:upload_publish_confirm]
    try:
        Project("UP1", client=client).publish()
    except ValueError as error:
        print(error)
    # --8<-- [end:upload_publish_confirm]
    assert lines(capsys) == ["Publishing UP1 cannot be undone: its files become read-only. Pass confirm=True."]


def test_lift_embargo_object(client, capsys):
    client.uploads.begin_publish(upload="UP1", embargo_length=6)
    # --8<-- [start:upload_lift_embargo_object]
    project = Project("UP1", client=client).lift_embargo(confirm=True)
    print("embargo:", project.metadata.with_embargo)
    # --8<-- [end:upload_lift_embargo_object]
    assert lines(capsys) == ["embargo: False"]


def test_delete_object(client, capsys):
    # --8<-- [start:upload_delete_object]
    scratch = Project.create(client=client, name="scratch", files=["notes.md"])
    scratch.delete_project(confirm=True)
    print(scratch.id, scratch.metadata.process_status)
    # --8<-- [end:upload_delete_object]
    assert lines(capsys) == ["UP2 DELETED"]
