"""Executable examples: untyped data, re-running scripts, and schemas from other users and projects."""

import importlib
import json
import sys

import pytest
from nomad.datamodel.data import EntryData
from nomad.metainfo import Quantity

from nomad_python_api.data import Entry, Project

pytestmark = pytest.mark.snippet


class LabZeiss(EntryData):
    """User A's lab sample."""

    sample_id = Quantity(type=str)
    thickness = Quantity(type=float, unit="nm")


def test_model_not_installed(oasis_data, capsys):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_OASIS_PAT"],
                                       endpoint="https://nomad.example.org/nomad-oasis/api/v1")
    with NomadClient(credential=credential) as client:
        import warnings

        warnings.simplefilter("ignore")
        # --8<-- [start:anywhere_untyped]
        from nomad_python_api.data import Entry
        from nomad_python_api.exceptions import ModelNotInstalledError

        entry = Entry("E_xps", client=client)
        print(entry.data["name"])                           # by key: always works
        print(entry.at("#/data/name"))                      # by path: always works
        print(entry.data.raw.name)                          # dot access, explicitly raw
        try:
            entry.data.name                                 # typed access needs the model
        except ModelNotInstalledError as error:
            print(error)
        # --8<-- [end:anywhere_untyped]

    out = capsys.readouterr().out.splitlines()
    assert out[0] == out[1] == out[2]
    assert out[3] == ("/data is hu_lab.schema_packages.xps.XPSMeasurement, whose model is not available here, "
                      "so typed access (.name) is not possible.")
    assert "nomad-api plugins sync --url https://nomad.example.org/nomad-oasis/api/v1" in out[4]
    assert out[5].strip().startswith('Read it untyped: entry.at("#/data")')


def test_rerun_without_overwriting(client, capsys):
    # --8<-- [start:anywhere_replace]
    from nomad.datamodel.metainfo.eln import ELNSample
    from nomad_python_api.data import Entry, Project

    project = Project("UP1", client=client)
    Entry.create(project=project, data=ELNSample(name="Wafer W-11", lab_id="W-11"), file_name="wafer_w11")
    try:
        Entry.create(project=project, data=ELNSample(name="Wafer W-11 (rerun)", lab_id="W-11"),
                     file_name="wafer_w11")
    except FileExistsError as error:
        print(error)

    entry = Entry.create(project=project, data=ELNSample(name="Wafer W-11 (rerun)", lab_id="W-11"),
                         file_name="wafer_w11", replace_existing=True)
    print(entry.data.name)
    # --8<-- [end:anywhere_replace]

    assert capsys.readouterr().out.splitlines() == [
        "wafer_w11.archive.json already exists in project UP1. Pass replace_existing=True to replace it "
        "(NOMAD then reprocesses it as the same entry).",
        "Wafer W-11 (rerun)"]


def _user_a_schema(client):
    project = Project("UP1", client=client)
    lab = project.schemas.create(LabZeiss, file_name="lab_zeiss", package_name="lab_zeiss")
    entry = Entry.create(project=project, data=LabZeiss(sample_id="A-1", thickness=120.0), schema=lab,
                         file_name="a_1")
    return project, lab, entry


def test_reach_a_schema_from_anywhere(client, capsys):
    project, lab, sample_entry = _user_a_schema(client)
    schema_entry = lab.entry
    definition_id = next(d["definition_id"] for d in client.entries.get(sample_entry.id).data["section_defs"]
                         if d["definition_qualified_name"].endswith(".LabZeiss"))
    # --8<-- [start:anywhere_resolve]
    data = client.data
    found = [
        data.schema_package(definition_id),                                   # NOMAD's definition ID
        data.schema_package(Project("UP1", client=client), path="lab_zeiss.archive.json"),
        data.schema_package(Project("UP1", client=client)["lab_zeiss.archive.json"]),   # the file
        data.schema_package(Entry(schema_entry.id, client=client)),           # the schema file's entry
        data.schema_package(Entry(sample_entry.id, client=client)),           # an entry that uses it
        data.schema_package("../uploads/UP1/raw/lab_zeiss.archive.json#/definitions/section_definitions/0"),
    ]
    for package in found:
        print(package.project.id, package.path, [cls.__name__ for cls in package.sections])
    # --8<-- [end:anywhere_resolve]

    out = capsys.readouterr().out.splitlines()
    assert out == ["UP1 lab_zeiss.archive.json ['LabZeiss']"] * 6


def test_same_class_name_in_two_projects(client, capsys):
    project_a, lab_a, entry_a = _user_a_schema(client)
    project_b = Project("UPL", client=client)                           # user B, another project
    lab_b = project_b.schemas.create(LabZeiss, file_name="lab_zeiss", package_name="lab_zeiss")
    Entry.create(project=project_b, data=LabZeiss(sample_id="B-1", thickness=80.0), schema=lab_b, file_name="b_1")
    # --8<-- [start:anywhere_two_users]
    from nomad_python_api.data import Entries

    a = lab_a.section("LabZeiss")                    # user A's LabZeiss
    print(sorted(e.project.id for e in Entries(client=client).of_type(a)))
    # --8<-- [end:anywhere_two_users]

    assert capsys.readouterr().out.splitlines() == ["['UP1']"]
    by_name = sorted(e.project.id for e in Entries(client=client).filter(entry_type="LabZeiss"))
    assert by_name == ["UP1", "UPL"]                 # the short name alone mixes both users


def test_generate_a_module_and_inject_it(client, tmp_path, monkeypatch, capsys):
    project_a, lab_a, _ = _user_a_schema(client)
    monkeypatch.syspath_prepend(str(tmp_path))
    # --8<-- [start:anywhere_module]
    package = client.data.schema_package(Project("UP1", client=client), path="lab_zeiss.archive.json")
    package.to_module(tmp_path / "lab_zeiss_module.py", binding_name="LabZeiss")
    # equivalent: nomad-api schema generate --project UP1 --path lab_zeiss.archive.json \
    #                 --binding-name LabZeiss --output lab_zeiss_module.py
    # --8<-- [end:anywhere_module]
    module = importlib.import_module("lab_zeiss_module")
    # --8<-- [start:anywhere_inject]
    from lab_zeiss_module import LabZeiss              # generated: records where it came from

    mine = Project("UPL", client=client)               # your project, someone else's schema
    entry = Entry.create(project=mine, data=LabZeiss(sample_id="C-1", thickness=95.0),
                         schema=LabZeiss, file_name="c_1")
    used = client.data.schema_package(entry)           # the schema the new entry uses
    print(used.project.id, used.path)

    typed = Entry.get(entry.id, client=client, schema=LabZeiss)
    print(typed.data.sample_id, typed.data.thickness)
    print(sorted(e.project.id for e in client.data.entries.of_type(LabZeiss)))
    # --8<-- [end:anywhere_inject]

    out = capsys.readouterr().out.splitlines()
    assert out == ["UP1 lab_zeiss.archive.json", "C-1 95.0 nanometer", "['UP1', 'UPL']"]
    written = json.loads(Project("UPL", client=client)["c_1.archive.json"].read_text())
    assert written["data"]["m_def"] == "../uploads/UP1/raw/lab_zeiss.archive.json#/definitions/section_definitions/0"
    assert module.LabZeiss_Data.model is module.LabZeiss
    sys.modules.pop("lab_zeiss_module", None)


def test_a_changed_schema_asks_to_regenerate(client, tmp_path, monkeypatch):
    from nomad_python_api.exceptions import SchemaMismatchError

    project_a, lab_a, _ = _user_a_schema(client)
    monkeypatch.syspath_prepend(str(tmp_path))
    lab_a.to_module(tmp_path / "lab_zeiss_old.py")
    old = importlib.import_module("lab_zeiss_old")

    class LabZeissV2(EntryData):
        sample_id = Quantity(type=str)
        thickness = Quantity(type=float, unit="nm")
        operator = Quantity(type=str)

    LabZeissV2.m_def.name = "LabZeiss"
    project_a.schemas.create(LabZeissV2, file_name="lab_zeiss", package_name="lab_zeiss", replace_existing=True)
    new_entry = Entry.create(project=project_a, data=project_a.schemas["LabZeiss"](sample_id="A-2"),
                             file_name="a_2")
    with pytest.raises(SchemaMismatchError, match="generate it again"):
        Entry.get(new_entry.id, client=client, schema=old.LabZeiss)
    sys.modules.pop("lab_zeiss_old", None)


def test_schema_cache(client, tmp_path, monkeypatch):
    from nomad_python_api import schema_tools

    monkeypatch.setattr(schema_tools, "schema_cache_dir", lambda: tmp_path / "cache" / "schemas")
    _user_a_schema(client)
    written = client.data.schema_package(Project("UP1", client=client), path="lab_zeiss.archive.json") \
        .to_module("lab_zeiss_cached", cache=True)
    assert written[0] == tmp_path / "cache" / "schemas" / "nomad_schemas" / "lab_zeiss_cached.py"
    purelib = tmp_path / "site-packages"
    purelib.mkdir()
    monkeypatch.setattr("sysconfig.get_paths", lambda: {"purelib": str(purelib)})
    folder = schema_tools.enable_schema_cache(permanent=True)
    assert (purelib / "nomad_schemas.pth").read_text(encoding="utf-8").strip() == str(folder)
    module = importlib.import_module("nomad_schemas.lab_zeiss_cached")
    assert module.LabZeiss.m_def.name == "LabZeiss"
    for name in [m for m in sys.modules if m == "nomad_schemas" or m.startswith("nomad_schemas.")]:
        sys.modules.pop(name)
    sys.path.remove(str(folder))
