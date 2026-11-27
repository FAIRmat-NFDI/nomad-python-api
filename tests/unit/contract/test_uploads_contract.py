"""Every upload operation sends only documented routes, parameters, and body fields."""

import httpx

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.uploads import _operations as upload_ops

UPLOAD = {"upload_id": "UP1", "process_status": "SUCCESS", "process_running": False}
ENTRY = {"entry_id": "E1", "upload_id": "UP1", "mainfile": "a.xml"}


def test_upload_operations_match_the_openapi_contract(nomad_http, contract, tmp_path, monkeypatch):
    def respond(request):
        if request.url.path.endswith("/entries/E1"):
            return httpx.Response(200, json={"data": ENTRY})
        if request.url.path.endswith("/entries"):
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [ENTRY]})
        if request.method == "GET" and request.url.path.endswith("/uploads"):
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [UPLOAD]})
        return httpx.Response(200, json={"upload_id": "UP1", "data": UPLOAD})

    nomad_http.respond = respond
    monkeypatch.setattr(upload_ops.time, "sleep", lambda s: None)
    (tmp_path / "INCAR").write_text("x")
    with NomadClient(credential=BearerTokenCredential("t")) as client:
        ops = client.uploads
        list(ops.list(is_published=False, roles=["main_author"], upload_name="Si", page_size=10))
        ops.get("UP1")
        ops.create(files=[tmp_path / "INCAR"], upload_name="Si", embargo_length=3, publish_directly=True)
        ops.edit("UP1", metadata={"upload_name": "Si"}, verify_only=True, entries=["E1"])
        ops.begin_process("UP1").result(timeout=5)
        ops.stop_processing("UP1")
        ops.begin_publish("UP1", embargo_length=6).result(timeout=5)
        ops.lift_embargo("UP1")
        ops.delete("UP1")
        list(ops.list_entries("UP1", page_size=5))
        ops.get_entry("UP1", "E1")

    routes = {(r.method, contract.check(r)) for r in nomad_http.requests}
    bundles = {"download_bundle", "import_bundle"}            # covered by test_datasets_metainfo_contract
    assert {(op.method, op.path) for name, op in upload_ops._OPS.items() if name not in bundles} <= routes
