"""Executable examples for "Foundation and your models".

The stand-in Oasis plugins live in ``fixtures/oasis_plugins`` (``zeiss_lab``: NOMAD
concepts; ``sim_lab``: Central plugin subclasses; ``wk_lab``: metamodel only).
"""

import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

PLUGINS = Path(__file__).parent / "fixtures" / "oasis_plugins"
sys.path.insert(0, str(PLUGINS))

pytestmark = pytest.mark.snippet


@pytest.fixture
def installed_plugins(monkeypatch):
    """Treat the stand-in plugins as pip-installed (NOMAD imports them by name)."""
    from nomad_python_api.data import _schemas

    real = _schemas._importable
    monkeypatch.setattr(_schemas, "_importable",
                        lambda cls: cls.__module__.split(".")[0] in ("zeiss_lab", "sim_lab", "wk_lab") or real(cls))


def test_core_concept_models(capsys):
    # --8<-- [start:found_zeiss_build]
    from zeiss_lab.schema import Anneal, XRDMeasurement, Peak, ZeissSample
    from nomad.datamodel.metainfo.basesections import Activity, Entity
    from nomad_python_api.schema import normalize

    sample = ZeissSample(name="Wafer W-03", thickness=120.0, substrate="Si")
    anneal = Anneal(name="Anneal W-03", temperature=673.0, duration=30.0)
    xrd = XRDMeasurement(name="XRD W-03", peaks=[Peak(position=28.44), Peak(position=47.30)])

    normalize(anneal)            # the normalizers NOMAD runs on the Oasis, run locally
    normalize(xrd)

    print(isinstance(sample, Entity), isinstance(xrd, Activity))
    print(anneal.thermal_budget)
    print([f"{peak.d_spacing:.4f~P}" for peak in xrd.peaks])
    # --8<-- [end:found_zeiss_build]

    assert capsys.readouterr().out.splitlines() == [
        "True True", "20190.0 kelvin * minute", "['3.1358 Å', '1.9202 Å']"]


def test_core_concept_models_with_the_sdk(client, installed_plugins, capsys):
    # --8<-- [start:found_zeiss_sdk]
    from zeiss_lab.schema import Peak, XRDMeasurement, ZeissSample
    from nomad.datamodel.metainfo.basesections import Measurement
    from nomad_python_api.data import Entry, Project

    project = Project("UP1", client=client)
    sample_entry = Entry.create(
        project=project,
        data=ZeissSample(name="Wafer W-03", thickness=120.0, substrate="Si"),
        file_name="wafer_w03",
    )
    xrd_entry = Entry.create(
        project=project,
        data=XRDMeasurement(
            name="XRD W-03",
            sample=sample_entry.data,        # a reference to the other entry
            peaks=[Peak(position=28.44), Peak(position=47.30)],
        ),
        file_name="xrd_w03",
    )

    xrd = Entry.get(xrd_entry.id, client=client, schema=XRDMeasurement).data
    print(xrd.sample.name, xrd.sample.thickness)              # follows the reference
    print(len(xrd_entry.find(type=Measurement, branches=("data",))))   # the peaks, by core concept
    # --8<-- [end:found_zeiss_sdk]

    assert capsys.readouterr().out.splitlines() == ["Wafer W-03 120.0 nanometer", "2"]


def test_plugin_subclass_models(capsys):
    # --8<-- [start:found_sim]
    from sim_lab.schema import Calc2, Run2
    from nomad.datamodel import EntryArchive
    from runschema.calculation import Calculation
    from runschema.run import Run

    archive = EntryArchive.m_from_dict({"run": [{          # as NOMAD returns it
        "m_def": "sim_lab.schema.Run2",
        "convergence": [{"threshold": 1e-24, "reached": True}],
        "calculation": [{"m_def": "sim_lab.schema.Calc2", "lab_tag": "relax-1"}],
    }]})
    run = archive.run[0]
    print(type(run).__name__, isinstance(run, Run), run.convergence[0].reached)
    calc = run.calculation[0]
    print(type(calc).__name__, isinstance(calc, Calculation), calc.lab_tag)
    # --8<-- [end:found_sim]

    assert capsys.readouterr().out.splitlines() == ["Run2 True True", "Calc2 True relax-1"]


def test_dependency_injection(client, capsys):
    # --8<-- [start:found_di]
    from typing import TypeVar

    from nomad.datamodel.data import EntryData
    from nomad_python_api import NomadClient
    from nomad_python_api.data import Entry

    T = TypeVar("T")

    def load(entry_id: str, client: NomadClient, schema: type[T]) -> T:
        """The caller injects the schema; the result is checked and typed by it."""
        return Entry.get(entry_id, client=client, schema=schema).data

    sample = load("E_sample", client, EntryData)
    print(type(sample).__name__)
    # --8<-- [end:found_di]

    assert capsys.readouterr().out.splitlines()[-1]


_WK_PRELUDE = textwrap.dedent('''
    import json, sys, httpx
    sys.path.insert(0, {plugins!r})
    import nomad_python_api
    ARCHIVES = {{
        "E_wk": {{"WKlogic": {{"title": "door logic",
                               "methods": [{{"formula": "a*x+b", "parameters": [1.0, 0.5]}}],
                               "chains": [{{"target": "../upload/archive/E_wk2#/WKlogic/methods/0", "weight": 0.7}}]}}}},
        "E_wk2": {{"WKlogic": {{"title": "shared methods", "methods": [{{"formula": "exp(-t/tau)"}}]}}}},
    }}
    def respond(request):
        entry_id = request.url.path.split("/entries/", 1)[1].split("/", 1)[0]
        required = json.loads(request.content or b"{{}}").get("required", "*")
        archive = ARCHIVES[entry_id]
        archive = archive if required == "*" else {{k: v for k, v in archive.items() if k in required}}
        return httpx.Response(200, json={{"entry_id": entry_id, "data": {{"entry_id": entry_id, "upload_id": "UPW",
                                                                        "archive": archive}}}})
    _init = httpx.Client.__init__
    httpx.Client.__init__ = lambda self, *a, **k: _init(self, *a, **{{**k, "transport": httpx.MockTransport(respond)}})
    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential
    client = NomadClient(credential=BearerTokenCredential("t"))
''')


def test_metamodel_only_models():
    script = _WK_PRELUDE.format(plugins=str(PLUGINS)) + (PLUGINS / "wk_demo.py").read_text(encoding="utf-8")
    done = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr[-2000:]
    lines = done.stdout.splitlines()
    assert lines[:4] == ["door logic", "a*x+b", "exp(-t/tau) 0.7", "{'WKlogic': {'chains': {'weight': '*'}}}"]
    assert lines[4:] == ["entry E_wk (project UPW)",
                         "/WKlogic  WKlogic  (wk_lab.schema.WKlogic)",
                         "  /WKlogic/chains/0  Chain  (wk_lab.schema.Chain)",
                         "    target -> ../upload/archive/E_wk2#/WKlogic/methods/0  =  Mths at /WKlogic/methods/0"]
