import json
import pickle
from concurrent.futures import ThreadPoolExecutor

import httpx
import numpy as np
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, units
from nomad_python_api.data import ArchiveReference, Section, SectionList, SectionLocator
from nomad_python_api.exceptions import EntryNotFoundError
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.uploads import _operations as upload_ops

ARCHIVES = {
    "E1": {"run": [{"system": [{"atoms": {"positions": [[0.0, 1e-10]]}}, {"atoms": {"positions": [[0.0, 2e-10]]}}],
                    "calculation": [{"system_ref": "#/run/0/system/-1", "energy": {"total": {"value": -1.6e-19}},
                                     "n_scf_iterations": 5, "label": "#hashtag is not a reference"}]}],
           "workflow2": {"tasks": [{"section": "../upload/archive/E2#/workflow2"},
                                   {"section": "../upload/archive/E2#/workflow2"},
                                   {"section": "/uploads/UP9/archive/E9#/run/0"},
                                   {"section": "../upload/raw/schema.archive.yaml#/definitions"},
                                   {"section": "../upload/archive/mainfile/b/INCAR#/x"}],
                         "refs": ["#/run/0", "#/workflow2"]},
           "results": {"properties": {"electronic": {"band_gap": [{"value": 1.6e-19}]}}}},
    "E2": {"workflow2": {"name": "second"}},
    "E3": {"data": {"m_def": "institute.zeiss.Measurement",
                       "instrument": {"theta_x": 12.5},
                       "measurements": [{"value": 42.0}]}},
    "E9": {"run": [{"program": {"name": "other upload"}}]},
    "E4": {"workflow2": {"name": "with bookkeeping"},
           "m_ref_archives": {"../upload/archive/E2": {"workflow2": {"name": "second"}}},
           "a_eln": {"hide": ["x"]},
           "processing_logs": [{"event": "parsed", "level": "INFO"}]},
}


def test_native_section_locator_round_trip(client, server):
    entry = client.data.entry("E1")
    section = entry.run[0].system[0]
    locator = client.data.locator(section)

    assert locator.path == "/run/0/system/0"
    assert locator.identity.entry_id == "E1"
    assert locator.reference().endswith("#/run/0/system/0")
    assert client.data.resolve(locator) is section
    assert SectionLocator.model_validate_json(locator.model_dump_json()) == locator


def test_native_section_context_keeps_identity_and_navigates_without_loading(client, server):
    entry = client.data.entry("E1")
    calculation = entry.run[0].calculation[0]
    node = client.data.context(calculation)

    assert node.value is calculation
    assert node.native is calculation
    assert node.path == "/run/0/calculation/0"
    assert node.entry is entry
    assert node.project.id == "UP1"
    assert node.parent is not None and node.parent.value is entry.run[0]
    assert client.data.resolve(calculation.system_ref) is entry.run[0].system[1]
    assert client.data.resolve(node.reference) is calculation


def test_native_section_context_rejects_non_sections_and_detached_sections(client):
    from runschema.system import System

    with pytest.raises(TypeError, match="native NOMAD MSection"):
        client.data.context({"run": []})
    with pytest.raises(ValueError, match="SDK entry context"):
        client.data.context(System())


def test_locator_rejects_other_deployment(client):
    locator = SectionLocator(
        identity={"deployment": "https://other.example/api/v1", "upload_id": "UP1", "entry_id": "E1"},
        path="/run/0/system/0",
    )
    with pytest.raises(ValueError, match="another NOMAD deployment"):
        client.data.resolve(locator)


def test_entry_at_accepts_fragment_and_absolute_path(client, server):
    entry = client.data.entry("E1")
    assert entry.at("#/run/0/system/0") is entry.at("/run/0/system/0")
    with pytest.raises(ValueError, match="start with"):
        entry.at("run/0/system/0")


def test_entry_at_traverses_unavailable_plugin_mapping(client, server):
    entry = client.data.entry("E3")

    assert entry.at("#/data/instrument/theta_x") == 12.5
    assert entry.at("#/data/measurements/0/value") == 42.0
    with pytest.raises(AttributeError, match="missing"):
        entry.at("#/data/instrument/missing")


def test_entry_find_requires_explicit_branch_and_preserves_native_sections(client, server):
    entry = client.data.entry("E1")
    with pytest.raises(ValueError, match="branch explicitly"):
        entry.find("system")
    found = entry.find("system", branches=("run",))
    assert [section.m_path() for section in found] == ["/run/0/system/0", "/run/0/system/1"]
    assert len(entry.find(type="runschema.calculation.Calculation", branches=("run",))) == 1


def test_data_entries_referencing_accepts_native_section(client, server):
    entry = client.data.entry("E1")
    system = entry.run[0].system[0]
    query = client.data.entries_referencing(system)
    assert query.query["and"][0] == {"entry_references.target_entry_id": "E1"}
    assert query.query["and"][1] == {"entry_references.target_path": "/run/0/system/0"}


def upload(**fields):
    return {"upload_id": "UP1", "upload_name": "Si", "published": False, "process_running": False,
            "process_status": "SUCCESS", "errors": [], "warnings": [], **fields}


@pytest.fixture
def server(nomad_http, monkeypatch):
    monkeypatch.setattr(upload_ops.time, "sleep", lambda seconds: None)
    state = {"calls": [], "upload": upload()}

    def respond(request):
        path = request.url.raw_path.decode().split("/api/v1", 1)[1].split("?", 1)[0]
        body = json.loads(request.content) if request.content and request.headers.get(
            "Content-Type", "").startswith("application/json") else None
        state["calls"].append((request.method, path, body))
        if path.endswith("/archive/query") and path.startswith("/entries/E"):
            entry_id = path.split("/")[2]
            required = body["required"]
            archive = ARCHIVES[entry_id] if required == "*" else {
                k: v for k, v in ARCHIVES[entry_id].items() if k in required}
            return httpx.Response(200, json={"entry_id": entry_id, "data": {
                "entry_id": entry_id, "upload_id": "UP1", "archive": archive}})
        if path == "/entries/archive/query":
            return httpx.Response(200, json={"pagination": {"total": 2}, "data": [
                {"entry_id": e, "upload_id": "UP1", "archive": {
                    "results": {"material": {"chemical_formula_hill": f"X{i}"}}
                }} for i, e in enumerate(["E1", "E2"])]})
        if path == "/entries/E1":
            return httpx.Response(200, json={"entry_id": "E1", "data": {"entry_id": "E1", "upload_id": "UP1",
                                                                        "mainfile": "a/vasprun.xml"}})
        if path.startswith("/uploads/UP1/rawdir/"):
            name = path.rsplit("/", 1)[-1]
            meta = {"name": name, "size": 1, **({"entry_id": "E2"} if name == "vasprun.xml" else {})}
            return httpx.Response(200, json={"path": path, "access": "unpublished", "file_metadata": meta})
        if request.method == "DELETE" and path == "/uploads/UP1":
            return httpx.Response(200, json={"upload_id": "UP1", "data": upload(process_status="DELETED")})
        if path == "/uploads/UP1":
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path == "/uploads/UP1/edit":
            state["upload"] = upload(**body["metadata"])
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path == "/uploads/UP1/action/publish":
            state["upload"] = upload(published=True, with_embargo=True,
                                     embargo_length=int(request.url.params["embargo_length"]))
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path in ("/uploads/UP1/action/lift-embargo",):
            state["upload"] = upload(published=True, with_embargo=False)
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        return httpx.Response(404)

    nomad_http.respond = respond
    return state


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as c:
        yield c


def archive_calls(server):
    return [body["required"] for method, path, body in server["calls"] if path.endswith("/archive/query")]


def test_sections_load_once_per_top_level_name(client, server):
    entry = client.data.entry("E1")
    entry.run[0].calculation[0]
    entry.run[0].system[1]
    entry.results.properties
    assert archive_calls(server) == [{"run": "*"}, {"results": "*"}]
    entry.prefetch("run", "workflow2")
    assert archive_calls(server)[-1] == {"workflow2": "*"}
    entry.prefetch("run")
    assert len(archive_calls(server)) == 3


def test_concurrent_branch_access_is_single_flight(client, server):
    entry = client.data.entry("E1")
    with ThreadPoolExecutor(max_workers=4) as pool:
        values = list(pool.map(lambda _: entry.run[0].system[0].m_path(), range(4)))
    assert values == ["/run/0/system/0"] * 4
    assert archive_calls(server) == [{"run": "*"}]


def test_refresh_invalidates_connected_archive(client, server):
    entry = client.data.entry("E1")
    first = entry.run[0].system[0]
    entry.refresh()
    second = entry.run[0].system[0]
    assert first is not second
    assert archive_calls(server) == [{"run": "*"}, {"run": "*"}]


def test_absent_sections_are_remembered_and_star_completes(client, server):
    entry = client.data.entry("E2")
    assert "data" not in entry.archive and "data" not in entry.archive
    with pytest.raises(AttributeError, match="has no 'data' section"):
        entry.data
    both = {"data": "*", "definitions": "*"}           # data may use classes defined in the same file
    assert archive_calls(server) == [both]
    entry.prefetch("*")
    entry.prefetch("results")
    assert archive_calls(server) == [both, "*"]


def test_refresh_forgets_archive(client, server):
    entry = client.data.entry("E1")
    entry.run
    entry.refresh()
    entry.run
    assert archive_calls(server) == [{"run": "*"}, {"run": "*"}]


def test_values_units_and_paths(client, server):
    entry = client.data.entry("E1")
    calc = entry.run[0].calculation[-1]
    assert isinstance(calc, Section) and calc.m_path() == "/run/0/calculation/0"
    assert isinstance(calc.energy.total.value, units.Quantity)
    assert round(calc.energy.total.value.to("eV").magnitude, 6) == -0.998641
    assert calc.n_scf_iterations == 5
    with pytest.raises(AttributeError):
        calc.label  # unknown wire fields are not added to NOMAD's canonical class
    assert entry.results.properties.electronic.band_gap[0].value.units == units.unit("joule")
    assert np.allclose(entry.run[0].system[1].atoms.positions.to("angstrom").magnitude, [[0.0, 2.0]])
    assert calc["energy"] == calc.energy and hash(calc) == hash(entry.run[0].calculation[0])
    assert calc.m_parent == entry.run[0] and entry.archive.native.m_parent is None
    assert calc.m_path() == "/run/0/calculation/0"


def test_lists(client, server):
    systems = client.data.entry("E1").run[0].system
    assert isinstance(systems, SectionList) and len(systems) == 2
    assert systems[-1].m_path() == "/run/0/system/1" and [s.m_path() for s in systems[0:1]] == ["/run/0/system/0"]
    with pytest.raises(IndexError):
        systems[2]
    with pytest.raises(KeyError):
        systems["atoms"]


def test_m_resolve_and_errors(client, server):
    entry = client.data.entry("E1")
    assert entry.archive.m_resolve("/run/0/system/-1/atoms") == entry.run[0].system[1].atoms
    assert entry.run[0].m_resolve("calculation/0/energy") == entry.run[0].calculation[0].energy
    with pytest.raises(ValueError, match="not a list"):
        entry.archive.m_resolve("run/0/calculation/0/energy/0")
    with pytest.raises(ValueError, match="cannot read"):
        entry.archive.m_resolve("run/0/calculation/0/n_scf_iterations/x")
    assert entry.run[0].program is None                 # defined by the schema, not in the archive
    with pytest.raises(AttributeError, match="calculatoin"):
        entry.run[0].calculatoin


def test_m_to_dict_is_a_copy(client, server):
    atoms = client.data.entry("E1").run[0].system[0].atoms
    copied = atoms.m_to_dict()
    copied["positions"][0][0] = 99
    assert np.allclose(atoms.positions.magnitude, [[0.0, 1e-10]])


def test_references(client, server):
    entry = client.data.entry("E1")
    reference = entry.run[0].calculation[0].system_ref
    assert isinstance(reference, ArchiveReference) and reference.m_proxy_value == "#/run/0/system/-1"
    assert reference.m_proxy_resolve() == entry.run[0].system[1]
    tasks = entry.workflow2.tasks
    assert tasks[0].section.m_proxy_resolve().name == "second"
    assert tasks[1].section.m_proxy_resolve().name == "second"
    assert tasks[2].section.m_proxy_resolve().program.name == "other upload"
    assert client.data.entry("E9").project.id == "UP9"
    with pytest.raises(LookupError, match="not a processed schema entry"):
        tasks[3].section.m_proxy_resolve()
    with pytest.raises(EntryNotFoundError):
        tasks[4].section.m_proxy_resolve()
    with pytest.raises(TypeError):
        pickle.dumps(reference)


def test_resolve_fragment_reference(client, server):
    section = client.data.resolve("nomad:/uploads/UP1/archive/E1#/run/0/system/0")
    assert section == client.data.entry("E1").run[0].system[0]


def test_project_prefetch(client, server):
    entries = list(client.data.project("UP1").entries.prefetch("results"))
    assert [e.results.material.chemical_formula_hill for e in entries] == ["X0", "X1"]
    assert not archive_calls(server)[1:]
    body = next(b for m, p, b in server["calls"] if p == "/entries/archive/query")
    assert body["query"] == {"upload_id": "UP1"} and body["owner"] == "visible"
    with pytest.raises(ValueError, match="Name what to load"):
        next(client.data.project("UP1").entries.prefetch())
    with pytest.raises(ValueError, match="entry by entry"):
        next(client.data.project("UP1").entries.prefetch("*"))


def test_project_changes(client, server):
    project = client.data.project("UP1")
    assert project.rename("Si 2").name == "Si 2"
    with pytest.raises(ValueError, match="nonempty name"):
        project.rename(" ")
    for call, kwargs in ((project.publish, {}), (project.lift_embargo, {}), (project.delete_project, {})):
        with pytest.raises(ValueError, match="Pass confirm=True"):
            call(confirm="yes", **kwargs)
    assert not [c for c in server["calls"] if "/action/" in c[1] or c[0] == "DELETE"]
    assert project.publish(embargo_months=3, confirm=True).metadata.embargo_length == 3
    assert project.lift_embargo(confirm=True).metadata.with_embargo is False
    project.delete_project(confirm=True)
    assert project.metadata.process_status == "DELETED"


def test_sections_are_not_picklable_through_entry(client, server):
    with pytest.raises(TypeError, match="cannot be pickled"):
        pickle.dumps(client.data.entry("E1"))


def test_nomad_bookkeeping_keys_are_not_untyped_data(client, server):
    """``m_ref_archives`` and ``a_`` keys are NOMAD's own; only a real section the model lacks warns."""
    import warnings

    entry = client.data.entry("E4")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        entry.archive.m_load("*")
    messages = [str(w.message) for w in caught]
    assert not any("m_ref_archives" in m or "a_eln" in m for m in messages)
    assert any("processing_logs" in m for m in messages)                 # a section this nomad-lab lacks
    assert entry.archive.workflow2.name == "with bookkeeping"
    assert "m_ref_archives" not in entry.archive and "a_eln" not in entry.archive
    assert "m_ref_archives" not in entry.archive.m_to_dict()
