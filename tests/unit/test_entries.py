import json

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.exceptions import (
    DataWriteOutcomeUnknownError, EntryNotFoundError, EntryRequestError, InvalidResponseError,
)
from nomad_python_api.identity import BearerTokenCredential

META = {"entry_id": "E1", "upload_id": "UP1", "mainfile": "relax/vasprun.xml",
        "results": {"material": {"elements": ["Si"], "chemical_formula_hill": "Si2"}}}
ARCHIVE = {"entry_id": "E1", "upload_id": "UP1", "parser_name": "parsers/vasp",
           "archive": {"results": {"material": {"chemical_formula_hill": "Si2"}}}}


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def bodies(nomad_http):
    return [json.loads(r.read()) if r.method == "POST" else None for r in nomad_http.requests]


def test_query_sends_rest_body_and_parses_page(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={
        "owner": "visible", "pagination": {"total": 1, "page_size": 10}, "data": [META],
        "aggregations": {"elements": {"terms": {"data": [{"value": "Si", "count": 1}]}}}, "es_query": {"x": 1}})
    page = client.entries.query(owner="visible", query={"results.material.elements": ["Si"]},
                                required={"include": ["entry_id", "results.material"]},
                                aggregations={"elements": {"terms": {"quantity": "results.material.elements"}}})
    assert page.data[0]["mainfile"] == "relax/vasprun.xml" and page.aggregations["elements"]
    assert bodies(nomad_http)[0] == {
        "owner": "visible", "query": {"results.material.elements": ["Si"]},
        "required": {"include": ["entry_id", "results.material"]},
        "aggregations": {"elements": {"terms": {"quantity": "results.material.elements"}}}}
    with pytest.raises(ValueError, match="owner must be one of"):
        client.entries.query(owner="everyone")


def test_owner_is_left_to_nomad_when_omitted(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={"pagination": {"total": 0}, "data": []})
    client.entries.query()
    assert bodies(nomad_http)[0] == {}                                 # NOMAD then uses owner="public"


def test_iter_query_follows_body_cursor(client, nomad_http):
    def respond(request):
        cursor = (json.loads(request.read()).get("pagination") or {}).get("page_after_value")
        nxt, ids = {None: ("c1", ["E1", "E2"]), "c1": (None, ["E3"])}[cursor]
        return httpx.Response(200, json={"pagination": {"total": 3, "next_page_after_value": nxt},
                                         "data": [dict(META, entry_id=i) for i in ids]})

    nomad_http.respond = respond
    found = [m["entry_id"] for m in client.entries.iter_query(owner="user", page_size=2, order_by="entry_id")]
    assert found == ["E1", "E2", "E3"]
    sent = bodies(nomad_http)
    assert sent[0]["pagination"] == {"page_size": 2, "order_by": "entry_id"}
    assert sent[1]["pagination"] == {"page_size": 2, "order_by": "entry_id", "page_after_value": "c1"}
    assert [m["entry_id"] for m in client.entries.iter_query(limit=1)] == ["E1"]


def test_repeated_cursor_stops(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={"pagination": {"total": 9, "next_page_after_value": "same"},
                                                             "data": [META]})
    with pytest.raises(InvalidResponseError, match="repeated continuation token"):
        list(client.entries.iter_query())


def test_get_metadata_and_not_found(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={"entry_id": "E1", "data": META})
    result = client.entries.get("E1", include=["entry_id", "mainfile"])
    assert result.data["mainfile"] == "relax/vasprun.xml"
    assert nomad_http.requests[0].url.params.get_list("include") == ["entry_id", "mainfile"]
    nomad_http.respond = lambda r: httpx.Response(404)
    with pytest.raises(EntryNotFoundError):
        client.entries.get("E404")
    with pytest.raises(ValueError):
        client.entries.get("../E1")


def test_archive_requires_an_explicit_selection(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={"entry_id": "E1", "data": ARCHIVE})
    archive = client.entries.get_archive("E1", required={"results": {"material": "*"}})
    assert archive.archive["results"]["material"]["chemical_formula_hill"] == "Si2"
    assert bodies(nomad_http)[0] == {"required": {"results": {"material": "*"}}}
    client.entries.get_archive("E1", required="*")                   # explicit whole archive
    with pytest.raises(TypeError):
        client.entries.get_archive("E1")                            # no implicit whole archive
    with pytest.raises(ValueError, match="select archive sections"):
        client.entries.get_archive("E1", required="results")


def test_archive_response_limit(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={"entry_id": "E1", "data": ARCHIVE})
    with pytest.raises(InvalidResponseError, match="size limit"):
        client.entries.get_archive("E1", required="*", max_response_bytes=10)


def test_iter_archives_and_bad_requests(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={"pagination": {"total": 1}, "data": [ARCHIVE]})
    items = list(client.entries.iter_archives(required={"results": "*"}, owner="visible", page_size=50))
    assert items[0].parser_name == "parsers/vasp"
    assert bodies(nomad_http)[0] == {"owner": "visible", "required": {"results": "*"}, "pagination": {"page_size": 50}}
    nomad_http.respond = lambda r: httpx.Response(422, json={"detail": "bad query"})
    with pytest.raises(EntryRequestError):
        client.entries.query_archives(required={"results": "*"}, query={"nope": 1})


def test_edit_needs_a_selection_and_maps_outcomes(client, nomad_http):
    with pytest.raises(ValueError, match="query= or entries="):
        client.entries.edit(metadata={"comment": "x"})
    nomad_http.respond = lambda r: httpx.Response(200, json={
        "owner": "visible", "query": {"entry_id": {"any": ["E1"]}},
        "metadata": {"comment": "PBE"}, "entries": {}, "verify_only": True,
    })
    result = client.entries.edit(metadata={"comment": "PBE"}, entries=["E1"], verify_only=True)
    assert result.verify_only and bodies(nomad_http)[0] == {
        "owner": "visible", "query": {"entry_id": {"any": ["E1"]}},
        "metadata": {"comment": "PBE"}, "verify_only": True}
    nomad_http.requests.clear()
    with pytest.raises(ValueError, match="owner must be one of"):
        client.entries.edit(metadata={"comment": "PBE"}, entries=["E1"], owner="", verify_only=True)
    assert nomad_http.requests == []
    nomad_http.respond = lambda r: httpx.Response(502)
    with pytest.raises(DataWriteOutcomeUnknownError):
        client.entries.edit(metadata={"comment": "PBE"}, entries=["E1"])


def test_downloads_and_raw_files(client, nomad_http, tmp_path):
    def respond(request):
        if request.url.path.endswith("/rawdir"):
            return httpx.Response(200, json={"entry_id": "E1", "data": {
                "entry_id": "E1", "upload_id": "UP1", "mainfile": "relax/vasprun.xml",
                "files": [{"path": "relax/vasprun.xml", "size": 514}, {"path": "relax/OUTCAR", "size": 9}]}})
        return httpx.Response(200, content=b'{"results": {}}')

    nomad_http.respond = respond
    assert [f.path for f in client.entries.get_raw_files("E1").files] == ["relax/vasprun.xml", "relax/OUTCAR"]
    saved = client.entries.download_archive("E1", destination=tmp_path / "E1.json")
    assert saved.read_bytes() == b'{"results": {}}'
    client.entries.download_raw_file("E1", "OUTCAR", destination=tmp_path / "OUTCAR", offset=0, length=4)
    assert nomad_http.requests[-1].url.raw_path.decode().endswith("/entries/E1/raw/OUTCAR?offset=0&length=4")
    client.entries.download_archives(destination=tmp_path / "all.zip", owner="visible",
                                     query={"upload_id": "UP1"}, required={"results": "*"})
    assert json.loads(nomad_http.requests[-1].read()) == {"owner": "visible", "query": {"upload_id": "UP1"},
                                                          "required": {"results": "*"}}
    nomad_http.respond = lambda r: httpx.Response(404)
    with pytest.raises(EntryNotFoundError):
        client.entries.download_raw("E404", destination=tmp_path / "x.zip")
    assert not (tmp_path / "x.zip").exists()
