"""CI-tested examples for "Search entries and build tables"."""

import pytest

from nomad_python_api.data import Entries, Entry, F, Project
from nomad.datamodel import data
from nomad.datamodel.metainfo import workflow
from nomad.datamodel.metainfo.basesections import v1 as basesections

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:search_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.data import Entries, F, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:search_setup]
    with client:
        yield client, F, u
    capsys.readouterr()


def ids(entries):
    return [entry.id for entry in entries]


# ── fields ─────────────────────────────────────────────────────────────────────
def test_field_forms(client, capsys):
    client, F, u = client
    # --8<-- [start:search_field_attributes]
    found = Entries(client=client).filter(F.results.method.simulation.program_name == "VASP")
    # --8<-- [end:search_field_attributes]
    first = ids(found)
    # --8<-- [start:search_field_string]
    from nomad_python_api.data import field

    found = Entries(client=client).filter(field("results.method.simulation.program_name") == "VASP")
    # --8<-- [end:search_field_string]
    assert ids(found) == first
    # --8<-- [start:search_field_keyword]
    found = Entries(client=client).filter(upload_id="UPW")                # top-level fields by keyword
    # --8<-- [end:search_field_keyword]
    assert ids(found) == ["E_dos", "E_workflow"]
    # --8<-- [start:search_field_operation]
    hits = client.entries.iter_query(owner="visible", query=F.results.method.simulation.program_name == "VASP",
                                     required=[F.entry_id])
    found = [Entry(hit, client=client).id for hit in hits]           # each hit is NOMAD's JSON
    # --8<-- [end:search_field_operation]
    assert found == first == ["E_relax", "E_dos"]
    print(first)
    assert lines(capsys) == ["['E_relax', 'E_dos']"]


def test_field_checks(client, capsys):
    client, F, u = client
    # --8<-- [start:search_field_checks]
    print(F.results.properties.electronic.band_gap.value)   # what the field is
    try:
        F.results.material.chemical_formula_hil
    except AttributeError as error:
        print(error)
    try:
        F.results.method.method_name == "DTF"
    except ValueError as error:
        print(error)
    # --8<-- [end:search_field_checks]
    assert lines(capsys) == [
        "<Field results.properties.electronic.band_gap.value (m_float64(float64), joule)>",
        "results.material has no searchable field 'chemical_formula_hil'. "
        "Did you mean chemical_formula_hill, chemical_formula_iupac, chemical_formula_reduced?",
        "'DTF' is not an allowed value of results.method.method_name. Did you mean DFT?",
    ]


# ── conditions ─────────────────────────────────────────────────────────────────
def test_conditions(client, capsys):
    client, F, u = client
    # --8<-- [start:search_contains]
    print(ids(Entries(client=client).filter(F.results.material.elements.contains("Si"))))
    # --8<-- [end:search_contains]
    # --8<-- [start:search_isin]
    print(ids(Entries(client=client).filter(F.entry_type.isin(["SinglePoint", "GeometryOptimization"]))))
    # --8<-- [end:search_isin]
    # --8<-- [start:search_range]
    print(ids(Entries(client=client).filter(F.results.properties.electronic.band_gap.value > 0.5 * u.eV)))
    print(ids(Entries(client=client).filter(F.results.properties.electronic.band_gap.value.between(1 * u.eV, 3 * u.eV))))
    # --8<-- [end:search_range]
    # --8<-- [start:search_combine]
    vasp = F.results.method.simulation.program_name == "VASP"
    relaxation = F.entry_type == "GeometryOptimization"
    print(ids(Entries(client=client).filter(vasp & ~relaxation)))         # and, not
    print(ids(Entries(client=client).filter(relaxation | (F.entry_type == "ELNSample"))))   # or
    # --8<-- [end:search_combine]
    # --8<-- [start:search_dates]
    from datetime import datetime, timezone

    since = datetime(2026, 11, 19, tzinfo=timezone.utc)
    print(ids(Entries(client=client).filter(F.upload_create_time >= since, F.results.material.elements.contains("Si"))))
    # --8<-- [end:search_dates]
    assert lines(capsys) == ["['E_relax', 'E_dos', 'E_wafer']", "['E_relax', 'E_dos']", "['E_dos']", "[]",
                             "['E_dos']", "['E_relax', 'E_wafer']", "['E_dos', 'E_wafer']"]


def test_of_type(client, capsys):
    client, F, u = client
    # --8<-- [start:search_of_type]
    from nomad.datamodel.metainfo import eln, workflow
    from nomad.datamodel.metainfo.basesections import v1 as basesections
    from simulationworkflowschema.single_point import SinglePoint

    print(ids(Entries(client=client).of_type(basesections.Activity)))            # every activity
    print(ids(Entries(client=client).of_type(eln.ELNSample)))                    # exactly this kind
    print(ids(Entries(client=client).of_type(SinglePoint)))
    print(ids(Entries(client=client).of_type(workflow.Workflow)))   # by name
    # --8<-- [end:search_of_type]
    assert lines(capsys) == ["['E_analysis', 'E_anneal']", "['E_wafer']", "['E_dos']",
                             "['E_relax', 'E_dos', 'E_workflow']"]


# ── order and pick ─────────────────────────────────────────────────────────────
def test_sort_limit(client, capsys):
    client, F, u = client
    # --8<-- [start:search_sort]
    newest = Entries(client=client).of_type(data.EntryData).sort_by(
        F.entry_create_time, descending=True).limit(2)
    print(newest)
    print(ids(newest))
    # --8<-- [end:search_sort]
    assert lines(capsys) == ["<EntryQuery owner=visible, 1 conditions, sorted by entry_create_time descending, limit 2>",
                             "['E_xrd3', 'E_wafer']"]


def test_lowest_highest(client, capsys):
    client, F, u = client
    # --8<-- [start:search_lowest]
    vasp = Entries(client=client).filter(F.results.method.simulation.program_name == "VASP")
    print(vasp.with_lowest(F.entry_create_time))                    # one entry
    print(vasp.with_highest(F.entry_create_time, count=2))          # a list
    print(vasp.first())
    # --8<-- [end:search_lowest]
    assert lines(capsys) == ["<Entry E_relax>", "[<Entry E_dos>, <Entry E_relax>]", "<Entry E_relax>"]


# ── values and tables ──────────────────────────────────────────────────────────
def test_get_values(client, capsys):
    client, F, u = client
    # --8<-- [start:search_values]
    gaps = Entries(client=client).filter(F.results.properties.electronic.band_gap.value > 0)
    print(gaps.get_values(F.results.properties.electronic.band_gap.value))          # with units
    in_ev = gaps.get_values(F.results.properties.electronic.band_gap.value.to(u.eV))  # numbers in eV
    print([[f"{gap:.3f}" for gap in entry_gaps] for entry_gaps in in_ev])
    print(Entries(client=client).filter(F.upload_id == "UPL").get_values(F.upload_create_time)[0])   # a datetime
    # --8<-- [end:search_values]
    assert lines(capsys) == ["[[Quantity(9.6e-20, \"joule\")]]", "[['0.599']]", "2026-11-20 09:00:00+00:00"]


def test_table(client, capsys):
    client, F, u = client
    # --8<-- [start:search_table]
    table = Entries(client=client).filter(F.results.material.elements.contains("Si")).to_table(
        F.entry_type,
        F.results.material.chemical_formula_hill,
        F.results.method.simulation.program_name,
        gap_eV=F.results.properties.electronic.band_gap.value.to(u.eV),
    )
    print(table)
    # --8<-- [end:search_table]
    assert lines(capsys) == [
        "entry_id  entry_type            results.material.chemical_formula_hill  results.method.simulation.program_name  gap_eV",
        "--------  --------------------  --------------------------------------  --------------------------------------  ----------",
        "E_relax   GeometryOptimization  Si2                                     VASP",
        "E_dos     SinglePoint           Si2                                     VASP                                    [0.599185]",
        "E_wafer   ELNSample",
    ]


def test_table_export(client, capsys):
    client, F, u = client
    # --8<-- [start:search_table_export]
    table = Entries(client=client).of_type(basesections.Activity).to_table(
        F.entry_type, F.results.eln.lab_ids)
    print(table.column("entry_type"))
    print(table.to_dicts()[0])
    saved = table.to_csv("activities.csv")
    print(saved.read_text().splitlines()[0])
    # --8<-- [end:search_table_export]
    assert lines(capsys) == ["['ELNAnalysis', 'ELNProcess']",
                             "{'entry_id': 'E_analysis', 'entry_type': 'ELNAnalysis', 'results.eln.lab_ids': None}",
                             "entry_id,entry_type,results.eln.lab_ids"]


# ── statistics ─────────────────────────────────────────────────────────────────
def test_counts(client, capsys):
    client, F, u = client
    # --8<-- [start:search_counts]
    silicon = Entries(client=client).filter(F.results.material.elements.contains("Si"))
    print(silicon.count())
    print(Entries(client=client).count_by(F.entry_type))
    # --8<-- [end:search_counts]
    assert lines(capsys) == ["3", "{'LabSample': 2, 'ELNAnalysis': 1, 'ELNProcess': 1, 'ELNSample': 1, 'GeometryOptimization': 1, "
                             "'Schema': 1, 'SinglePoint': 1, 'Workflow': 1, 'XRDScan': 1}"]


# ── beyond the search index ────────────────────────────────────────────────────
def test_where(client, capsys):
    client, F, u = client
    # --8<-- [start:search_where]
    relaxations = Entries(client=client).filter(F.entry_type == "GeometryOptimization")
    converged = relaxations.where(lambda entry: entry.workflow2.results.is_converged_geometry)
    print(ids(converged))
    # --8<-- [end:search_where]
    assert lines(capsys) == ["['E_relax']"]


def test_prefetch(client, nomad_data, capsys):
    client, F, u = client
    # --8<-- [start:search_prefetch]
    vasp = Entries(client=client).filter(F.results.method.simulation.program_name == "VASP")
    for entry in vasp.prefetch("run"):                        # one archive request per page
        energy = entry.run[0].calculation[-1].energy.total.value.to(u.eV).magnitude
        print(entry.id, f"{energy:.4f} eV")
    # --8<-- [end:search_prefetch]
    assert lines(capsys) == ["E_relax -10.8003 eV", "E_dos -10.8012 eV"]
    assert sum(path == "/entries/archive/query" for _, path in nomad_data.requests) == 1


def test_project_scope(client, capsys):
    client, F, u = client
    # --8<-- [start:search_project]
    lab = Project("UPL", client=client)
    print(ids(lab.entries.of_type(basesections.Entity)))
    print(lab.entries.count_by(F.entry_type))
    # --8<-- [end:search_project]
    assert lines(capsys) == ["['E_wafer']", "{'LabSample': 2, 'ELNAnalysis': 1, 'ELNProcess': 1, 'ELNSample': 1, 'Schema': 1, 'XRDScan': 1}"]


def test_owner(client, capsys):
    client, F, u = client
    # --8<-- [start:search_owner]
    print(Entries(client=client).filter(F.upload_id == "UP1").count())            # visible: yours too
    print(Entries(client=client, owner="public").filter(F.upload_id == "UP1").count())   # published only
    # --8<-- [end:search_owner]
    assert lines(capsys) == ["1", "0"]


def test_rest(client, capsys):
    client, F, u = client
    # --8<-- [start:search_rest]
    found = Entries(client=client).filter(F.results.material.elements.contains("Si")).sort_by(F.entry_create_time)
    request = found.as_rest_request(F.entry_type)
    print(request["method"], request["path"])
    print(request["json"])
    # --8<-- [end:search_rest]
    assert lines(capsys) == ["POST /entries/query",
                             "{'owner': 'visible', 'query': {'results.material.elements': {'all': ['Si']}}, "
                             "'pagination': {'page_size': 50, 'order_by': 'entry_create_time', 'order': 'asc'}, "
                             "'required': {'include': ['entry_id', 'upload_id', 'mainfile', 'entry_type']}}"]


# ── suggestions ────────────────────────────────────────────────────────────────
def test_suggest(client, capsys):
    client, F, u = client
    # --8<-- [start:search_suggest]
    print(F.results.material.elements.suggest("S", client=client))
    print(F.results.material.chemical_formula_hill.suggest("si", client=client, size=3))
    # --8<-- [end:search_suggest]
    assert lines(capsys) == [
        "['Si']",
        "['Si2']",
    ]


def test_suggest_operation(client, capsys):
    client, F, u = client
    # --8<-- [start:search_suggest_operation]
    print(client.entries.get_suggestions(quantities=[F.results.material.elements, F.results.eln.lab_ids],
                                         input="HU", size=5))
    # --8<-- [end:search_suggest_operation]
    assert lines(capsys) == [
        "{'results.material.elements': [], 'results.eln.lab_ids': ['HU-hd-20261120-W-02', 'HU-hd-20261126-W-03', 'HU-hd-20261121-ANN-02']}",
    ]
