"""Foundation-first data layer: archive slots, injected schemas, validation, and core mode.

Tests that change NOMAD's global model (a plugin's root slot, hidden Central plugins) run
in a subprocess so they cannot leak into other tests.
"""

import json
import subprocess
import sys
import textwrap

import httpx
import numpy as np
import pytest
from nomad.datamodel.data import EntryData
from nomad.datamodel.metainfo.eln import ELNSample
from nomad.metainfo import MEnum, MSection, Quantity, SubSection

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import A, ArchiveFormat, Entry, show_path
from nomad_python_api.data._schemas import archive_file_name
from nomad_python_api.data._validate import check_data_section, check_instance, check_values
from nomad_python_api.exceptions import DataModelMismatchError
from nomad_python_api.identity import BearerTokenCredential


class Peak(MSection):
    position = Quantity(type=float, unit="degree")
    order = Quantity(type=int)


class XRD(EntryData):
    method = Quantity(type=MEnum("XRD", "GIXRD"))
    wavelength = Quantity(type=float, unit="angstrom")
    counts = Quantity(type=np.int64, shape=["*"])
    peaks = SubSection(sub_section=Peak, repeats=True)


ARCHIVES = {
    "E_xrd": {"data": {"m_def": "nomad.datamodel.metainfo.eln.ELNSample", "name": "W-03", "lab_id": "W-03"},
              "results": {"eln": {"lab_ids": ["W-03"]}}},
    "E_link": {"data": {"m_def": "nomad.datamodel.metainfo.eln.ELNSample", "name": "linked"},
               "run": [{"program": {"name": "VASP"}}],
               "workflow2": {"name": "wf", "inputs": [{"name": "sample", "section": "../upload/archive/E_xrd#/data"}]}},
}


@pytest.fixture
def server(nomad_http):
    calls = []

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        body = json.loads(request.content) if request.content else {}
        if path.endswith("/archive/query"):
            entry_id = path.split("/")[2]
            required = body.get("required", "*")
            calls.append((entry_id, required))
            archive = ARCHIVES[entry_id]
            if required != "*":
                archive = {k: v for k, v in archive.items() if k in required}
            return httpx.Response(200, json={"entry_id": entry_id, "data": {
                "entry_id": entry_id, "upload_id": "UP1", "archive": archive}})
        return httpx.Response(404, json={"detail": path})

    nomad_http.respond = respond
    return calls


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


# ── archive slots ────────────────────────────────────────────────────────────
def test_core_slots_are_explicit_and_unknown_names_suggest(client, server):
    entry = Entry("E_xrd", client=client)
    assert entry.data.lab_id == "W-03"
    assert entry.results.eln.lab_ids == ["W-03"]
    with pytest.raises(AttributeError, match="has no 'workflow2' section"):     # absent: message kept
        entry.workflow2
    with pytest.raises(AttributeError, match="Did you mean results"):
        entry.resultz
    assert "results" in dir(entry) and "data" in dir(entry)


def test_private_names_never_load(client, server):
    entry = Entry("E_xrd", client=client)
    for name in ("_repr_html_", "_ipython_display_", "__deepcopy__"):
        assert not hasattr(entry, name)
    assert server == []                                                        # notebook display is safe


def test_section_and_sections_check_the_injected_class(client, server):
    entry = Entry("E_link", client=client)
    assert entry.section("data", schema=ELNSample).name == "linked"
    with pytest.raises(DataModelMismatchError, match="XRD"):
        entry.section("data", schema=XRD)
    with pytest.raises(TypeError, match="repeats"):
        entry.section("run")
    assert len(entry.sections("run")) == 1


def test_references_load_only_the_slot_they_point_into(client, server):
    entry = Entry("E_link", client=client)
    target = entry.workflow2.inputs[0].section            # reference into another entry's data
    assert target.name == "W-03"
    assert ("E_xrd", "*") not in server                   # never the whole target archive
    assert ("E_xrd", {"data": "*", "definitions": "*"}) in server


def test_show_path_lists_steps_and_references(client, server, capsys):
    entry = Entry("E_link", client=client)
    text = show_path(entry.workflow2.inputs[0])
    assert "/workflow2/inputs/0  Link" in text and "section -> ../upload/archive/E_xrd#/data" in text
    resolved = entry.show_path(entry.workflow2.inputs[0], resolve=True)
    assert "=  ELNSample at /data" in resolved


# ── injected schema in archive paths ─────────────────────────────────────────
def test_archive_paths_checked_against_an_injected_schema():
    assert A.data.peeks.path == "data.peeks"                                   # any name under data
    assert A.of(XRD).peaks.position.required == {"data": {"peaks": {"position": "*"}}}
    with pytest.raises(AttributeError, match="Did you mean peaks"):
        A.of(XRD).peeks
    with pytest.raises(TypeError, match="not an EntryData"):
        A.of(Peak)


# ── validation ───────────────────────────────────────────────────────────────
def test_values_strict_by_default():
    problems = check_values(XRD, {"method": "XRF", "wavelength": "1.54", "counts": [1, 2.5],
                                  "peaks": [{"position": 28.4, "order": 1.0, "positon": 1}]})
    text = " | ".join(problems)
    assert "XRD.method: 'XRF' is not one of" in text and "'GIXRD'" in text
    assert "XRD.wavelength: expects float, got str '1.54'" in text
    assert "XRD.counts[1]: expects int" in text
    assert "XRD.peaks[0].order: expects int, got float 1.0" in text
    assert "XRD.peaks[0].positon: no such field (did you mean 'position'?)" in text
    assert check_values(XRD, {"wavelength": "1.54"}, strict=False) == []      # nomad-lab converts
    assert check_values(XRD, {"wavelength": 1, "counts": np.array([1, 2])}) == []


def test_units_must_be_convertible():
    from nomad_python_api import units as u

    assert check_values(XRD, {"wavelength": 0.154 * u.nanometer}) == []
    assert "cannot be converted to angstrom" in check_values(XRD, {"wavelength": 3 * u.kelvin})[0]


def test_unknown_attributes_on_instances():
    xrd = XRD(peaks=[Peak(position=1.0)])
    xrd.wavelenght = 1.5
    xrd.peaks[0].intensity = 2
    problems = check_instance(xrd)
    assert any("wavelenght: no such field in XRD (did you mean 'wavelength'?)" in p for p in problems)
    assert any("intensity: no such field in Peak" in p for p in problems)


def test_data_slot_requires_entry_data():
    assert check_data_section(XRD) is None
    assert "does not derive from EntryData" in check_data_section(Peak)


# ── file names ───────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("name", "fmt", "expected"), [
    ("s5", None, "s5.archive.json"), ("s5", ArchiveFormat.YAML, "s5.archive.yaml"), ("s5", "YAML", "s5.archive.yaml"),
    ("s5.archive.yaml", None, "s5.archive.yaml"), ("s5.archive.json", "json", "s5.archive.json"),
])
def test_archive_file_names(name, fmt, expected):
    assert archive_file_name(name, fmt) == expected


@pytest.mark.parametrize(("name", "fmt", "message"), [
    ("s5.archive.json", ArchiveFormat.YAML, "is a JSON file name"), ("s5.json", None, "named \\*.archive.json"),
    ("raw/s5", None, "without folders"),
])
def test_archive_file_name_errors(name, fmt, message):
    with pytest.raises(ValueError, match=message):
        archive_file_name(name, fmt)


# ── isolated: changes to NOMAD's global model ────────────────────────────────
_FAKE = textwrap.dedent('''
    import json, warnings, httpx
    import nomad_python_api
    ARCHIVE = __ARCHIVE__
    calls = []
    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        body = json.loads(request.content or b"{}")
        calls.append(body.get("required"))
        required = body.get("required", "*")
        archive = ARCHIVE if required == "*" else {k: v for k, v in ARCHIVE.items() if k in required}
        return httpx.Response(200, json={"entry_id": "E1", "data": {"entry_id": "E1", "upload_id": "UP1", "archive": archive}})
    _init = httpx.Client.__init__
    httpx.Client.__init__ = lambda self, *a, **k: _init(self, *a, **{**k, "transport": httpx.MockTransport(respond)})
    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential
    client = NomadClient(credential=BearerTokenCredential("t"))
''')


def _run(code: str, archive: dict) -> str:
    script = _FAKE.replace("__ARCHIVE__", repr(archive)) + textwrap.dedent(code)
    done = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr[-2000:]
    return done.stdout


def test_a_plugin_root_slot_works_like_a_core_slot():
    out = _run('''
        from nomad.metainfo import MSection, Quantity, SubSection, Section, SchemaPackage
        from nomad.datamodel import EntryArchive
        class Rule(MSection):
            weight = Quantity(type=float)
        class WKlogic(MSection):
            title = Quantity(type=str)
            rules = SubSection(sub_section=Rule, repeats=True)
        EntryArchive.m_def.m_add_sub_section(Section.sub_sections, SubSection(name="WKlogic", sub_section=WKlogic.m_def))
        from nomad_python_api.data import A, Entry
        entry = Entry("E1", client=client)
        print(entry.WKlogic.rules[0].weight, entry.section("WKlogic", schema=WKlogic).title)
        print("WKlogic" in dir(entry), A.WKlogic.rules.weight.required)
        try:
            entry.WKlogik
        except AttributeError as error:
            print("typo:", "Did you mean WKlogic" in str(error))
        entry.refresh(); entry.prefetch("*"); print("star:", entry.WKlogic.title, calls[-1])
    ''', {"WKlogic": {"title": "door logic", "rules": [{"weight": 0.7}]}})
    assert out.splitlines() == ["0.7 door logic", "True {'WKlogic': {'rules': {'weight': '*'}}}", "typo: True",
                                "star: door logic *"]


def test_a_slot_without_its_plugin_is_kept_and_reported():
    out = _run('''
        import warnings
        from nomad_python_api.data import Entry
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            value = Entry("E1", client=client).archive.WKlogic
        print(value["title"], any("'WKlogic' is not defined by the models installed here" in str(w.message)
                                  for w in caught))
    ''', {"WKlogic": {"title": "door logic"}})
    assert out.splitlines() == ["door logic True"]


def test_core_mode_without_central_plugins():
    out = _run('''
        import sys
        import importlib.metadata as metadata
        BLOCKED = ("runschema", "simulationworkflowschema", "nomad_simulations")
        for name in BLOCKED:
            sys.modules[name] = None                       # as if not installed ([core]) ...
        _entry_points = metadata.entry_points
        def entry_points(**kwargs):                        # ... and without their plugin entry points
            found = _entry_points(**kwargs)
            return metadata.EntryPoints(e for e in found if e.value.split(".")[0].split(":")[0] not in BLOCKED)
        metadata.entry_points = entry_points
        from nomad.datamodel import EntryArchive
        from nomad.datamodel.data import EntryData
        from nomad.metainfo import Quantity
        from nomad_python_api.data import Entry
        class LabSample(EntryData):
            sample_id = Quantity(type=str)
        entry = Entry.get("E1", client=client, schema=LabSample)
        print("run" in EntryArchive.m_def.all_sub_sections, entry.data.sample_id, isinstance(entry.data, LabSample))
        try:
            entry.run
        except AttributeError as error:
            print("run:", "nomad-python-api[data]" in str(error))
        print(sorted(m for m in sys.modules if m.split(".")[0] in ("runschema", "simulationworkflowschema",
                                                                     "nomad_simulations") and sys.modules[m]))
    ''', {"data": {"m_def": "__main__.LabSample", "sample_id": "S-1"}})
    assert out.splitlines() == ["False S-1 True", "run: True", "[]"]


# ── writing references ───────────────────────────────────────────────────────
def test_new_data_writes_references_nomad_can_resolve(client, server):
    from nomad.metainfo import Reference, SectionProxy

    from nomad_python_api.data._schemas import _data_values

    class Scan(EntryData):
        peaks = SubSection(sub_section=Peak, repeats=True)
        best = Quantity(type=Reference(SectionProxy("Peak")))
        sample = Quantity(type=Reference(ELNSample.m_def))

    sample = Entry("E_xrd", client=client).data               # a connected section of another entry
    scan = Scan(peaks=[Peak(position=1.0), Peak(position=2.0)], sample=sample)
    scan.best = scan.peaks[1]

    class _Registry:
        def reference_for(self, cls, *, relative_to=None):
            return None                                               # no schema-file classes here

    class _Project:
        id = "UP1"
        _data = type("_Data", (), {"_schemas": _Registry()})()

    values = _data_values(scan, _Project())
    assert values["best"] == "/data/peaks/1"                          # not "/peaks/1"
    assert values["sample"] == "../upload/archive/E_xrd#/data"        # not "/data" (the new entry itself)
    assert scan.m_parent is None                                      # your section is not moved


def test_a_just_processed_file_is_looked_up_again(monkeypatch):
    """Central can answer 404 for a file right after processing it; the lookup settles first."""
    from types import SimpleNamespace

    from nomad_python_api.data import _schemas
    from nomad_python_api.exceptions import RawFileNotFoundError

    monkeypatch.setattr(_schemas.time, "sleep", lambda seconds: None)
    answers = iter([RawFileNotFoundError("raw.get_rawdir", 404), SimpleNamespace(entry=None),
                    SimpleNamespace(entry="E-ready")])

    class Project:
        files = SimpleNamespace(refresh=lambda: None)

        def __getitem__(self, path):
            answer = next(answers)
            if isinstance(answer, Exception):
                raise answer
            return answer

    assert _schemas._processed_entry(Project(), "lab.archive.json") == "E-ready"

    class Missing(Project):
        def __getitem__(self, path):
            raise RawFileNotFoundError("raw.get_rawdir", 404)

    with pytest.raises(RawFileNotFoundError):
        _schemas._processed_entry(Missing(), "lab.archive.json")


@pytest.mark.parametrize(("reference", "upload", "path"), [
    ("../upload/raw/lab.archive.json#/definitions/section_definitions/0", None, "lab.archive.json"),
    ("../uploads/UP1/raw/sub/lab.archive.json#/definitions/section_definitions/0", "UP1", "sub/lab.archive.json"),
    # what NOMAD's processing writes back into the data (seen on Central)
    ("../upload/zuE4tdA5RMq1OKrDP47uMw/raw/lab.archive.json#/definitions/section_definitions/2",
     "zuE4tdA5RMq1OKrDP47uMw", "lab.archive.json"),
])
def test_schema_file_references_in_every_nomad_form(reference, upload, path):
    from nomad_python_api.data._schemas import CUSTOM_REF, is_custom_reference

    match = CUSTOM_REF.match(reference)
    assert match and (match["upload"], match["path"]) == (upload, path) and is_custom_reference(reference)
    assert not is_custom_reference("../upload/archive/E1#/data") and not is_custom_reference("nomad.datamodel.X")
