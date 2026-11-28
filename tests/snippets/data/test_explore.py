"""CI-tested examples for "Explore data you know nothing about".

The walkthrough starts from a lab ID on a sample label and reaches everything else
through objects: the sample's type and definition, its values, its project, the
simulation it references, the scan that references it, similar samples, and a dataset.
"""

import pytest

pytestmark = pytest.mark.snippet

LABEL = "HU-hd-20261126-W-03"


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:explore_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.data import A, Dataset, Entries, F
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:explore_setup]
    with client:
        yield client, u, A, Dataset, Entries, F
    capsys.readouterr()


@pytest.fixture
def sample(client):
    client, u, A, Dataset, Entries, F = client
    entry = Entries(client=client).filter(F.results.eln.lab_ids == LABEL).first()
    return client, entry, u, A, Dataset, Entries, F


# ── 1. start from the label ───────────────────────────────────────────────────
def test_find(client, capsys):
    client, u, A, Dataset, Entries, F = client
    # --8<-- [start:explore_find]
    found = Entries(client=client).filter(F.results.eln.lab_ids == "HU-hd-20261126-W-03")
    print(found.count())
    entry = found.first()
    print(entry, entry.project)
    # --8<-- [end:explore_find]
    assert lines(capsys) == ['1', '<Entry E_sample3> <Project UPL>']


def test_find_chained(client, capsys):
    client, u, A, Dataset, Entries, F = client
    # --8<-- [start:explore_find_chained]
    entry = client.data.entries.filter(F.results.eln.lab_ids == "HU-hd-20261126-W-03").first()
    print(entry, entry is Entries(client=client).filter(F.results.eln.lab_ids == "HU-hd-20261126-W-03").first())
    # --8<-- [end:explore_find_chained]
    assert lines(capsys) == ['<Entry E_sample3> True']


def test_find_rest_json(client, capsys):
    client, u, A, Dataset, Entries, F = client
    # --8<-- [start:explore_find_rest_json]
    found = Entries(client=client).filter(F.results.eln.lab_ids == "HU-hd-20261126-W-03")
    request = found.as_rest_request()
    print(request["method"], request["path"])
    print(request["json"])
    # --8<-- [end:explore_find_rest_json]
    assert lines(capsys) == ['POST /entries/query', "{'owner': 'visible', 'query': {'results.eln.lab_ids': 'HU-hd-20261126-W-03'}, 'pagination': {'page_size': 50}, 'required': {'include': ['entry_id', 'upload_id', 'mainfile']}}"]


# ── 2. what is it? ─────────────────────────────────────────────────────────────
def test_what(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_what]
    data = entry.data
    print(data)
    print([cls.__name__ for cls in type(data).__mro__[:3]])
    # --8<-- [end:explore_what]
    assert lines(capsys) == ['<LabSample /data: sample_id, lab_id, mass, anneal_T, simulation>', "['LabSample', 'EntryData', 'ArchiveSection']"]


def test_definition(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_definition]
    definition = entry.data.m_definition
    for q in definition.quantities.values():
        print(f"{q.name:10} {q.type:9} {q.unit or '-':9} {q.description}")
    # --8<-- [end:explore_definition]
    assert lines(capsys) == ['sample_id  str       -         ', "lab_id     str       -         The ID on the sample's label.", 'mass       float     milligram ', 'anneal_T   float     kelvin    ', 'simulation reference -         The simulated structure this sample is compared with.']


def test_keys(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_keys]
    print(entry.data.m_keys())
    # --8<-- [end:explore_keys]
    assert lines(capsys) == ["['m_def', 'sample_id', 'lab_id', 'mass', 'anneal_T', 'simulation']"]


# ── 3. read it ─────────────────────────────────────────────────────────────────
def test_read(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_read]
    data = entry.data
    print(data.sample_id, data.lab_id, data.mass, data.anneal_T)
    # --8<-- [end:explore_read]
    assert lines(capsys) == ['Si-W-03 HU-hd-20261126-W-03 <Quantity 11.8 mg> <Quantity 1223.15 K>']


def test_read_units(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_read_units]
    data = entry.data
    print(f"{data.mass.to(u.g).magnitude:.4f} g, annealed at {data.anneal_T.to(u.degC).magnitude:.0f} °C")
    # --8<-- [end:explore_read_units]
    assert lines(capsys) == ['0.0118 g, annealed at 950 °C']


def test_read_dict(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_read_dict]
    print(entry.data.m_to_dict())
    # --8<-- [end:explore_read_dict]
    assert lines(capsys) == ["{'m_def': '../upload/raw/schema.archive.yaml#/definitions/section_definitions/0', 'sample_id': 'Si-W-03', 'lab_id': 'HU-hd-20261126-W-03', 'mass': 11.8, 'anneal_T': 1223.15, 'simulation': '../uploads/UP1/archive/E_relax#/run/0/system/1'}"]


# ── 4. where did it come from? ─────────────────────────────────────────────────
def test_origin(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_origin]
    project = entry.project
    print(project, project.name, entry.mainfile)
    # --8<-- [end:explore_origin]
    assert lines(capsys) == ["<Project 'Si wafer samples' UPL · 7 entries · SUCCESS · published> Si wafer samples sample_03.archive.yaml"]


def test_origin_files(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_origin_files]
    print([file.name for file in entry.folder.files()])
    # --8<-- [end:explore_origin_files]
    assert lines(capsys) == ["['analysis_02.archive.yaml', 'anneal_02.archive.yaml', 'sample_01.archive.yaml', 'sample_03.archive.yaml', 'schema.archive.yaml', 'wafer_02.archive.yaml', 'xrd_03.archive.yaml']"]


def test_origin_metadata(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_origin_metadata]
    metadata = entry.metadata
    print(metadata.entry_type, metadata.parser_name, metadata.upload_create_time.date())
    # --8<-- [end:explore_origin_metadata]
    assert lines(capsys) == ['LabSample parsers/archive 2026-11-20']


# ── 5. forward: what does it refer to? ────────────────────────────────────────
def test_forward(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_forward]
    structure = entry.data.simulation.resolve()
    print(structure, "in", structure.m_entry, structure.m_entry.project)
    print(structure.atoms.labels, f"a = {structure.atoms.lattice_vectors.angstrom[0][1] * 2:.2f} Å")
    # --8<-- [end:explore_forward]
    assert lines(capsys) == ['<System /run/0/system/1: atoms> in <Entry E_relax> <Project UP1>', "['Si', 'Si'] a = 5.43 Å"]


def test_forward_calculation(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_forward_calculation]
    simulation = entry.data.simulation.resolve().m_entry
    print(simulation.results.method.simulation.program_name, simulation.workflow2)
    print(f"E = {simulation.run[0].calculation[-1].energy.total.value.to(u.eV).magnitude:.3f} eV")
    # --8<-- [end:explore_forward_calculation]
    assert lines(capsys) == ['VASP <GeometryOptimization /workflow2: name, method, inputs, outputs, results>', 'E = -10.800 eV']


def test_forward_all(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_forward_all]
    print(entry.refers_to())
    # --8<-- [end:explore_forward_all]
    assert lines(capsys) == ['[<Entry E_relax>]']


# ── 6. backward: what refers to it? ───────────────────────────────────────────
def test_backward(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_backward]
    for user in entry.referenced_by():
        scan = user.data
        print(user, type(scan).__name__, scan.method, scan.measured_at.date())
        for peak in scan.peaks:
            print(f"  2θ = {peak.position.to(u.deg).magnitude:.2f}°  I = {peak.intensity:.2f}")
    # --8<-- [end:explore_backward]
    assert lines(capsys) == ['<Entry E_xrd3> XRDScan XRD 2026-11-26', '  2θ = 28.44°  I = 1.00', '  2θ = 47.30°  I = 0.55', '  2θ = 56.12°  I = 0.30']


def test_backward_simulation(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_backward_simulation]
    simulation = entry.data.simulation.resolve()
    for user in simulation.referenced_by():
        print(user, user.metadata.entry_type, user.project)
    # --8<-- [end:explore_backward_simulation]
    assert lines(capsys) == ['<Entry E_workflow workflow.archive.yaml> Workflow <Project UPW>', '<Entry E_analysis analysis_02.archive.yaml> ELNAnalysis <Project UPL>', '<Entry E_sample sample_01.archive.yaml> LabSample <Project UPL>', '<Entry E_sample3 sample_03.archive.yaml> LabSample <Project UPL>']


# ── 7. siblings: more of the same type ────────────────────────────────────────
def test_siblings(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_siblings]
    siblings = Entries(client=client).of_type(type(entry.data))
    print(siblings.count())
    for sibling in siblings.prefetch(A.data):
        print(sibling.id, sibling.data.sample_id, sibling.data.mass, f"{sibling.data.anneal_T.to(u.degC).magnitude:.0f} °C")
    # --8<-- [end:explore_siblings]
    assert lines(capsys) == ['2', 'E_sample Si-W-01 <Quantity 12.5 mg> 900 °C', 'E_sample3 Si-W-03 <Quantity 11.8 mg> 950 °C']


def test_siblings_table(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_siblings_table]
    siblings = Entries(client=client).of_type(type(entry.data))
    print(siblings.to_table(F.results.eln.lab_ids, F.upload_id))
    # --8<-- [end:explore_siblings_table]
    assert lines(capsys) == ['entry_id   results.eln.lab_ids    upload_id', '---------  ---------------------  ---------', 'E_sample                          UPL', 'E_sample3  [HU-hd-20261126-W-03]  UPL']


# ── 8. collect ─────────────────────────────────────────────────────────────────
def test_collect(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_collect]
    simulation = entry.data.simulation.resolve().m_entry
    dataset = Dataset.create(client=client, name="Si wafer W-03",
                             entries=[entry, *entry.referenced_by(), simulation])
    print(dataset, [member.id for member in dataset.entries])
    # --8<-- [end:explore_collect]
    assert lines(capsys) == ["<Dataset 'Si wafer W-03' DS1> ['E_relax', 'E_sample3', 'E_xrd3']"]


def test_collect_query(sample, capsys):
    client, entry, u, A, Dataset, Entries, F = sample
    # --8<-- [start:explore_collect_query]
    dataset = Dataset.create(client=client, name="Scans of W-03", query=entry.referenced_by())
    print(dataset.name, [member.id for member in dataset.entries])
    # --8<-- [end:explore_collect_query]
    assert lines(capsys) == ["Scans of W-03 ['E_xrd3']"]
