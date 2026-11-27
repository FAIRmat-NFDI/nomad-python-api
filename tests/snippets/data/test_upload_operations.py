"""CI-tested examples for the upload operations guide (operations layer)."""

import json
from pathlib import Path

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api.uploads import _operations as upload_ops

pytestmark = pytest.mark.snippet
FIXTURES = Path(__file__).parent / "fixtures" / "si_vasp" / "relax"


class FakeNomad:
    """A tiny stateful stand-in for NOMAD's /uploads routes."""

    def __init__(self):
        self.uploads, self.polls = {}, 0

    def data(self, upload_id):
        return {"upload_id": upload_id, "data": self.uploads[upload_id]}

    def __call__(self, request):
        path = request.url.path.split("/api/v1", 1)[1]
        parts = path.strip("/").split("/")
        if request.method == "POST" and path == "/uploads":
            request.read()
            new_id = f"UP{len(self.uploads) + 1}"
            self.uploads[new_id] = {
                "upload_id": new_id, "upload_name": request.url.params.get("upload_name"),
                "main_author": "alice-id", "coauthors": [], "published": False, "embargo_length": 0,
                "process_running": True, "process_status": "PENDING", "errors": [], "warnings": [],
            }
            return httpx.Response(200, json=self.data(new_id))
        upload = self.uploads[parts[1]]
        if request.method == "GET" and len(parts) == 2:
            self.polls += 1
            if self.polls >= 2:
                upload.update(process_running=False, process_status="SUCCESS", entries=1)
            return httpx.Response(200, json=self.data(parts[1]))
        if parts[2:] == ["entries"]:
            return httpx.Response(200, json={
                "pagination": {"total": 1}, "processing_successful": 1, "processing_failed": 0,
                "data": [{"entry_id": "E_relax", "upload_id": "UP1", "mainfile": "vasprun.xml",
                          "parser_name": "parsers/vasp", "process_status": "SUCCESS",
                          "process_running": False, "errors": [], "warnings": []}]})
        if parts[2:] == ["edit"]:
            body = json.loads(request.read())
            if not body.get("verify_only"):
                upload["coauthors"] = upload["coauthors"] + body["metadata"]["coauthors"]["add"]
            return httpx.Response(200, json=self.data(parts[1]))
        if parts[2:] == ["action", "publish"]:
            upload.update(published=True, with_embargo=True,
                          embargo_length=int(request.url.params["embargo_length"]))
            return httpx.Response(200, json=self.data(parts[1]))
        if request.method == "DELETE":
            upload.update(process_status="DELETED")
            return httpx.Response(200, json=self.data(parts[1]))
        return httpx.Response(404)


@pytest.fixture
def nomad(nomad_http, monkeypatch):
    monkeypatch.setenv("NOMAD_PAT", "example-pat")
    monkeypatch.chdir(FIXTURES.parent)
    monkeypatch.setattr(upload_ops.time, "sleep", lambda seconds: None)
    nomad_http.respond = FakeNomad()
    return nomad_http


def test_create_process_and_inspect(nomad, capsys):
    # --8<-- [start:ops_create_and_wait]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))

    # POST /uploads: stream the files, then wait for NOMAD to process them.
    upload = client.uploads.create(
        files=["relax/vasprun.xml", "relax/INCAR", "relax/POSCAR", "relax/KPOINTS"],
        upload_name="Si PBE relaxation",
    )
    print(upload.upload_id, upload.process_status)

    upload = client.uploads.wait(upload).result(timeout=600)
    print(upload.process_status, upload.entries, "entries")

    for entry in client.uploads.list_entries(upload):
        print(entry.mainfile, entry.parser_name, entry.process_status)
    # --8<-- [end:ops_create_and_wait]

    assert capsys.readouterr().out.splitlines() == [
        "UP1 PENDING",
        "SUCCESS 1 entries",
        "vasprun.xml parsers/vasp SUCCESS",
    ]
    client.close()


def test_edit_publish_delete(nomad, capsys):
    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential
    import os

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    upload = client.uploads.create(files=["relax/vasprun.xml"], upload_name="Si PBE relaxation")

    # --8<-- [start:ops_edit_and_publish]
    # POST /uploads/{upload_id}/edit: check first, then apply.
    change = {"coauthors": {"add": ["bob-user-id"]}}
    client.uploads.edit(upload, metadata=change, verify_only=True)
    upload = client.uploads.edit(upload, metadata=change)
    print("coauthors:", upload.coauthors)

    # POST /uploads/{upload_id}/action/publish: irreversible.
    upload = client.uploads.begin_publish(upload, embargo_length=6).result(timeout=600)
    print("published:", upload.published, "embargo:", upload.embargo_length, "months")
    # --8<-- [end:ops_edit_and_publish]

    # --8<-- [start:ops_delete]
    scratch = client.uploads.create(files=["relax/INCAR"], upload_name="scratch")
    deleted = client.uploads.delete(scratch)      # only unpublished, idle uploads
    print("deleted:", deleted.upload_id, deleted.process_status)
    # --8<-- [end:ops_delete]

    assert capsys.readouterr().out.splitlines() == [
        "coauthors: ('bob-user-id',)",
        "published: True embargo: 6 months",
        "deleted: UP2 DELETED",
    ]
    client.close()


def test_scope_guard_for_direct_publishing(nomad, capsys):
    # --8<-- [start:ops_publish_directly_guard]
    import os

    from nomad_python_api import NomadClient, Scope
    from nomad_python_api.exceptions import ScopeNotAllowedError
    from nomad_python_api.identity import BearerTokenCredential

    writer = NomadClient(
        credential=BearerTokenCredential(os.environ["NOMAD_PAT"]),
        enforced_scopes={Scope.UPLOADS_READ, Scope.UPLOADS_WRITE},
    )
    try:
        writer.uploads.create(files=["relax/vasprun.xml"], publish_directly=True)
    except ScopeNotAllowedError as error:
        print(error)
    # --8<-- [end:ops_publish_directly_guard]

    assert "uploads:publish" in capsys.readouterr().out
    writer.close()
