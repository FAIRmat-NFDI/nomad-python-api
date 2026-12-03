"""Executable examples for native stored and local NOMAD schemas."""

import json
import numpy as np
from nomad.datamodel.data import EntryData
from nomad.metainfo import MSection, Package, Quantity, Section

from nomad_python_api.data import Entry, Project
from nomad_python_api.schema import normalize
from nomad_python_api.data._schemas import definitions_document


# --8<-- [start:custom_definition]
class LabSample(EntryData):
    """A local native Metainfo class, as an Oasis plugin would distribute it."""

    m_def = Section(description="A sample defined with NOMAD Metainfo.")
    sample_id = Quantity(type=str)
    mass = Quantity(type=np.float64, unit="milligram")
# --8<-- [end:custom_definition]


# --8<-- [start:custom_inheritance]
class AnnealedSample(LabSample):
    """A native specialization; an Oasis plugin can publish the same pattern."""

    m_def = Section(description="A sample after a furnace anneal.")
    anneal_temperature = Quantity(type=np.float64, unit="kelvin")

    def normalize(self, archive, logger) -> None:
        if self.sample_id:
            self.sample_id = self.sample_id.strip().upper()
# --8<-- [end:custom_inheritance]


def test_native_schema_class(capsys):
    # --8<-- [start:custom_native]
    from nomad_python_api import units as u

    sample = LabSample(sample_id="sample-001", mass=12.5)

    print(isinstance(sample, MSection))
    print(sample.sample_id)
    print(sample.mass.to(u.gram))
    print(sample.m_def.qualified_name())
    # --8<-- [end:custom_native]

    assert capsys.readouterr().out.splitlines()[:3] == ["True", "sample-001", "0.0125 gram"]


def test_schema_package_round_trip():
    # --8<-- [start:custom_package]
    document = definitions_document([LabSample], "laboratory")
    package = Package.m_from_dict(document)
    sample_definition = package.section_definitions[0]

    print(sample_definition.name)
    print(sample_definition.all_quantities["mass"].unit)
    # --8<-- [end:custom_package]

    assert sample_definition.name == "LabSample"
    assert str(sample_definition.all_quantities["mass"].unit) == "milligram"


def test_unknown_oasis_schema_is_explicit_mapping(client):
    # --8<-- [start:custom_unknown]
    data = client.data.entry("E_sample").data

    if isinstance(data, dict):
        print(data.get("sample_id"))
        print("Install the Oasis plugin wheel for native Python types.")
    else:
        print(type(data).__name__)
    # --8<-- [end:custom_unknown]

    assert isinstance(data, (dict, MSection))


def test_inherit_and_normalize_native_schema():
    # --8<-- [start:custom_inherit_normalize]
    sample = AnnealedSample(
        sample_id=" sample-002 ",
        mass=8.4,
        anneal_temperature=873.15,
    )

    normalize(sample)  # Explicit: local normalizers are never run silently.

    print(sample.sample_id)
    print(sample.mass)
    print(sample.anneal_temperature)
    print(isinstance(sample, LabSample))
    # --8<-- [end:custom_inherit_normalize]

    assert sample.sample_id == "SAMPLE-002"


def test_create_schema_and_entry(client, capsys):
    # --8<-- [start:custom_create_schema]
    from nomad_python_api.data import ArchiveFormat, Entry, Project

    project = Project("UP1", client=client)

    lab = project.schemas.create(
        LabSample,
        file_name="laboratory_schema",        # the SDK adds .archive.yaml
        format=ArchiveFormat.YAML,
        package_name="laboratory",
    )
    print(lab.status())
    print([section.__name__ for section in lab.sections])
    # --8<-- [end:custom_create_schema]

    # --8<-- [start:custom_create_entry]
    entry = Entry.create(
        project=project,
        data=LabSample(sample_id="sample-003", mass=10.2),   # your local class
        schema=lab,                                          # checked against the stored schema
        file_name="sample_003",                              # → sample_003.archive.json
    )
    print(entry.mainfile)
    print(entry.data.sample_id, entry.data.mass)
    # --8<-- [end:custom_create_entry]

    out = capsys.readouterr().out.splitlines()
    assert out[:2] == ["ProcessingStatus(status='SUCCESS', errors=())", "['LabSample']"]
    assert out[2:] == ["sample_003.archive.json", "sample-003 10.2 milligram"]
    written = json.loads(project["sample_003.archive.json"].read_text())
    assert written["data"]["m_def"] == "../upload/raw/laboratory_schema.archive.yaml#/definitions/section_definitions/0"

    entry.data.mass = 11.0                                  # saving keeps the file's reference
    entry.save_changes()
    rewritten = json.loads(project["sample_003.archive.json"].read_text())
    assert rewritten["data"]["m_def"] == written["data"]["m_def"] and rewritten["data"]["mass"] == 11.0


def test_create_entry_from_values(client, capsys):
    # --8<-- [start:custom_create_dict]
    from nomad.datamodel.metainfo.eln import ELNSample
    from nomad_python_api.data import Entry, Project

    entry = Entry.create(
        project=Project("UP1", client=client),
        data={"name": "Wafer W-05", "lab_id": "W-05"},   # plain values, e.g. from a CSV row
        schema=ELNSample,                               # every field is checked before upload
        file_name="wafer_w05",
    )
    print(type(entry.data).__name__, entry.data.lab_id)
    # --8<-- [end:custom_create_dict]

    assert capsys.readouterr().out.splitlines() == ["ELNSample W-05"]


def test_create_entry_with_embedded_schema(client, capsys):
    # --8<-- [start:custom_create_embed]
    from nomad_python_api.data import ArchiveFormat, Entry, Project

    entry = Entry.create(
        project=Project("UP1", client=client),
        data=LabSample(sample_id="sample-006", mass=4.2),
        schema="embed",                 # the class definition goes into the same file
        file_name="sample_006",
        format=ArchiveFormat.YAML,
    )
    print(entry.mainfile)
    print(entry.data.sample_id)
    # --8<-- [end:custom_create_embed]

    assert capsys.readouterr().out.splitlines() == ["sample_006.archive.yaml", "sample-006"]


def test_read_with_injected_schema(client, capsys):
    from nomad.datamodel.metainfo.eln import ELNSample

    Project("UP1", client=client).create_entry(ELNSample(name="Wafer W-07", lab_id="W-07"), file_name="wafer_w07")
    entry_id = Project("UP1", client=client)["wafer_w07.archive.json"].entry.id
    # --8<-- [start:custom_get]
    from nomad.datamodel.metainfo.eln import ELNSample
    from nomad_python_api.data import Entry

    entry = Entry.get(entry_id, client=client, schema=ELNSample)   # Entry[ELNSample]
    print(entry.data.lab_id)                                       # typed as ELNSample
    # --8<-- [end:custom_get]

    assert capsys.readouterr().out.splitlines() == ["W-07"]


def test_validation_errors(client, capsys):
    import pytest
    from nomad.datamodel.metainfo.eln import ELNSample
    from nomad.metainfo import MSection as PlainSection
    from nomad_python_api.exceptions import SchemaMismatchError

    project = Project("UP1", client=client)
    # --8<-- [start:custom_errors_typo]
    try:
        Entry.create(project=project, data={"name": "W-8", "lab_idd": "W-08"}, schema=ELNSample,
                     file_name="wafer_w08")
    except SchemaMismatchError as error:
        print(error)
    # --8<-- [end:custom_errors_typo]

    # --8<-- [start:custom_errors_type]
    try:
        Entry.create(project=project, data={"sample_id": "S-9", "mass": "heavy"}, schema=LabSample,
                     file_name="sample_009")
    except SchemaMismatchError as error:
        print(error)
    # --8<-- [end:custom_errors_type]

    # --8<-- [start:custom_errors_attribute]
    sample = LabSample(sample_id="S-10", mass=1.0)
    sample.masss = 2.0                       # typo: nomad-lab would silently drop it
    try:
        Entry.create(project=project, data=sample, schema="embed", file_name="sample_010")
    except SchemaMismatchError as error:
        print(error)
    # --8<-- [end:custom_errors_attribute]

    class Loose(PlainSection):
        title = Quantity(type=str)

    with pytest.raises(SchemaMismatchError, match="does not derive from EntryData"):
        Entry.create(project=project, data=Loose(title="x"), schema="embed", file_name="loose")

    out = capsys.readouterr().out.splitlines()
    assert "lab_idd: no such field (did you mean 'lab_id'?)" in out[0]
    assert "mass: expects float, got str 'heavy'" in out[1]
    assert "masss: no such field in LabSample (did you mean 'mass'?)" in out[2]


def test_processing_failure(client, capsys):
    # --8<-- [start:custom_errors_processing]
    from nomad_python_api.data import Project
    from nomad_python_api.exceptions import ProcessingFailedError

    broken = {"definitions": {"name": "broken", "section_definitions": [
        {"name": "Thing", "base_sections": ["nomad.datamodel.data.NoSuchBase"]}]}}
    project = Project("UP1", client=client)
    path = project.files.create_folder("drafts")
    try:
        import json, pathlib, tempfile
        with tempfile.TemporaryDirectory() as folder:
            schema_file = pathlib.Path(folder) / "broken.archive.json"
            schema_file.write_text(json.dumps(broken), encoding="utf-8")
            project.schemas.upload(schema_file, folder="drafts")
    except ProcessingFailedError as error:
        print(error)
    # --8<-- [end:custom_errors_processing]

    assert capsys.readouterr().out.splitlines() == [
        "NOMAD could not process drafts/broken.archive.json: Archive contains definitions that have validation errors"]


def test_edit_archive_json_custom_data(client):
    from nomad.datamodel.metainfo.eln import ELNSample

    # --8<-- [start:custom_edit]
    project = Project("UP1", client=client)
    entry = project.create_entry(
        ELNSample(name="Silicon wafer", lab_id="sample-004"),
        file_name="sample_004.archive.json",
    )
    data = entry.data

    if isinstance(data, MSection):
        data.lab_id = "sample-004-reviewed"
        print(data.lab_id)
        entry.save_changes()
    else:
        print("Install or load the matching schema before typed editing.")
    # --8<-- [end:custom_edit]

    assert data.lab_id == "sample-004-reviewed"


def test_create_entry_refuses_an_unpublished_class(client):
    import pytest

    project = Project("UP1", client=client)
    with pytest.raises(ValueError, match="store it once, then use it everywhere"):
        project.create_entry(LabSample(sample_id="s-9", mass=1.0), file_name="s_9")


def test_two_schema_files_with_the_same_class_name_are_not_guessed(client):
    import pytest

    project = Project("UP1", client=client)
    project.schemas.create(LabSample, file_name="lab_a", package_name="lab_a")
    project.schemas.create(LabSample, file_name="lab_b", package_name="lab_b")
    with pytest.raises(LookupError, match=r"several schema files .*lab_a\.archive\.json, lab_b\.archive\.json"):
        project.schemas["LabSample"]
    by_file = {package.path: package for package in project.schemas.packages}
    assert by_file["lab_b.archive.json"].section("LabSample").m_def.name == "LabSample"
