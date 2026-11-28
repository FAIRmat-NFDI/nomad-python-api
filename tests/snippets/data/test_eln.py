"""CI-tested examples for "Lab data: samples, processes, and analyses"."""

import pytest

from nomad_python_api import units as u
from nomad_python_api.data import Entries, Entry, F, Project

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:eln_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.data import Entries, Entry, F, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    lab = Project("UPL", client=client)             # "Si wafer samples"
    # --8<-- [end:eln_setup]
    with client:
        yield client, lab
    capsys.readouterr()


def test_sample(client, capsys):
    client, lab = client
    # --8<-- [start:eln_sample]
    wafer = lab["wafer_02.archive.yaml"].entry.data
    print(wafer)
    print(wafer.name, "|", wafer.lab_id, "|", wafer.datetime.date())
    print(wafer.tags, [(c.element, c.atomic_fraction) for c in wafer.elemental_composition])
    # --8<-- [end:eln_sample]
    assert lines(capsys) == [
        "<ELNSample /data: name, datetime, lab_id, description, tags, sample_identifiers, …>",
        "Si wafer W-02 | HU-hd-20261120-W-02 | 2026-11-20",
        "['wafer', 'float-zone'] [('Si', 1.0)]",
    ]


def test_identifiers(client, capsys):
    client, lab = client
    # --8<-- [start:eln_identifiers]
    ids = lab["wafer_02.archive.yaml"].entry.data.sample_identifiers    # ReadableIdentifiers
    print(ids.institute, "|", ids.owner, "|", ids.short_name, "|", ids.lab_id)
    # --8<-- [end:eln_identifiers]
    assert lines(capsys) == ["HU Berlin | hd | W-02 | HU-hd-20261120-W-02"]


def test_process(client, capsys):
    client, lab = client
    # --8<-- [start:eln_process]
    process = lab["anneal_02.archive.yaml"].entry.data
    print(process.name, "|", process.method, "|", process.location)
    for step in process.steps:
        print(f"  {step.start_time:%H:%M}  {step.name:16} {step.duration.to(u.min).magnitude:4.0f} min")
    print("total:", process.end_time - process.datetime)
    # --8<-- [end:eln_process]
    assert lines(capsys) == [
        "Anneal W-02 at 900 °C | Rapid thermal annealing | Lab 2.14",
        "  08:00  Heat to 900 °C     10 min",
        "  08:10  Hold at 900 °C     60 min",
        "  09:10  Cool down          80 min",
        "total: 2:30:00",
    ]


def test_process_samples(client, capsys):
    client, lab = client
    # --8<-- [start:eln_process_samples]
    process = lab["anneal_02.archive.yaml"].entry.data
    for used in process.samples:                            # CompositeSystemReference
        sample = used.reference.resolve()                   # the sample's own entry
        print(used.name, "→", type(sample).__name__, sample.m_entry.id, sample.description)
    # --8<-- [end:eln_process_samples]
    assert lines(capsys) == [
        "Si wafer W-02 → ELNSample E_wafer Float-zone Si(100) wafer, 10 x 10 mm, one side polished."]


def test_analysis(client, capsys):
    client, lab = client
    # --8<-- [start:eln_analysis]
    analysis = lab["analysis_02.archive.yaml"].entry.data
    print(analysis.name)
    for item in analysis.inputs:
        target = item.reference.resolve()
        print(f"  input:  {item.name:22} {type(target).__name__:10} {target.m_entry.id}")
    for item in analysis.outputs:
        print(f"  output: {item.name}: {item.result}")
    # --8<-- [end:eln_analysis]
    assert lines(capsys) == [
        "Lattice constant of W-02 vs. PBE",
        "  input:  Annealing of W-02      ELNProcess E_anneal",
        "  input:  PBE relaxed structure  System     E_relax",
        "  output: Lattice constant: a(XRD) = 5.431 Å, a(PBE) = 5.430 Å",
    ]


def test_trace(client, capsys):
    client, lab = client
    # --8<-- [start:eln_trace]
    analysis = lab["analysis_02.archive.yaml"].entry.data
    process = analysis.inputs[0].reference.resolve()
    wafer = process.samples[0].reference.resolve()
    structure = analysis.inputs[1].reference.resolve()
    print(f"{wafer.name} → {process.name} → {analysis.name}")
    print(f"compared with a = {2 * structure.atoms.lattice_vectors.angstrom[0][1]:.3f} Å "
          f"({structure.m_entry.results.method.simulation.program_name}, {structure.m_entry.project.id})")
    # --8<-- [end:eln_trace]
    assert lines(capsys) == ["Si wafer W-02 → Anneal W-02 at 900 °C → Lattice constant of W-02 vs. PBE",
                             "compared with a = 5.430 Å (VASP, UP1)"]


def test_kinds(client, capsys):
    client, lab = client
    # --8<-- [start:eln_kinds]
    from nomad_python_api.models import basesections

    for entry in lab.entries.prefetch("data"):
        if "data" not in entry.archive:            # the schema file itself
            continue
        data = entry.data
        kind = ("activity" if isinstance(data, basesections.Activity)
                else "entity" if isinstance(data, basesections.Entity) else "other")
        print(f"{entry.id:11} {type(data).__name__:12} {kind}")
    # --8<-- [end:eln_kinds]
    assert lines(capsys) == ["E_analysis  ELNAnalysis  activity", "E_anneal    ELNProcess   activity",
                             "E_sample    LabSample    other", "E_sample3   LabSample    other",
                             "E_wafer     ELNSample    entity", "E_xrd3      XRDScan      other"]


def test_find_by_lab_id(client, capsys):
    client, lab = client
    # --8<-- [start:eln_find]
    found = Entries(client=client).filter(F.results.eln.lab_ids == "HU-hd-20261121-ANN-02")
    for entry in found:
        print(entry.id, entry.data.name)
    # --8<-- [end:eln_find]
    assert lines(capsys) == ["E_anneal Anneal W-02 at 900 °C"]
