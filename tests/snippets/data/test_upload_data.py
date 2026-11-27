"""CI-tested examples for "Upload and process data"."""

import pytest

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


def test_create(nomad_data, capsys):
    # --8<-- [start:upload_create]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        upload = client.uploads.create(
            files=["relax/vasprun.xml", "relax/INCAR", "relax/POSCAR", "relax/KPOINTS"],
            upload_name="Si PBE relaxation",
        )
        print(upload.upload_id, upload.upload_name, upload.process_status)
    # --8<-- [end:upload_create]
    assert lines(capsys) == ["UP2 Si PBE relaxation PENDING"]


def test_wait(nomad_data, capsys):
    # --8<-- [start:upload_wait]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        upload = client.uploads.create(files=["relax/vasprun.xml"], upload_name="Si PBE relaxation")
        upload = client.uploads.wait(upload).result(timeout=600)
        print(upload.process_status, upload.succeeded)
    # --8<-- [end:upload_wait]
    assert lines(capsys) == ["SUCCESS True"]


def test_list(nomad_data, capsys):
    # --8<-- [start:upload_list]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        for upload in client.uploads.list(is_published=False, roles=["main_author"]):
            print(upload.upload_id, upload.upload_name, upload.entries, "entries")
    # --8<-- [end:upload_list]
    assert lines(capsys) == ["UP1 Si PBE relaxation 1 entries"]


def test_get(nomad_data, capsys):
    # --8<-- [start:upload_get]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        upload = client.uploads.get("UP1")
        print(upload.upload_name, "| published:", upload.published, "| license:", upload.license)
    # --8<-- [end:upload_get]
    assert lines(capsys) == ["Si PBE relaxation | published: False | license: CC BY 4.0"]


def test_entries(nomad_data, capsys):
    # --8<-- [start:upload_entries]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        for entry in client.uploads.list_entries("UP1"):
            print(entry.entry_id, entry.mainfile, entry.parser_name, entry.process_status)
    # --8<-- [end:upload_entries]
    assert lines(capsys) == ["E_relax relax/vasprun.xml parsers/vasp SUCCESS"]


def test_edit(nomad_data, capsys):
    # --8<-- [start:upload_edit]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        change = {"upload_name": "Si PBE relaxation (520 eV)", "coauthors": {"add": ["bob-user-id"]}}
        client.uploads.edit("UP1", metadata=change, verify_only=True)   # check only
        upload = client.uploads.edit("UP1", metadata=change)             # apply
        print(upload.upload_name, upload.coauthors)
    # --8<-- [end:upload_edit]
    assert lines(capsys) == ["Si PBE relaxation (520 eV) ('bob-user-id',)"]


def test_reprocess(nomad_data, capsys):
    # --8<-- [start:upload_reprocess]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        poller = client.uploads.begin_process("UP1")
        print("started:", poller.snapshot.process_status)
        print("finished:", poller.result(timeout=600).process_status)
    # --8<-- [end:upload_reprocess]
    assert lines(capsys) == ["started: PENDING", "finished: SUCCESS"]


def test_stop(nomad_data, capsys):
    # --8<-- [start:upload_stop]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        client.uploads.begin_process("UP1")
        upload = client.uploads.stop_processing("UP1")
        print(upload.process_status, "-", upload.last_status_message)
    # --8<-- [end:upload_stop]
    assert lines(capsys) == ["FAILURE - Process stopped by the user"]


def test_publish(nomad_data, capsys):
    # --8<-- [start:upload_publish]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        upload = client.uploads.begin_publish("UP1", embargo_length=6).result(timeout=600)
        print("published:", upload.published, "| embargo:", upload.embargo_length, "months")
    # --8<-- [end:upload_publish]
    assert lines(capsys) == ["published: True | embargo: 6 months"]


def test_lift_embargo(nomad_data, capsys):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as setup:
        setup.uploads.begin_publish("UP1", embargo_length=6)
    # --8<-- [start:upload_lift_embargo]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        upload = client.uploads.lift_embargo("UP1")
        print("embargo:", upload.with_embargo)
    # --8<-- [end:upload_lift_embargo]
    assert lines(capsys) == ["embargo: False"]


def test_delete(nomad_data, capsys):
    # --8<-- [start:upload_delete]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        scratch = client.uploads.create(files=["notes.md"], upload_name="scratch")
        client.uploads.wait(scratch).result(timeout=600)
        deleted = client.uploads.delete(scratch)
        print(deleted.upload_id, deleted.process_status)
    # --8<-- [end:upload_delete]
    assert lines(capsys) == ["UP2 DELETED"]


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


def test_bundle_export(nomad_data, capsys):
    # --8<-- [start:upload_bundle_export]
    import os
    import zipfile

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        saved = client.uploads.download_bundle("UP1", destination="out/UP1.bundle.zip", include_schemas=True)
        print(sorted(zipfile.ZipFile(saved).namelist())[:3])
    # --8<-- [end:upload_bundle_export]
    assert lines(capsys) == ["['bundle_info.json', 'raw/relax/INCAR', 'raw/relax/KPOINTS']"]


def test_bundle_import(nomad_data, capsys):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as setup:
        setup.uploads.download_bundle("UP1", destination="UP1.bundle.zip")
    # --8<-- [start:upload_bundle_import]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_ADMIN_PAT"])     # an administrator's token
    with NomadClient(credential=credential) as client:
        upload = client.uploads.import_bundle(file="UP1.bundle.zip", embargo_length=0)
        upload = client.uploads.wait(upload).result(timeout=600)
        print(upload.upload_id, upload.upload_name, upload.process_status)
    # --8<-- [end:upload_bundle_import]
    assert lines(capsys) == ["UP2 Si PBE relaxation (imported) SUCCESS"]
