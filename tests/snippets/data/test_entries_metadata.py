"""CI-tested examples for "Entries and metadata".

The page shows the setup once (``entries_setup``); the other examples run with the
``client`` it creates. Tabs show equivalent forms of the same call.
"""

import zipfile

import pytest

from nomad_python_api.data import Entries, Entry, F, Project

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:entries_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Entries, Entry, F, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:entries_setup]
    with client:
        yield client
    capsys.readouterr()


# ── name an entry ──────────────────────────────────────────────────────────────
def test_entry_forms(client, capsys):
    # --8<-- [start:entries_form_id]
    result = client.entries.get(entry="E_relax")
    # --8<-- [end:entries_form_id]
    # --8<-- [start:entries_form_reference]
    result = client.entries.get(entry="nomad:/uploads/UP1/archive/E_relax")
    # --8<-- [end:entries_form_reference]
    # --8<-- [start:entries_form_object]
    entry = Entry("E_relax", client=client)
    result = client.entries.get(entry=entry)
    # --8<-- [end:entries_form_object]
    # --8<-- [start:entries_form_mainfile]
    entry = Project("UP1", client=client)["relax/vasprun.xml"].entry
    result = client.entries.get(entry=entry)
    # --8<-- [end:entries_form_mainfile]
    # --8<-- [start:entries_form_dict]
    result = client.entries.get(entry={"entry_id": "E_relax"})
    # --8<-- [end:entries_form_dict]
    print(result.entry_id)
    assert lines(capsys) == ["E_relax"]


# ── whose data ─────────────────────────────────────────────────────────────────
def test_owner_public(client, capsys):
    # --8<-- [start:entries_owner_public]
    print("public:", Entries(client=client, owner="public").filter(F.upload_id == "UP1").count())
    # --8<-- [end:entries_owner_public]
    assert lines(capsys) == ["public: 0"]


def test_owner_visible(client, capsys):
    # --8<-- [start:entries_owner_visible]
    print("visible:", Entries(client=client).filter(F.upload_id == "UP1").count())      # the default
    # --8<-- [end:entries_owner_visible]
    assert lines(capsys) == ["visible: 1"]


def test_owner_user(client, capsys):
    # --8<-- [start:entries_owner_user]
    print("mine:", Entries(client=client, owner="user").filter(F.upload_id == "UP1").count())
    # --8<-- [end:entries_owner_user]
    assert lines(capsys) == ["mine: 1"]


def test_owner_operation(client, capsys):
    # --8<-- [start:entries_owner_operation]
    page = client.entries.query(query=F.upload_id == "UP1")                 # NOMAD's default: public
    print("public:", page.pagination.total)
    # --8<-- [end:entries_owner_operation]
    assert lines(capsys) == ["public: 0"]


# ── search ─────────────────────────────────────────────────────────────────────
def test_search(client, capsys):
    # --8<-- [start:entries_search]
    for entry in Entries(client=client).filter(F.upload_id == "UP1"):
        metadata = entry.metadata
        print(entry.id, metadata.mainfile, metadata.results.material.chemical_formula_hill)
    # --8<-- [end:entries_search]
    assert lines(capsys) == ["E_relax relax/vasprun.xml Si2"]


def test_search_elements(client, capsys):
    # --8<-- [start:entries_search_elements]
    found = Entries(client=client).filter(
        F.results.material.elements.contains("Si"),
        F.results.method.simulation.program_name == "VASP",
    ).limit(100)                                   # stop after 100 entries
    print(found.to_table(F.results.material.chemical_formula_hill))
    # --8<-- [end:entries_search_elements]
    assert lines(capsys) == ["entry_id  results.material.chemical_formula_hill",
                             "--------  --------------------------------------",
                             "E_relax   Si2", "E_dos     Si2"]


def test_search_operation(client, capsys):
    # --8<-- [start:entries_search_operation]
    page = client.entries.query(
        owner="visible",
        query=F.upload_id == "UP1",
        required=[F.entry_id, F.mainfile],
        pagination={"page_size": 10, "order_by": "upload_create_time", "order": "desc"},
    )
    print("total:", page.pagination.total, [Entry(hit, client=client) for hit in page.data])
    # --8<-- [end:entries_search_operation]
    assert lines(capsys) == ["total: 1 [<Entry E_relax>]"]


def test_search_rest_json(client, capsys):
    # --8<-- [start:entries_search_rest_json]
    found = client.entries.iter_query(
        owner="visible",
        query={"upload_id": "UP1"},
        required={"include": ["entry_id", "mainfile", "results.material"]},
    )
    for metadata in found:
        formula = metadata["results"]["material"]["chemical_formula_hill"]
        print(metadata["entry_id"], metadata["mainfile"], formula)
    # --8<-- [end:entries_search_rest_json]
    assert lines(capsys) == ["E_relax relax/vasprun.xml Si2"]


def test_search_objects(client, capsys):
    # --8<-- [start:entries_search_objects]
    for entry in Entries(client=client).filter(F.upload_id == "UP1"):
        print(entry, entry.folder)                  # each result is an Entry: go on to its files
    # --8<-- [end:entries_search_objects]
    assert lines(capsys) == ["<Entry E_relax relax/vasprun.xml> <RawDir UP1:relax/>"]


# ── one entry ──────────────────────────────────────────────────────────────────
def test_get_object(client, capsys):
    # --8<-- [start:entries_get_object]
    metadata = Entry("E_relax", client=client).metadata
    print(metadata.mainfile, metadata.parser_name, metadata.entry_type)
    print(metadata.results.material.chemical_formula_hill, metadata.upload_create_time.date())
    # --8<-- [end:entries_get_object]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp GeometryOptimization", "Si2 2026-11-18"]


def test_get_rest_json(client, capsys):
    # --8<-- [start:entries_get_rest_json]
    metadata = client.entries.get(entry="E_relax", include=["mainfile", "parser_name", "entry_type"]).data
    print(metadata["mainfile"], metadata["parser_name"], metadata["entry_type"])
    # --8<-- [end:entries_get_rest_json]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp GeometryOptimization"]


# ── statistics ─────────────────────────────────────────────────────────────────
def test_aggregate(client, capsys):
    # --8<-- [start:entries_aggregate]
    print(Entries(client=client).count_by(F.results.material.elements))
    print(Entries(client=client).filter(F.upload_id == "UPL").count_by(F.entry_type))
    # --8<-- [end:entries_aggregate]
    assert lines(capsys) == ["{'Si': 3}", "{'LabSample': 2, 'ELNAnalysis': 1, 'ELNProcess': 1, 'ELNSample': 1, "
                             "'Schema': 1, 'XRDScan': 1}"]


def test_aggregate_rest_json(client, capsys):
    # --8<-- [start:entries_aggregate_rest_json]
    page = client.entries.query(
        owner="visible",
        pagination={"page_size": 0},                    # statistics only, no entries
        aggregations={"elements": {"terms": {"quantity": "results.material.elements"}}},
    )
    for bucket in page.aggregations["elements"]["terms"]["data"]:
        print(bucket["value"], bucket["count"])
    # --8<-- [end:entries_aggregate_rest_json]
    assert lines(capsys) == ["Si 3"]


# ── edit ───────────────────────────────────────────────────────────────────────
def test_edit_object(client, capsys):
    # --8<-- [start:entries_edit_object]
    metadata = Entry("E_relax", client=client).metadata
    metadata.comment = "PBE, ENCUT 520 eV"
    print(metadata.save_changes().comment)
    # --8<-- [end:entries_edit_object]
    assert lines(capsys) == ["PBE, ENCUT 520 eV"]


def test_edit_query(client, capsys):
    # --8<-- [start:entries_edit_query]
    Entries(client=client, owner="user").filter(F.upload_id == "UP1").set_metadata(comment="PBE, ENCUT 520 eV")
    print(Entry("E_relax", client=client).refresh().metadata.comment)
    # --8<-- [end:entries_edit_query]
    assert lines(capsys) == ["PBE, ENCUT 520 eV"]


def test_edit_verify(client, nomad_data, capsys):
    # --8<-- [start:entries_edit_verify]
    Entries(client=client).filter(F.upload_id == "UP1").set_metadata(comment="PBE", verify_only=True)
    print(Entry("E_relax", client=client).metadata.comment)          # unchanged
    # --8<-- [end:entries_edit_verify]
    assert lines(capsys) == ["None"]


def test_edit_rest_json(client, capsys):
    # --8<-- [start:entries_edit_rest_json]
    entries = list(Project("UP1", client=client).entries)
    client.entries.edit(metadata={"references": {"add": ["https://doi.org/10.1103/PhysRevB.54.11169"]}},
                        entries=entries)
    print(client.entries.get(entry="E_relax").data["references"])
    # --8<-- [end:entries_edit_rest_json]
    assert lines(capsys) == ["['https://doi.org/10.1103/PhysRevB.54.11169']"]


# ── raw files of entries ───────────────────────────────────────────────────────
def test_raw_files_object(client, capsys):
    # --8<-- [start:entries_raw_files_object]
    entry = Entry("E_relax", client=client)
    for file in entry.folder.files():
        print(f"{file.path:20} {file.size:>4} B")
    # --8<-- [end:entries_raw_files_object]
    assert lines(capsys) == ["relax/INCAR           153 B", "relax/KPOINTS          48 B",
                             "relax/POSCAR          135 B", "relax/vasprun.xml     514 B"]


def test_raw_files(client, capsys):
    # --8<-- [start:entries_raw_files]
    listing = client.entries.get_raw_files(entry="E_relax")
    print("mainfile:", listing.mainfile)
    for file in listing.files:
        print(f"  {file.path:20} {file.size:>4} B")
    # --8<-- [end:entries_raw_files]
    assert lines(capsys) == ["mainfile: relax/vasprun.xml", "  relax/vasprun.xml     514 B",
                             "  relax/INCAR           153 B", "  relax/KPOINTS          48 B",
                             "  relax/POSCAR          135 B"]


def test_raw_files_search(client, capsys):
    # --8<-- [start:entries_raw_files_search]
    for listing in client.entries.iter_raw_files(owner="visible", query=F.upload_id == "UP1"):
        print(listing.entry_id, len(listing.files), "files")
    # --8<-- [end:entries_raw_files_search]
    assert lines(capsys) == ["E_relax 4 files"]


def test_download_raw(client, capsys):
    # --8<-- [start:entries_download_raw]
    import zipfile

    saved = client.entries.download_raw(entry="E_relax", destination="out/E_relax-raw.zip")
    print(sorted(zipfile.ZipFile(saved).namelist()))
    # --8<-- [end:entries_download_raw]
    assert lines(capsys) == ["['relax/INCAR', 'relax/KPOINTS', 'relax/POSCAR', 'relax/vasprun.xml']"]


def test_download_raw_file(client, capsys):
    # --8<-- [start:entries_download_raw_file]
    incar = client.entries.download_raw_file(entry="E_relax", path="INCAR", destination="out/INCAR")
    print(incar.read_text().splitlines()[2])
    # --8<-- [end:entries_download_raw_file]
    assert lines(capsys) == ["ENCUT  = 520"]


def test_download_raw_object(client, capsys):
    # --8<-- [start:entries_download_raw_object]
    entry = Entry("E_relax", client=client)
    incar = entry.folder["INCAR"].download_file(destination="out/INCAR")
    print(incar.read_text().splitlines()[2])
    # --8<-- [end:entries_download_raw_object]
    assert lines(capsys) == ["ENCUT  = 520"]


def test_download_raw_of_search(client, capsys):
    # --8<-- [start:entries_download_raw_query]
    import zipfile

    saved = client.entries.download_raw_query(
        owner="visible", query=F.upload_id == "UP1", destination="out/mainfiles.zip")
    print(zipfile.ZipFile(saved).namelist())
    # --8<-- [end:entries_download_raw_query]
    assert lines(capsys) == ["['UP1/relax/vasprun.xml']"]
    assert zipfile.is_zipfile("out/mainfiles.zip")
