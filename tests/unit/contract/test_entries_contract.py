"""Every entry operation sends only documented routes, parameters, and body fields."""

import httpx

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.entries import _operations as entry_ops
from nomad_python_api.identity import BearerTokenCredential

META = {"entry_id": "E1"}
ARCHIVE = {"entry_id": "E1", "archive": {}}


def test_entry_operations_match_the_openapi_contract(nomad_http, contract, tmp_path):
    def respond(request):
        path = request.url.path
        if path.endswith("/download/query") or path.endswith("/raw/query") or "/raw" in path and "rawdir" not in path \
                or path.endswith("/archive/download"):
            return httpx.Response(200, content=b"zip")
        if path.endswith("/rawdir"):
            return httpx.Response(200, json={"entry_id": "E1", "data": {"entry_id": "E1", "files": []}})
        if path.endswith("/rawdir/query"):
            return httpx.Response(200, json={"pagination": {"total": 0}, "data": []})
        if path.endswith("/E1/archive/query"):
            return httpx.Response(200, json={"entry_id": "E1", "data": ARCHIVE})
        if path.endswith("/archive/query"):
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [ARCHIVE]})
        if "/systems/" in path:
            return httpx.Response(200, content=b"data_Si2\n")
        if path.endswith("/suggestions"):
            return httpx.Response(200, json={"results.material.elements": [{"value": "Si", "weight": 1.0}]})
        if path.endswith("/apps/search-quantities"):
            return httpx.Response(200, json=[{"quantity": "entry_type"}])
        if path.endswith("/edit"):
            return httpx.Response(200, json={"verify_only": True})
        if path.endswith("/query"):
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [META]})
        return httpx.Response(200, json={"entry_id": "E1", "data": META})

    nomad_http.respond = respond
    with NomadClient(credential=BearerTokenCredential("t")) as client:
        e = client.entries
        e.query(owner="visible", query={"upload_id": "UP1"}, pagination={"page_size": 5},
                required={"include": ["entry_id"]}, aggregations={})
        list(e.iter_query(owner="visible", page_size=5, order_by="entry_id", order="asc"))
        e.get("E1", include=["entry_id"], exclude=["files"])
        e.edit(metadata={"comment": "x"}, owner="user", query={"upload_id": "UP1"}, entries_key="entry_id",
               verify_only=True)
        e.get_archive("E1", required={"results": "*"})
        e.query_archives(required={"results": "*"}, owner="visible", query={}, pagination={"page_size": 5})
        e.download_archive("E1", destination=tmp_path / "a.json")
        e.download_archives(destination=tmp_path / "a.zip", owner="visible", query={}, required="*",
                            files={"compress": True})
        e.get_raw_files("E1")
        list(e.iter_raw_files(owner="visible", page_size=5))
        e.download_raw("E1", destination=tmp_path / "r.zip", compress=True, glob_pattern="*",
                       re_pattern=".*", include_files=["OUTCAR"])
        e.download_raw_file("E1", "OUTCAR", destination=tmp_path / "OUTCAR", offset=0, length=3, decompress=False)
        e.download_raw_query(destination=tmp_path / "q.zip", owner="visible", query={}, files={"compress": True})
        assert e.get_system("E1", path="run/0/system/-1", format="xyz", wrap_mode="wrap") == b"data_Si2\n"
        e.download_system("E1", path="results/material/topology/0", destination=tmp_path / "s.cif")
        assert e.get_suggestions(quantities=["results.material.elements"], input="S") == {
            "results.material.elements": ["Si"]}
        assert e.search_quantities(input="entry", aggregatable=True)[0].quantity == "entry_type"

    routes = {(r.method, contract.check(r)) for r in nomad_http.requests}
    assert {(op.method, op.path) for op in entry_ops._OPS.values()} <= routes
