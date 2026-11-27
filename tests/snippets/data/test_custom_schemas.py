"""CI-tested examples for "Custom schemas and ELN data"."""

import pytest

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def setup(nomad_data, capsys):
    # --8<-- [start:custom_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    sample = client.data.entry("E_sample")     # an ELN entry in project UPL
    # --8<-- [end:custom_setup]
    with client:
        yield client, sample, u
    capsys.readouterr()


def test_read_data(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_read]
    data = sample.data
    print(data)
    print(data.sample_id, data.anneal_T)
    # --8<-- [end:custom_read]
    assert lines(capsys) == [
        "<EntryData /data: sample_id, mass, anneal_T, simulation>",
        "Si-W-01 1173.15",
    ]


def test_read_keys(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_read_keys]
    values = sample.archive["data"].m_to_dict()
    print(values["sample_id"], sorted(values))
    # --8<-- [end:custom_read_keys]
    assert lines(capsys) == ["Si-W-01 ['anneal_T', 'm_def', 'mass', 'sample_id', 'simulation']"]


def test_units(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_units]
    mass = u.Quantity(sample.data.mass, "kg")      # NOMAD stores SI; the schema displays mg
    anneal = u.Quantity(sample.data.anneal_T, "K")
    print(f"{mass.mg:.1f} mg, annealed at {anneal.to('degC').magnitude:.0f} °C")
    # --8<-- [end:custom_units]
    assert lines(capsys) == ["12.5 mg, annealed at 900 °C"]


def test_definition(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_definition]
    print(sample.data.m_def)                       # where the definition lives
    schema = client.data.project("UPL")["schema.archive.yaml"]
    print(schema, "|", schema.read_text().splitlines()[1])
    # --8<-- [end:custom_definition]
    assert lines(capsys) == ["../upload/raw/schema.archive.yaml#/definitions/section_definitions/0",
                             "<RawFile UPL:schema.archive.yaml 536 B> | definitions:"]


def test_schema_package(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_package]
    package = client.metainfo.get_package(definition_id="9f1e2d3c4b5a69788776655443322110ffeeddcc")
    for quantity in package.data["section_definitions"][0]["quantities"]:
        print(f"{quantity['name']:10} {quantity.get('unit') or '-'}")
    # --8<-- [end:custom_package]
    assert lines(capsys) == ["sample_id  -", "mass       milligram", "anneal_T   kelvin"]


def test_reference_to_simulation(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_reference]
    structure = sample.data.simulation.resolve()  # a computed structure in another project
    print(structure.m_entry.id, structure.m_path(), structure.atoms.labels)
    print(f"a = {structure.atoms.lattice_vectors.angstrom[0][1] * 2:.2f} Å")
    # --8<-- [end:custom_reference]
    assert lines(capsys) == ["E_relax /run/0/system/1 ['Si', 'Si']", "a = 5.43 Å"]


def test_find_samples(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_find]
    for metadata in client.entries.iter_query(owner="visible", query={"entry_type": "LabSample"},
                                              required={"include": ["entry_id"]}):
        data = client.data.entry(metadata["entry_id"]).data
        print(data.sample_id, f"{u.Quantity(data.mass, 'kg').mg:.1f} mg")
    # --8<-- [end:custom_find]
    assert lines(capsys) == ["Si-W-01 12.5 mg"]


def test_files(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_files]
    for file in client.data.project("UPL").files.all_files():
        print(file.path, "→", file.entry.id if file.entry else "schema file")
    # --8<-- [end:custom_files]
    assert lines(capsys) == ["analysis_02.archive.yaml → E_analysis", "anneal_02.archive.yaml → E_anneal",
                             "sample_01.archive.yaml → E_sample", "schema.archive.yaml → schema file",
                             "wafer_02.archive.yaml → E_wafer"]
