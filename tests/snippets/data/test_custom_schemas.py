"""CI-tested examples for "Custom schemas and ELN data"."""

import importlib.util
import sys
from pathlib import Path

import pytest

from nomad_python_api.data import Entries, Entry, F, Project

from nomad_python_api import schema as schema_module

pytestmark = pytest.mark.snippet
FIXTURES = Path(__file__).parent / "fixtures"


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture(autouse=True)
def fresh_registry():
    """Each example registers its own schemas.py classes."""
    saved = dict(schema_module._REGISTRY)
    schema_module._REGISTRY.clear()
    sys.modules.pop("schemas", None)
    sys.modules.pop("my_lab", None)
    yield
    schema_module._REGISTRY.clear()
    schema_module._REGISTRY.update(saved)
    sys.modules.pop("schemas", None)
    sys.modules.pop("my_lab", None)


@pytest.fixture
def schemas_file():
    """Make fixtures/lab_schemas.py importable as `schemas`, as in a real project."""
    spec = importlib.util.spec_from_file_location("schemas", FIXTURES / "lab_schemas.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["schemas"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def my_lab_file(schemas_file):
    """Make fixtures/my_lab.py importable as `my_lab`; it imports `schemas`."""
    spec = importlib.util.spec_from_file_location("my_lab", FIXTURES / "my_lab.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["my_lab"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def setup(nomad_data, capsys):
    # --8<-- [start:custom_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.data import Entries, Entry, F, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    sample = Entry("E_sample", client=client)     # data of a custom schema, project UPL
    # --8<-- [end:custom_setup]
    with client:
        yield client, sample, u
    capsys.readouterr()


# ── read ───────────────────────────────────────────────────────────────────────
def test_read_typed(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_read]
    data = sample.data                         # typed from the project's schema
    print(data)
    print(data.sample_id, data.mass, data.anneal_T)
    print(f"{data.mass.g:.4f} g, annealed at {data.anneal_T.to(u.degC).magnitude:.0f} °C")
    # --8<-- [end:custom_read]
    assert lines(capsys) == ["<LabSample /data: sample_id, mass, anneal_T, simulation>",
                             "Si-W-01 <Quantity 12.5 mg> <Quantity 1173.15 K>", "0.0125 g, annealed at 900 °C"]


def test_read_definition(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_definition]
    definition = sample.data.m_definition
    print(definition.name, "|", sample.data.m_def)
    for q in definition.quantities.values():
        print(f"  {q.name:10} {q.type:9} {q.unit or '-'}")
    # --8<-- [end:custom_definition]
    assert lines(capsys) == ["LabSample | ../upload/raw/schema.archive.yaml#/definitions/section_definitions/0",
                             "  sample_id  str       -", "  lab_id     str       -", "  mass       float     milligram",
                             "  anneal_T   float     kelvin", "  simulation reference -"]


def test_reference(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_reference]
    structure = sample.data.simulation.resolve()  # a computed structure in another project
    print(structure.m_entry.id, structure.m_path(), structure.atoms.labels)
    print(f"a = {structure.atoms.lattice_vectors.angstrom[0][1] * 2:.2f} Å")
    # --8<-- [end:custom_reference]
    assert lines(capsys) == ["E_relax /run/0/system/1 ['Si', 'Si']", "a = 5.43 Å"]


def test_project_schemas(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_project_schemas]
    lab = Project("UPL", client=client)
    print(lab.schemas.names())
    LabSample = lab.schemas["LabSample"]       # the class NOMAD's definition describes
    print(isinstance(sample.data, LabSample), lab.schemas.reference("LabSample"))
    # --8<-- [end:custom_project_schemas]
    assert lines(capsys) == ["['LabSample', 'XRDScan', 'Peak']",
                             "True ../upload/raw/schema.archive.yaml#/definitions/section_definitions/0"]


def test_files(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_files]
    for file in Project("UPL", client=client).files.all_files():
        entry = file.entry
        print(f"{file.path:26} {entry.id if entry else '-':11} {entry.metadata.entry_type if entry else ''}")
    # --8<-- [end:custom_files]
    assert lines(capsys) == [
        "analysis_02.archive.yaml   E_analysis  ELNAnalysis", "anneal_02.archive.yaml     E_anneal    ELNProcess",
        "sample_01.archive.yaml     E_sample    LabSample", "sample_03.archive.yaml     E_sample3   LabSample",
        "schema.archive.yaml        E_schema    Schema", "wafer_02.archive.yaml      E_wafer     ELNSample",
        "xrd_03.archive.yaml        E_xrd3      XRDScan"]


# ── your schemas.py ────────────────────────────────────────────────────────────
def test_typed_class(setup, schemas_file, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_class]
    from schemas import LabSample              # your schemas.py

    data = sample.data
    print(isinstance(data, LabSample), type(data).__mro__[1].__module__)
    print(data.mass.mg)                        # your editor knows mass is a Quantity
    # --8<-- [end:custom_class]
    assert lines(capsys) == ["True schemas", "12.5"]


def test_of_type(setup, schemas_file, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_of_type]
    from schemas import LabSample

    for entry in Entries(client=client).of_type(LabSample):
        print(entry.id, entry.data.sample_id, f"{entry.data.mass.mg:.1f} mg")
    # --8<-- [end:custom_of_type]
    assert lines(capsys) == ["E_sample Si-W-01 12.5 mg", "E_sample3 Si-W-03 11.8 mg"]


def test_drift(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_drift]
    from typing import Annotated

    from nomad_python_api.exceptions import SchemaMismatchError
    from nomad_python_api.models import data
    from nomad_python_api.schema import CustomSection, unit
    from nomad_python_api.units import Quantity

    class LabSample(CustomSection, data.EntryData):      # an outdated copy of the schema
        sample_id: str
        mass: Annotated[Quantity, unit("kelvin")]        # wrong kind of unit
        thickness: Annotated[Quantity, unit("mm")]       # not in the schema (any more)

    try:
        sample.data
    except SchemaMismatchError as error:
        print(error)
    # --8<-- [end:custom_drift]
    assert lines(capsys) == ["LabSample does not match its schema in NOMAD: 'mass' has unit milligram in the "
                             "schema, not a unit like kelvin; 'thickness' is not in the schema"]


def test_drift_warning(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_drift_warning]
    import warnings

    from nomad_python_api.models import data
    from nomad_python_api.schema import CustomSection

    class LabSample(CustomSection, data.EntryData, strict=False):   # warn instead of failing
        sample_id: str
        batch: str

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        print(sample.data.sample_id)
    print(caught[0].message)
    # --8<-- [end:custom_drift_warning]
    assert lines(capsys) == ["Si-W-01", "LabSample does not match its schema in NOMAD: 'batch' is not in the schema"]


# ── write ──────────────────────────────────────────────────────────────────────
def test_publish_and_create(setup, schemas_file, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_publish]
    from schemas import LabSample, Peak, XRDScan

    project = Project.create(client=client, name="Si wafers, batch 3")
    project.schemas.publish(LabSample, Peak, XRDScan, file_name="lab.archive.json")
    print(project.schemas.names())
    # --8<-- [end:custom_publish]
    # --8<-- [start:custom_create]
    relaxed = Entry("E_relax", client=client).run[0].system[-1]
    new = LabSample(sample_id="Si-W-03", mass=13.1 * u.mg, anneal_T=1223.15 * u.K, simulation=relaxed)
    print(new)
    entry = project.create_entry(new, file_name="sample_03.archive.json")
    print(entry, "|", entry.data.sample_id, entry.data.mass, "|", entry.data.simulation.resolve().m_entry.id)
    # --8<-- [end:custom_create]
    # --8<-- [start:custom_create_nested]
    from datetime import datetime, timezone

    scan = XRDScan(
        sample=entry.data,                     # a reference to the new sample
        method="XRD",
        measured_at=datetime(2026, 11, 25, 15, 0, tzinfo=timezone.utc),
        peaks=[Peak(position=28.44 * u.degree, intensity=100.0), Peak(position=47.30 * u.degree, intensity=55.0)],
    )
    xrd = project.create_entry(scan, file_name="xrd_03.archive.json", folder="xrd")
    print(xrd.data.method, xrd.data.measured_at.date(), [f"{p.position.magnitude:.2f}°" for p in xrd.data.peaks])
    print(xrd.data.sample.resolve().sample_id)
    # --8<-- [end:custom_create_nested]
    out = lines(capsys)
    assert out[0] == "['LabSample', 'Peak', 'XRDScan']"
    assert out[1] == "<LabSample (new): sample_id, mass, anneal_T, simulation>"
    assert out[2] == "<Entry E_UP2_sample_03> | Si-W-03 <Quantity 13.1 mg> | E_relax"
    assert out[3:] == ["XRD 2026-11-25 ['28.44°', '47.30°']", "Si-W-03"]


def test_create_builtin(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_create_builtin]
    from nomad_python_api.models import eln

    project = Project.create(client=client, name="Si wafers, batch 4")
    wafer = eln.ELNSample(name="Si wafer W-04", lab_id="HU-hd-20261127-W-04", tags=["wafer"])
    entry = project.create_entry(wafer, file_name="wafer_04.archive.json")
    print(entry.metadata.entry_type, "|", entry.data.name, "|", entry.data.lab_id)
    # --8<-- [end:custom_create_builtin]
    assert lines(capsys) == ["ELNSample | Si wafer W-04 | HU-hd-20261127-W-04"]


def test_edit(setup, schemas_file, capsys):
    client, sample, u = setup
    from schemas import LabSample

    project = Project.create(client=client, name="Si wafers, batch 3")
    project.schemas.publish(LabSample, file_name="lab.archive.json")
    project.create_entry(LabSample(sample_id="Si-W-03", mass=13.1 * u.mg), file_name="sample_03.archive.json")
    # --8<-- [start:custom_edit]
    entry = project["sample_03.archive.json"].entry
    entry.data.mass = 12.9 * u.mg                  # re-weighed
    entry.data.anneal_T = 1223.15 * u.K
    print(entry.unsaved_changes)
    entry.save_changes()                            # rewrites the file; NOMAD processes it again
    print(entry.data.mass, entry.data.anneal_T, entry.unsaved_changes)
    # --8<-- [end:custom_edit]
    assert lines(capsys) == ["{'/data/mass': 12.9, '/data/anneal_T': 1223.15}",
                             "<Quantity 12.9 mg> <Quantity 1223.15 K> {}"]


def test_edit_rules(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_edit_rules]
    try:
        Entry("E_relax", client=client).run[0].program.name = "VASP 7"   # parsed data
    except AttributeError as error:
        print(error)
    try:
        sample.data.thickness = 1                                     # not in the schema
    except AttributeError as error:
        print(error)
    sample.data.sample_id = "Si-W-01b"
    try:
        sample.save_changes()                                         # a YAML file
    except ValueError as error:
        print(error)
    # --8<-- [end:custom_edit_rules]
    out = lines(capsys)
    assert out[0] == "/run/0/program is parsed data and read-only. Only data sections (ELN entries and custom " \
                     "schemas) can be changed."
    assert out[1].startswith("LabSample has no quantity or subsection 'thickness'.")
    assert out[2].startswith("sample_01.archive.yaml is not an .archive.json file")


def test_find_samples(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_find]
    for entry in Entries(client=client).filter(F.entry_type == "LabSample"):
        print(entry.data.sample_id, f"{entry.data.mass.mg:.1f} mg")
    # --8<-- [end:custom_find]
    assert lines(capsys) == ["Si-W-01 12.5 mg", "Si-W-03 11.8 mg"]


def test_schema_package(setup, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_package]
    from nomad_python_api.data import SchemaPackage

    for package in Project("UPL", client=client).schemas.packages:
        print(package.name, "|", package.path, "|", [cls.__name__ for cls in package.sections])
    package = SchemaPackage("9f1e2d3c4b5a69788776655443322110ffeeddcc", client=client)
    print(package.section("LabSample") is Project("UPL", client=client).schemas["LabSample"])
    # --8<-- [end:custom_package]
    assert lines(capsys) == ["Lab samples | schema.archive.yaml | ['LabSample', 'XRDScan', 'Peak']", "True"]


# ── normalize() and inheritance ────────────────────────────────────────────────
@pytest.fixture
def lab_project(setup, schemas_file):
    client, sample, u = setup
    from schemas import LabSample, Peak, XRDScan

    project = Project.create(client=client, name="Si wafers, batch 3")
    project.schemas.publish(LabSample, Peak, XRDScan, file_name="lab.archive.json")
    entry = project.create_entry(LabSample(sample_id="Si-W-03", mass=13.1 * u.mg), file_name="sample_03.archive.json")
    return client, project, entry, u


def test_normalize(lab_project, capsys):
    client, project, sample_entry, u = lab_project
    # --8<-- [start:custom_normalize]
    from schemas import Peak, XRDScan

    scan = XRDScan(sample=sample_entry.data, method="XRD",
                   peaks=[Peak(position=28.44 * u.degree, intensity=100.0),
                          Peak(position=47.30 * u.degree, intensity=55.0)])
    entry = project.create_entry(scan, file_name="xrd_03.archive.json")    # normalize() runs first
    data = entry.data
    print(data.wavelength, data.n_peaks)
    print([f"{peak.d_spacing.angstrom:.4f} Å" for peak in data.peaks])
    # --8<-- [end:custom_normalize]
    assert lines(capsys) == [
        '<Quantity 1.5406 Å> 2',
        "['3.1358 Å', '1.9202 Å']",
    ]


def test_normalize_rejects(lab_project, capsys):
    client, project, sample_entry, u = lab_project
    # --8<-- [start:custom_normalize_rejects]
    from schemas import Peak, XRDScan

    bad = XRDScan(method="XRD", peaks=[Peak(position=28.44 * u.degree, intensity=-3.0)])
    try:
        project.create_entry(bad, file_name="xrd_bad.archive.json")
    except ValueError as error:
        print(error)
    print("xrd_bad.archive.json" in project.files)
    # --8<-- [end:custom_normalize_rejects]
    assert lines(capsys) == [
        'Peak at <Quantity 28.44 deg>: intensity cannot be negative.',
        'False',
    ]


def test_normalize_on_save(lab_project, capsys):
    client, project, sample_entry, u = lab_project
    from schemas import Peak, XRDScan

    project.create_entry(XRDScan(method="XRD", peaks=[Peak(position=28.44 * u.degree, intensity=100.0)]),
                         file_name="xrd_03.archive.json")
    # --8<-- [start:custom_normalize_save]
    entry = project["xrd_03.archive.json"].entry
    entry.data.peaks[0].position = 28.40 * u.degree          # refitted
    entry.save_changes()                                      # normalize() runs again before the upload
    print(f"{entry.data.peaks[0].d_spacing.angstrom:.4f} Å")
    # --8<-- [end:custom_normalize_save]
    assert lines(capsys) == [
        '3.1401 Å',
    ]


def test_inherit_publish(setup, my_lab_file, capsys):
    client, sample, u = setup
    # --8<-- [start:custom_inherit_publish]
    from my_lab import AnnealedSample, GrazingXRDScan      # my_lab.py builds on schemas.py
    from schemas import LabSample, Peak, XRDScan

    project = Project.create(client=client, name="Si films, batch 5")
    project.schemas.publish(LabSample, Peak, XRDScan, AnnealedSample, GrazingXRDScan,
                            file_name="lab.archive.json")
    print(project.schemas.names())
    print(AnnealedSample.describe())
    # --8<-- [end:custom_inherit_publish]
    assert lines(capsys) == [
        "['LabSample', 'Peak', 'XRDScan', 'AnnealedSample', 'GrazingXRDScan']",
        'AnnealedSample (section)',
        '  A sample after a furnace anneal.',
        '  extends  LabSample, EntryData, ArchiveSection',
        '  Quantities (6)',
        '    sample_id    str',
        '    mass         float [mg]',
        '    anneal_T     float [kelvin]',
        '    simulation   reference → System',
        '    anneal_time  float [minute]',
        '    atmosphere   enum',
    ]


def test_inherit_use(setup, my_lab_file, capsys):
    client, sample, u = setup
    from my_lab import AnnealedSample, GrazingXRDScan
    from schemas import LabSample, Peak, XRDScan

    project = Project.create(client=client, name="Si films, batch 5")
    project.schemas.publish(LabSample, Peak, XRDScan, AnnealedSample, GrazingXRDScan, file_name="lab.archive.json")
    # --8<-- [start:custom_inherit_use]
    from my_lab import AnnealedSample, GrazingXRDScan
    from schemas import LabSample, Peak

    film = AnnealedSample(sample_id="Si-F-05", mass=4.2 * u.mg, anneal_T=873.15 * u.K,
                          anneal_time=30 * u.minute, atmosphere="N2")
    film_entry = project.create_entry(film, file_name="film_05.archive.json")
    scan = GrazingXRDScan(sample=film_entry.data, incidence_angle=0.5 * u.degree,
                          peaks=[Peak(position=28.44 * u.degree, intensity=100.0)])
    scan_entry = project.create_entry(scan, file_name="gixrd_05.archive.json")

    print(isinstance(film_entry.data, LabSample), film_entry.data.anneal_time, film_entry.data.mass)
    print(scan_entry.data.method, scan_entry.data.n_peaks, scan_entry.data.sample.resolve().sample_id)
    print([entry.id for entry in project.entries.query.of_type(AnnealedSample)])
    # --8<-- [end:custom_inherit_use]
    assert lines(capsys) == [
        'True <Quantity 30.0 min> <Quantity 4.2 mg>',
        'GIXRD 1 Si-F-05',
        "['E_UP2_film_05']",
    ]


# ── schema files uploaded as raw files ────────────────────────────────────────
@pytest.fixture
def schema_files(setup):
    """The project UPL's schema and sample files, in the working folder."""
    import shutil

    for name in ("schema.archive.yaml", "sample_01.archive.yaml"):
        shutil.copy(FIXTURES / "si_eln" / name, name)
    return setup


def test_upload_schema_file(schema_files, capsys):
    client, sample, u = schema_files
    # --8<-- [start:custom_upload_files]
    project = Project.create(client=client, name="Si wafers, batch 6",
                             files=["schema.archive.yaml", "sample_01.archive.yaml"])
    print(project.schemas.names())
    for entry in project.entries:
        print(entry.mainfile, type(entry.data).__name__ if entry.metadata.entry_type != "Schema" else "Schema")
    # --8<-- [end:custom_upload_files]
    assert lines(capsys) == [
        "['LabSample', 'XRDScan', 'Peak']",
        'sample_01.archive.yaml LabSample',
        'schema.archive.yaml Schema',
    ]


def test_add_schema_file(schema_files, capsys):
    client, sample, u = schema_files
    # --8<-- [start:custom_add_schema_file]
    project = Project.create(client=client, name="Si wafers, batch 7")
    project.files.upload_files(files=["schema.archive.yaml"])          # the same as uploading in the GUI
    print(project.schemas.names(), project.schemas.reference("LabSample"))
    # --8<-- [end:custom_add_schema_file]
    assert lines(capsys) == [
        "['LabSample', 'XRDScan', 'Peak'] ../upload/raw/schema.archive.yaml#/definitions/section_definitions/0",
    ]
