"""CI-tested examples for "Archive queries".

The page shows the setup once (``archive_setup``). Object tabs select archive
branches with ``A``; operation tabs send the same selection with ``client.entries``;
``*_rest_json`` blocks show NOMAD's raw request and reply shapes.
"""

import json
import zipfile

import pytest

from nomad_python_api import units as u  # noqa: F401  the setup block imports it for readers
from nomad_python_api.data import A, Entries, Entry, F

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:archive_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import A, Entries, Entry, F
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:archive_setup]
    with client:
        yield client
    capsys.readouterr()


def archive_requests(nomad_data):
    return [path for _, path in nomad_data.requests if path.endswith("archive/query")]


# ── select branches ────────────────────────────────────────────────────────────
def test_select_one(client, nomad_data, capsys):
    # --8<-- [start:archive_part]
    entry = Entry("E_relax", client=client).prefetch(A.results.material)    # only this branch
    material = entry.results.material
    print(material.chemical_formula_hill, material.symmetry.space_group_symbol)
    print(entry.archive)
    # --8<-- [end:archive_part]
    assert lines(capsys) == ["Si2 Fd-3m", "<Archive of entry E_relax: loaded results>"]
    assert len(archive_requests(nomad_data)) == 1


def test_select_several(client, nomad_data, capsys):
    # --8<-- [start:archive_part_several]
    selection = A.results.material | A.results.method | A.workflow2
    entry = Entry("E_relax", client=client).prefetch(selection)
    print(entry.results.method.simulation.program_name, entry.workflow2.results.is_converged_geometry)
    print(selection.required)
    # --8<-- [end:archive_part_several]
    assert lines(capsys) == ["VASP True",
                             "{'results': {'material': '*', 'method': '*'}, 'workflow2': '*'}"]
    assert len(archive_requests(nomad_data)) == 1


def test_select_all(client, capsys):
    # --8<-- [start:archive_part_all]
    entry = Entry("E_relax", client=client).prefetch("*")        # the whole archive
    print(entry.archive.m_keys())
    # --8<-- [end:archive_part_all]
    assert lines(capsys) == ["['metadata', 'results', 'run', 'workflow2']"]


def test_select_rest_completes(client, nomad_data, capsys):
    # --8<-- [start:archive_part_more]
    entry = Entry("E_relax", client=client).prefetch(A.results.material)
    print(entry.results.properties.n_calculations)     # not selected: reads the rest of results once
    # --8<-- [end:archive_part_more]
    assert lines(capsys) == ["2"] and len(archive_requests(nomad_data)) == 2


def test_select_checks(client, capsys):
    # --8<-- [start:archive_part_checks]
    try:
        A.results.materal
    except AttributeError as error:
        print(error)
    print(A.run[0].calculation[-1].energy.total.path)
    # --8<-- [end:archive_part_checks]
    assert lines(capsys) == ["results has no 'materal'. Did you mean material?",
                             "run[0].calculation[-1].energy.total"]


def test_select_operation(client, capsys):
    # --8<-- [start:archive_part_operation]
    result = client.entries.get_archive(entry="E_relax", required=A.results.material)
    print(result.entry_id, sorted(result.archive))            # NOMAD's JSON, only the selected branch
    # --8<-- [end:archive_part_operation]
    assert lines(capsys) == ["E_relax ['results']"]


def test_select_rest_json(client, capsys):
    # --8<-- [start:archive_part_rest_json]
    result = client.entries.get_archive(entry="E_relax", required={"results": {"material": "*"}})
    material = result.archive["results"]["material"]
    print(material["chemical_formula_hill"], material["symmetry"]["space_group_symbol"])
    # --8<-- [end:archive_part_rest_json]
    assert lines(capsys) == ["Si2 Fd-3m"]


def test_select_items_operation(client, capsys):
    # --8<-- [start:archive_items_operation]
    selection = A.run[0].calculation[-1].energy
    result = client.entries.get_archive(entry="E_relax", required=selection)
    print(selection.required)
    # --8<-- [end:archive_items_operation]
    assert lines(capsys) == ["{'run[0]': {'calculation[-1]': {'energy': '*'}}}"]


# ── many entries ───────────────────────────────────────────────────────────────
def test_many(client, nomad_data, capsys):
    # --8<-- [start:archive_many]
    project_entries = Entries(client=client).filter(F.upload_id == "UP1")
    for entry in project_entries.prefetch(A.results.material | A.results.method):   # one request per page
        print(entry.id, entry.results.material.chemical_formula_hill,
              entry.results.method.simulation.program_name)
    # --8<-- [end:archive_many]
    assert lines(capsys) == ["E_relax Si2 VASP"]
    assert archive_requests(nomad_data) == ["/entries/archive/query"]


def test_many_operation(client, capsys):
    # --8<-- [start:archive_many_operation]
    page = client.entries.query_archives(
        owner="visible", query=F.upload_id == "UP1", required=A.results.material,
        pagination={"page_size": 20})
    print("total:", page.pagination.total, [record.entry_id for record in page.data])
    # --8<-- [end:archive_many_operation]
    assert lines(capsys) == ["total: 1 ['E_relax']"]


# ── downloads ──────────────────────────────────────────────────────────────────
def test_download_one(client, capsys):
    # --8<-- [start:archive_download]
    import json

    saved = client.entries.download_archive(entry=Entry("E_relax", client=client),
                                            destination="out/E_relax.archive.json")
    print(sorted(json.loads(saved.read_text())))
    # --8<-- [end:archive_download]
    assert lines(capsys) == ["['metadata', 'results', 'run', 'workflow2']"]


def test_download_many(client, capsys):
    # --8<-- [start:archive_download_many]
    import zipfile

    saved = client.entries.download_archives(
        owner="visible", query=F.upload_id == "UP1", required=A.results | A.metadata,
        destination="out/archives.zip")
    print(zipfile.ZipFile(saved).namelist())
    # --8<-- [end:archive_download_many]
    assert lines(capsys) == ["['E_relax.json']"]
    assert json.loads(zipfile.ZipFile("out/archives.zip").read("E_relax.json"))["metadata"]["entry_id"] == "E_relax"


# ── schema packages ────────────────────────────────────────────────────────────
def test_schema_package_object(client, capsys):
    # --8<-- [start:archive_schema_package_object]
    from nomad_python_api.data import SchemaPackage

    package = SchemaPackage("9f1e2d3c4b5a69788776655443322110ffeeddcc", client=client)
    print(package.describe())
    print(package)
    # --8<-- [end:archive_schema_package_object]
    assert lines(capsys) == [
        'Lab samples (schema package)',
        '  project        UPL',
        '  file           schema.archive.yaml',
        '  definition ID  9f1e2d3c4b5a69788776655443322110ffeeddcc',
        '  Sections (3)',
        '    LabSample  EntryData       5 quantities',
        '    XRDScan    EntryData       5 quantities  An X-ray diffraction scan of a sample.',
        '    Peak       ArchiveSection  3 quantities  One fitted diffraction peak.',
        "<SchemaPackage 'Lab samples' in <Project UPL>>",
    ]


def test_schema_package_use(client, capsys):
    # --8<-- [start:archive_schema_package_use]
    from nomad_python_api.data import Entries, SchemaPackage

    LabSample = SchemaPackage("9f1e2d3c4b5a69788776655443322110ffeeddcc", client=client).section("LabSample")
    print([entry.id for entry in Entries(client=client).of_type(LabSample)])
    print(LabSample.describe(inherited=False).names)
    # --8<-- [end:archive_schema_package_use]
    assert lines(capsys) == [
        "['E_sample', 'E_sample3']",
        "['sample_id', 'lab_id', 'mass', 'anneal_T', 'simulation']",
    ]


def test_schema_package(client, capsys):
    # --8<-- [start:archive_schema_package]
    package = client.metainfo.get_package(definition_id="9f1e2d3c4b5a69788776655443322110ffeeddcc")
    print(package.name, "from upload", package.upload_id)
    for section in package.section_definitions:
        print(section.name, [(q.name, q.unit) for q in section.quantities.values()])
    # --8<-- [end:archive_schema_package]
    assert lines(capsys) == ["Lab samples from upload UPL",
                             "LabSample [('sample_id', None), ('lab_id', None), ('mass', 'milligram'), ('anneal_T', 'kelvin'), "
                             "('simulation', None)]",
                             "XRDScan [('sample', None), ('method', None), ('measured_at', None), "
                             "('wavelength', 'angstrom'), ('n_peaks', None)]",
                             "Peak [('position', 'degree'), ('intensity', None), ('d_spacing', 'angstrom')]"]


def test_schema_package_record(client, capsys):
    # --8<-- [start:archive_schema_package_record]
    from nomad_python_api.data import SchemaPackage

    package = SchemaPackage("9f1e2d3c4b5a69788776655443322110ffeeddcc", client=client)
    print(package.entry, "in", package.project, package.path)
    print(package.definition_ids)
    # --8<-- [end:archive_schema_package_record]
    assert lines(capsys) == [
        '<Entry E_schema schema.archive.yaml> in <Project UPL> schema.archive.yaml',
        "('9f1e2d3c4b5a69788776655443322110ffeeddcc', '3c2b1a09f8e7d6c5b4a39281706f5e4d3c2b1a09', '7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b')",
    ]


def test_schema(client, capsys):
    # --8<-- [start:archive_schema]
    from nomad_python_api.data import Schema
    from nomad_python_api.models import eln

    schema = Schema(eln.ELNSample, client=client)
    print(schema, schema is Schema("nomad.datamodel.metainfo.eln.ELNSample", client=client))
    print(schema.section is eln.ELNSample, schema.definition_id)
    # --8<-- [end:archive_schema]
    assert lines(capsys) == [
        '<Schema nomad.datamodel.metainfo.eln.ELNSample> True',
        'True 44490fe969e6a313dc3d9c4ee6c578cb8013af9f',
    ]


def test_schema_rest_json(client, capsys):
    # --8<-- [start:archive_schema_rest_json]
    from nomad_python_api.data import Schema
    from nomad_python_api.models import eln

    document = Schema(eln.ELNSample, client=client).json_schema()      # GET /schemas/{name}
    print(document["title"], [base["$ref"].rsplit("/", 1)[-1].split("@")[0] for base in document["allOf"]])
    print(list(document["properties"]), list(document["$defs"]))
    # --8<-- [end:archive_schema_rest_json]
    assert lines(capsys) == [
        "ELNSample ['nomad.datamodel.metainfo.basesections.v1.CompositeSystem', 'nomad.datamodel.data.EntryData']",
        "['tags', 'sample_identifiers'] ['nomad.datamodel.metainfo.basesections.v1.ReadableIdentifiers']",
    ]
