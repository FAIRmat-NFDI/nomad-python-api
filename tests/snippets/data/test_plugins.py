"""CI-tested examples for "Oasis plugins": a lab plugin's sections, typed at runtime.

The examples run against a fake Oasis (``oasis_data``) with the plugin ``hu_lab``
installed: its schema package defines ``XPSMeasurement`` (an ``Measurement`` with
``Region`` and ``Peak`` subsections) and ``AngleResolvedXPS``, which extends it.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

from nomad_python_api import schema as schema_module

pytestmark = pytest.mark.snippet
OASIS = Path(__file__).parent / "fixtures" / "hu_oasis"


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture(autouse=True)
def fresh_registry():
    saved = dict(schema_module._REGISTRY)
    schema_module._REGISTRY.clear()
    yield
    schema_module._REGISTRY.clear()
    schema_module._REGISTRY.update(saved)
    for module in ("hu_lab_schemas", "my_xps", "wrong_schemas"):
        sys.modules.pop(module, None)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def hu_lab_schemas():
    """The schemas.py that schema_packages["hu_lab"].to_python() writes, importable as `hu_lab_schemas`."""
    return _load("hu_lab_schemas", OASIS / "hu_lab_schemas.py")


@pytest.fixture
def client(oasis_data, capsys):
    # --8<-- [start:plugins_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.data import Deployment, Entries, Entry, Project
    from nomad_python_api.identity import BearerTokenCredential
    from nomad_python_api.models import basesections

    credential = BearerTokenCredential(os.environ["NOMAD_OASIS_PAT"],
                                       endpoint="https://nomad.example.org/nomad-oasis/api/v1")
    client = NomadClient(credential=credential)
    # --8<-- [end:plugins_setup]
    with client:
        yield client, u, Deployment, Entries, Entry, Project, basesections
    capsys.readouterr()


# ── what the Oasis has ─────────────────────────────────────────────────────────
def test_deployment(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_deployment]
    deployment = Deployment(client=client)
    print(deployment.oasis, deployment.plugins.names)
    print(deployment.plugins["hu_lab"].describe())
    # --8<-- [end:plugins_deployment]
    assert lines(capsys) == [
        "True ['hu_lab']",
        'hu_lab (plugin)',
        '  Schemas and parsers of the surface lab.',
        '  version   0.3.0',
        '  homepage  https://example.org/hu-lab-plugin',
        '  Entry points (2)',
        '    SurfaceLabXPS  schema_package  XPS measurements of the surface lab: regions, fitted peaks, oxid…',
        '    hu_lab_xy      parser          Reads SpecsLab Prodigy .xy exports into XPSMeasurement.',
    ]


def test_package(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_package]
    package = Deployment(client=client).schema_packages["hu_lab"]
    print(package.describe())
    print(package.sections())
    # --8<-- [end:plugins_package]
    assert lines(capsys) == [
        'SurfaceLabXPS (schema package)',
        '  XPS measurements of the surface lab: regions, fitted peaks, oxide fraction.',
        '  id      hu_lab.schema_packages:xps',
        '  type    schema_package',
        '  plugin  hu_lab',
        '  Sections with data (2)',
        '    XPSMeasurement    hu_lab.schema_packages.xps.XPSMeasurement    2',
        '    AngleResolvedXPS  hu_lab.schema_packages.xps.AngleResolvedXPS  1',
        "[<class 'nomad_python_api.data._plugins.XPSMeasurement'>, <class 'nomad_python_api.data._plugins.AngleResolvedXPS'>]",
    ]


def test_class(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_class]
    XPSMeasurement = Deployment(client=client).schema_packages["hu_lab"].section("XPSMeasurement")
    print(XPSMeasurement.describe())
    # --8<-- [end:plugins_class]
    assert lines(capsys) == [
        'XPSMeasurement (section) hu_lab.schema_packages.xps.XPSMeasurement',
        '  An X-ray photoelectron spectroscopy measurement of a sample.',
        '  extends  Measurement, Activity, BaseSection, EntryData, ArchiveSection',
        '  Quantities (9)',
        '    datetime           datetime               The date and time when this activity was started.',
        '    description        str                    Any information that cannot be captured in the other…',
        '    lab_id             str                    An ID string that is unique at least for the lab that…',
        '    name               str                    A short human readable and descriptive name.',
        '    location           str                    location of the experiment.',
        '    method             str                    A short consistent handle for the applied method.',
        '    excitation_energy  float [electron_volt]  Photon energy of the X-ray source.',
        '    analyzer           enum                   The electron analyzer.',
        '    oxide_fraction     float                  Area fraction of the SiO2 component of Si 2p.',
        '  Subsections (5)',
        '    steps        ActivityStep[]              Any dependant step of an `Activity`.',
        '    instruments  InstrumentReference[]       A section used for referencing an Instrument.',
        '    results      MeasurementResult[]         A section for the results of an `Measurement` process.',
        '    samples      CompositeSystemReference[]  A section used for referencing a CompositeSystem.',
        '    regions      Region[]                    A core-level region of an XPS measurement.',
    ]


# ── read plugin data ───────────────────────────────────────────────────────────
def test_read(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_read]
    xps = Entry("E_xps", client=client).data
    print(type(xps).__name__, isinstance(xps, basesections.Measurement))
    print(xps.excitation_energy, xps.analyzer, xps.method, xps.datetime.date())
    # --8<-- [end:plugins_read]
    assert lines(capsys) == [
        'XPSMeasurement True',
        '<Quantity 1486.6 eV> Phoibos 150 XPS 2026-11-27',
    ]


def test_read_deep(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_read_deep]
    xps = Entry("E_xps", client=client).data
    for region in xps.regions:                          # Region subsections
        print(region.name, region.pass_energy, len(region.binding_energy), "points")
        for peak in region.peaks:                       # Peak subsections of each region
            print(f"  {peak.label:5} {peak.position.to(u.eV).magnitude:6.1f} eV  "
                  f"FWHM {peak.fwhm.to(u.eV).magnitude:.1f} eV  area {peak.area:.0f}")
    # --8<-- [end:plugins_read_deep]
    assert lines(capsys) == [
        'Si 2p <Quantity 20.0 eV> 6 points',
        '  Si      99.3 eV  FWHM 0.9 eV  area 1520',
        '  SiO2   103.4 eV  FWHM 1.6 eV  area 410',
        'O 1s <Quantity 20.0 eV> 4 points',
        '  SiO2   532.9 eV  FWHM 1.7 eV  area 2280',
    ]


def test_normalizer_value(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_normalized]
    xps = Entry("E_xps", client=client).data
    print(xps.oxide_fraction)                           # filled by the plugin's normalizer on the Oasis
    print(xps.m_definition.all_quantities["oxide_fraction"].description)
    # --8<-- [end:plugins_normalized]
    assert lines(capsys) == [
        '0.2124',
        "Area fraction of the SiO2 component of Si 2p. Computed by the plugin's normalizer.",
    ]


def test_reference(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_reference]
    xps = Entry("E_xps", client=client).data
    wafer = xps.samples[0].reference.resolve()          # samples come from basesections.Measurement
    print(type(wafer).__name__, wafer.lab_id)
    # --8<-- [end:plugins_reference]
    assert lines(capsys) == [
        'ELNSample HU-hd-20261126-W-03',
    ]


def test_subclass(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_subclass]
    xps = Entry("E_xps", client=client).data
    arxps = Entry("E_arxps", client=client).data
    print([cls.__name__ for cls in type(arxps).__mro__[:4]])
    print(isinstance(arxps, type(xps)), arxps.take_off_angle, arxps.oxide_fraction)
    # --8<-- [end:plugins_subclass]
    assert lines(capsys) == [
        "['AngleResolvedXPS', 'XPSMeasurement', 'Measurement', 'Activity']",
        'True <Quantity 60.0 deg> 0.3467',
    ]


def test_search(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_search]
    XPSMeasurement = Deployment(client=client).schema_packages["hu_lab"].section("XPSMeasurement")
    print([entry.id for entry in Entries(client=client).of_type(XPSMeasurement)])
    print([entry.id for entry in Entries(client=client).of_type(basesections.Measurement)])
    # --8<-- [end:plugins_search]
    assert lines(capsys) == [
        "['E_arxps', 'E_xps']",
        "['E_arxps', 'E_xps']",
    ]


def test_schema_operation(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_schema_rest_json]
    schema = client.metainfo.get_schema("hu_lab.schema_packages.xps.XPSMeasurement")   # GET /schemas/{id}
    print(schema["title"], schema["$id"].rsplit("/", 1)[-1])
    print(list(schema["properties"]), list(schema["$defs"]))
    print(schema["properties"]["excitation_energy"])
    # --8<-- [end:plugins_schema_rest_json]
    assert lines(capsys) == [
        'XPSMeasurement hu_lab.schema_packages.xps.XPSMeasurement@1a72b7613be250e5a2d669b9c5c34915f0564ed8',
        "['excitation_energy', 'analyzer', 'oxide_fraction', 'regions'] ['hu_lab.schema_packages.xps.Region', 'hu_lab.schema_packages.xps.Peak']",
        "{'description': 'Photon energy of the X-ray source.', 'nomad_type': 'float64', '$id': 'https://nomad.example.org/nomad-oasis/api/v1/schemas/hu_lab.schema_packages.xps.XPSMeasurement.excitation_energy@24067c817c056e0995c1ca8daeece483bec6d847', 'type': 'number', 'unit': 'electron_volt'}",
    ]


# ── your own classes ───────────────────────────────────────────────────────────
def test_to_python(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_to_python]
    package = Deployment(client=client).schema_packages["hu_lab"]
    package.to_python("hu_lab_schemas.py")
    print(Path("hu_lab_schemas.py").read_text(encoding="utf-8").count("class "))
    # --8<-- [end:plugins_to_python]
    assert lines(capsys) == [
        '4',
    ]
    assert Path("hu_lab_schemas.py").read_text(encoding="utf-8") == (OASIS / "hu_lab_schemas.py").read_text(
        encoding="utf-8")


def test_own_classes(client, hu_lab_schemas, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_own_classes]
    from hu_lab_schemas import Peak, XPSMeasurement

    xps = Entry("E_xps", client=client).data
    print(isinstance(xps, XPSMeasurement), isinstance(xps.regions[0].peaks[0], Peak))
    print(xps.excitation_energy.eV)                     # your editor knows the type
    # --8<-- [end:plugins_own_classes]
    assert lines(capsys) == [
        'True True',
        '1486.6',
    ]


def test_drift(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_drift]
    from typing import Annotated

    from nomad_python_api.exceptions import SchemaMismatchError
    from nomad_python_api.models import data
    from nomad_python_api.schema import CustomSection, unit
    from nomad_python_api.units import Quantity

    class XPSMeasurement(CustomSection, basesections.Measurement, data.EntryData,
                         name="hu_lab.schema_packages.xps.XPSMeasurement"):
        excitation_energy: Annotated[Quantity, unit("degree")]      # wrong kind of unit

    try:
        Entry("E_xps", client=client).data
    except SchemaMismatchError as error:
        print(error)
    # --8<-- [end:plugins_drift]
    assert lines(capsys) == [
        "XPSMeasurement does not match its schema in NOMAD: 'excitation_energy' has unit electron_volt in the schema, not a unit like degree",
    ]


def test_create(client, hu_lab_schemas, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_create]
    from hu_lab_schemas import Peak, Region, XPSMeasurement

    project = Project("UPX", client=client)
    xps = XPSMeasurement(name="XPS of W-03 after HF dip", method="XPS", excitation_energy=1486.6 * u.eV,
                         analyzer="Phoibos 150",
                         regions=[Region(name="Si 2p", pass_energy=20 * u.eV,
                                         peaks=[Peak(label="Si", position=99.3 * u.eV, area=1700.0)])])
    entry = project.create_entry(xps, file_name="xps_04.archive.json")
    print(entry.metadata.entry_type, type(entry.data).__name__, entry.data.regions[0].peaks[0].position)
    # --8<-- [end:plugins_create]
    assert lines(capsys) == [
        'XPSMeasurement XPSMeasurement <Quantity 99.3 eV>',
    ]


def test_extend(client, hu_lab_schemas, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    _load("my_xps", OASIS / "my_xps.py")
    # --8<-- [start:plugins_extend]
    from hu_lab_schemas import Region, XPSMeasurement
    from my_xps import DepthProfileXPS

    project = Project("UPX", client=client)
    project.schemas.publish(DepthProfileXPS, file_name="depth_profile.archive.json")
    step = DepthProfileXPS(name="W-03 after 60 s sputtering", sputter_time=60 * u.s, sputter_energy=500 * u.eV,
                           excitation_energy=1486.6 * u.eV, regions=[Region(name="Si 2p")])
    entry = project.create_entry(step, file_name="depth_060s.archive.json")
    data = entry.data
    print(type(data).__name__, isinstance(data, XPSMeasurement), isinstance(data, basesections.Measurement))
    print(data.method, data.sputter_time, data.excitation_energy)
    # --8<-- [end:plugins_extend]
    assert lines(capsys) == [
        'DepthProfileXPS True True',
        'XPS depth profile <Quantity 60.0 s> <Quantity 1486.6 eV>',
    ]


# ── search plugin quantities ───────────────────────────────────────────────────
def test_search_quantities(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_search_quantities]
    print(Deployment(client=client).search_quantities(dynamic=True, text="peaks").describe())
    # --8<-- [end:plugins_search_quantities]
    assert lines(capsys) == [
        'Search quantities (catalog)',
        '  Search quantities (8)',
        '    data.regions.peaks.label#hu_lab.schema_packages.xps.AngleResolvedXPS     string                 dynamic  The chemical state the component is ass…',
        '    data.regions.peaks.position#hu_lab.schema_packages.xps.AngleResolvedXPS  float [electron_volt]  dynamic  Binding energy of the peak maximum.',
        '    data.regions.peaks.fwhm#hu_lab.schema_packages.xps.AngleResolvedXPS      float [electron_volt]  dynamic  Full width at half maximum.',
        '    data.regions.peaks.area#hu_lab.schema_packages.xps.AngleResolvedXPS      float                  dynamic  Integrated area after background subtra…',
        '    data.regions.peaks.label#hu_lab.schema_packages.xps.XPSMeasurement       string                 dynamic  The chemical state the component is ass…',
        '    data.regions.peaks.position#hu_lab.schema_packages.xps.XPSMeasurement    float [electron_volt]  dynamic  Binding energy of the peak maximum.',
        '    data.regions.peaks.fwhm#hu_lab.schema_packages.xps.XPSMeasurement        float [electron_volt]  dynamic  Full width at half maximum.',
        '    data.regions.peaks.area#hu_lab.schema_packages.xps.XPSMeasurement        float                  dynamic  Integrated area after background subtra…',
    ]


def test_search_fields(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections, = client
    # --8<-- [start:plugins_search_fields]
    from nomad_python_api.data import F

    package = Deployment(client=client).schema_packages["hu_lab"]
    XPSMeasurement = package.section("XPSMeasurement")
    AngleResolvedXPS = package.section("AngleResolvedXPS")

    energy = F.of(XPSMeasurement).excitation_energy
    print(energy.path)
    print([e.id for e in Entries(client=client).filter(energy > 1.4 * u.keV)])
    oxide = F.of(XPSMeasurement).regions.peaks.position.between(103 * u.eV, 104 * u.eV)
    print([e.id for e in Entries(client=client).filter(oxide)])
    print([e.id for e in Entries(client=client).filter(F.of(AngleResolvedXPS).take_off_angle >= 45 * u.degree)])
    # --8<-- [end:plugins_search_fields]
    assert lines(capsys) == [
        'data.excitation_energy#hu_lab.schema_packages.xps.XPSMeasurement',
        "['E_xps']",
        "['E_xps']",
        "['E_arxps']",
    ]


def test_search_field_describe(client, capsys):
    client, u, Deployment, Entries, Entry, Project, basesections = client
    # --8<-- [start:plugins_search_field_describe]
    from nomad_python_api.data import F

    XPSMeasurement = Deployment(client=client).schema_packages["hu_lab"].section("XPSMeasurement")
    print(F.of(XPSMeasurement).regions.peaks.position.describe())
    # --8<-- [end:plugins_search_field_describe]
    assert lines(capsys) == [
        'data.regions.peaks.position#hu_lab.schema_packages.xps.XPSMeasurement (search field)',
        '  Binding energy of the peak maximum.',
        '  type  float',
        '  unit  electron_volt',
    ]
