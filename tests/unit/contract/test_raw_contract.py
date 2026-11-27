"""Every raw-file operation sends only documented routes, parameters, and body fields."""

import httpx

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.raw import _operations as raw_ops

UPLOAD = {"upload_id": "UP1", "process_status": "SUCCESS", "process_running": False}


def test_raw_operations_match_the_openapi_contract(nomad_http, contract, tmp_path):
    def respond(request):
        path = request.url.path
        if "/rawdir/" in path:
            return httpx.Response(200, json={"path": "relax", "access": "unpublished",
                                             "directory_metadata": {"name": "relax", "content": []}})
        if request.method == "GET":
            return httpx.Response(200, content=b"bytes")
        request.read()
        return httpx.Response(200, json={"upload_id": "UP1", "data": UPLOAD})

    nomad_http.respond = respond
    (tmp_path / "INCAR").write_text("x")
    with NomadClient(credential=BearerTokenCredential("t")) as client:
        raw = client.raw
        raw.get_rawdir("UP1", "relax", include_entry_info=True, page_size=5)
        list(raw.list_dir("UP1", "relax", page_size=5))
        raw.read_bytes("UP1", "relax/INCAR", offset=0, length=3, decompress=False)
        raw.download("UP1", "relax", destination=tmp_path / "r.zip", compress=True, glob_pattern="*",
                     re_pattern=".*", include_files=["INCAR"])
        raw.download_upload("UP1", destination=tmp_path / "all.zip")
        raw.upload_files("UP1", files=[tmp_path / "INCAR"], path="relax", overwrite_if_exists=False,
                         auto_decompress=False, trigger_processing=False)
        raw.delete("UP1", "relax/INCAR", trigger_processing=False)
        raw.create_dir("UP1", "notes")

    routes = {(r.method, contract.check(r)) for r in nomad_http.requests}
    assert {(op.method, op.path) for op in raw_ops._OPS.values()} <= routes
