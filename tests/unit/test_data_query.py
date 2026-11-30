import json
from datetime import datetime, timezone

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, units
from nomad_python_api.data import Condition, F, Table, field
from nomad_python_api.identity import BearerTokenCredential
from nomad.datamodel.metainfo.basesections import v1 as basesections

HITS = [{"entry_id": f"E{i}", "upload_id": "UP1", "mainfile": f"m{i}", "entry_type": "SinglePoint",
         "results": {"properties": {"electronic": {"band_gap": [{"value": 1.6e-19 * i}]}}}} for i in range(1, 4)]


@pytest.fixture
def server(nomad_http):
    bodies = []

    def respond(request):
        body = json.loads(request.content)
        bodies.append(body)
        if body.get("aggregations"):
            return httpx.Response(200, json={"pagination": {"total": 3}, "data": [], "aggregations": {
                "counts": {"terms": {"data": [{"value": "SinglePoint", "count": 3}]}}}})
        size = (body.get("pagination") or {}).get("page_size", 10)
        return httpx.Response(200, json={"pagination": {"total": 3}, "data": HITS[:size] if size else []})

    nomad_http.respond = respond
    return bodies


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as c:
        yield c


def test_fields_validate_and_describe():
    assert field("results.material.elements").path == F.results.material.elements.path
    with pytest.raises(AttributeError, match="Did you mean material"):
        F.results.materials
    with pytest.raises(AttributeError, match="is a quantity"):
        F.entry_id.more
    with pytest.raises(TypeError, match="is a section"):
        F.results.material == "x"
    with pytest.raises(TypeError, match="cannot be used as booleans"):
        bool(F.entry_id)
    with pytest.raises(ValueError, match="Did you mean DFT"):
        F.results.method.method_name.isin(["DFT", "DTF"])
    assert "material" in dir(F.results) and "elements" in dir(F.results.material)
    assert hash(F.results.material) == hash(field("results.material"))
    with pytest.raises(Exception):
        F.results.properties.electronic.band_gap.value.to("not_a_unit")


def test_conditions_and_values():
    gap = F.results.properties.electronic.band_gap.value
    assert (gap > units.Quantity(1, "eV")).query == {gap.path: {"gt": pytest.approx(1.602176634e-19)}}
    assert (gap <= 2e-19).query == {gap.path: {"lte": 2e-19}}
    stamp = datetime(2026, 1, 1, tzinfo=timezone.utc)
    assert (F.upload_create_time >= stamp).query == {"upload_create_time": {"gte": "2026-01-01T00:00:00+00:00"}}
    a, b = F.entry_type == "A", F.entry_type != "B"
    assert b.query == {"not": {"entry_type": "B"}}
    assert (a & b).query == {"and": [a.query, b.query]} and (a | b).query == {"or": [a.query, b.query]}
    assert F.results.material.elements.excludes(["O"]).query == {"results.material.elements": {"none": ["O"]}}
    assert F.results.material.elements.contains_all(["Si", "O"]).query["results.material.elements"] == {"all": ["Si", "O"]}
    with pytest.raises(TypeError, match="list of values"):
        F.entry_type.isin("Si")
    with pytest.raises(TypeError, match="not with 'and'"):
        bool(a)
    with pytest.raises(TypeError):
        a & "x"


def test_query_request_body(client, server):
    query = (client.data.entries.filter(F.entry_type == "SinglePoint", upload_id="UP1")
             .sort_by(F.entry_create_time, descending=True).limit(2).page_size(5))
    assert [e.id for e in query] == ["E1", "E2"]
    body = server[-1]
    assert body["owner"] == "visible"
    assert body["query"] == {"and": [{"entry_type": "SinglePoint"}, {"upload_id": "UP1"}]}
    assert body["pagination"] == {"page_size": 5, "order_by": "entry_create_time", "order": "desc"}
    assert body["required"] == {"include": ["entry_id", "upload_id", "mainfile"]}
    assert query.as_rest_request()["json"]["query"] == body["query"]
    assert client.data.entries.query == {}
    with pytest.raises(ValueError):
        query.limit(-1)
    with pytest.raises(ValueError):
        query.page_size(0)


def test_counts_values_and_tables(client, server):
    query = client.data.entries.filter(F.entry_type == "SinglePoint")
    assert query.count() == 3 and query.limit(2).count() == 2
    assert server[-1]["pagination"] == {"page_size": 0}
    assert query.count_by(F.entry_type, size=5) == {"SinglePoint": 3}
    assert server[-1]["aggregations"] == {"counts": {"terms": {"quantity": "entry_type", "size": 5}}}
    gaps = query.get_values(F.results.properties.electronic.band_gap.value.to("eV"))
    assert [[round(g, 6) for g in entry] for entry in gaps] == [[0.998641], [1.997283], [2.995924]]
    table = query.to_table(F.entry_type, gap=F.results.properties.electronic.band_gap.value)
    assert isinstance(table, Table) and table.columns == ["entry_id", "entry_type", "gap"] and len(table) == 3
    assert table.column("entry_type") == ["SinglePoint"] * 3
    assert "E1" in repr(table) and "J" in repr(table)


def test_local_predicates_and_picks(client, server):
    query = client.data.entries.where(lambda e: e.id != "E1")
    assert [e.id for e in query] == ["E2", "E3"] and query.count() == 2
    assert server[-1]["pagination"]["page_size"] == 50 and "limit" not in server[-1]
    assert query.first().id == "E2" and [e.id for e in query.limit(1)] == ["E2"]
    assert client.data.entries.with_lowest(F.entry_create_time).id == "E1"
    assert [e.id for e in client.data.entries.with_highest(F.entry_create_time, count=2)] == ["E1", "E2"]
    assert server[-1]["pagination"]["order"] == "desc"
    assert "1 local filters" in repr(query)


def test_of_type_forms(client):
    by_class = client.data.entries.of_type(basesections.Activity).query
    assert by_class == {"section_defs.definition_qualified_name": "nomad.datamodel.metainfo.basesections.v1.Activity"}
    assert client.data.entries.of_type(basesections.Activity.m_def).query == by_class
    assert client.data.entries.of_type("nomad.datamodel.metainfo.basesections.v1.Activity").query == by_class
    assert client.data.entries.of_type("my.custom.Thing").query == {
        "section_defs.definition_qualified_name": "my.custom.Thing"}
    with pytest.raises(TypeError):
        client.data.entries.of_type(int)
    with pytest.raises(TypeError):
        client.data.entries.of_type(3)


def test_project_scope_and_owner(client):
    assert client.data.project("UP1").entries.query.query == {"upload_id": "UP1"}
    assert client.data.project("UP1").entries.filter(entry_type="X").query == {
        "and": [{"upload_id": "UP1"}, {"entry_type": "X"}]}
    assert client.data.search(owner="public").as_rest_request()["json"]["owner"] == "public"


def test_table_exports(tmp_path, monkeypatch):
    table = Table(["a", "b"], [(1, 2.5), (None, [1.0, 2.0])])
    assert table.to_dicts() == [{"a": 1, "b": 2.5}, {"a": None, "b": [1.0, 2.0]}]
    assert table.to_csv(tmp_path / "t.csv").read_text().splitlines() == ["a,b", "1,2.5", ",\"[1, 2]\""]
    with pytest.raises(FileExistsError):
        table.to_csv(tmp_path / "t.csv")
    table.to_csv(tmp_path / "t.csv", replace_existing=True)
    import builtins

    real_import = builtins.__import__
    monkeypatch.setattr(builtins, "__import__", lambda name, *a, **k: (_ for _ in ()).throw(ImportError())
                        if name == "pandas" else real_import(name, *a, **k))
    with pytest.raises(ImportError, match="pip install pandas"):
        table.to_pandas()


def test_condition_type():
    assert isinstance(F.entry_type == "x", Condition)
