"""CI-tested examples for "Entries and metadata".

The page shows the setup once (``entries_setup``); the other examples run with the
``client`` it creates. Tabs show equivalent forms of the same call.
"""

import zipfile

import pytest

from nomad_python_api.data import Entry, Project

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:entries_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Entry, Project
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
    page = client.entries.query(query={"upload_id": "UP1"})               # NOMAD's default: public
    print("public:", page.pagination.total)
    # --8<-- [end:entries_owner_public]
    assert lines(capsys) == ["public: 0"]


def test_owner_visible(client, capsys):
    # --8<-- [start:entries_owner_visible]
    page = client.entries.query(owner="visible", query={"upload_id": "UP1"})
    print("visible:", page.pagination.total)
    # --8<-- [end:entries_owner_visible]
    assert lines(capsys) == ["visible: 1"]


def test_owner_user(client, capsys):
    # --8<-- [start:entries_owner_user]
    page = client.entries.query(owner="user", query={"upload_id": "UP1"})
    print("mine:", page.pagination.total)
    # --8<-- [end:entries_owner_user]
    assert lines(capsys) == ["mine: 1"]


# ── search ─────────────────────────────────────────────────────────────────────
def test_search(client, capsys):
    # --8<-- [start:entries_search]
    found = client.entries.iter_query(
        owner="visible",
        query={"upload_id": "UP1"},
        required={"include": ["entry_id", "mainfile", "results.material"]},
        page_size=50,
    )
    for metadata in found:
        formula = metadata["results"]["material"]["chemical_formula_hill"]
        print(metadata["entry_id"], metadata["mainfile"], formula)
    # --8<-- [end:entries_search]
    assert lines(capsys) == ["E_relax relax/vasprun.xml Si2"]


def test_search_elements(client, capsys):
    # --8<-- [start:entries_search_elements]
    found = client.entries.iter_query(
        owner="visible",
        query={"results.material.elements": {"all": ["Si"]}, "results.method.simulation.program_name": "VASP"},
        required={"include": ["entry_id", "results.material.chemical_formula_hill"]},
        limit=100,                                 # stop after 100 entries
    )
    for metadata in found:
        print(metadata["entry_id"], metadata["results"]["material"]["chemical_formula_hill"])
    # --8<-- [end:entries_search_elements]
    assert lines(capsys) == ["E_relax Si2", "E_dos Si2"]


def test_search_page(client, capsys):
    # --8<-- [start:entries_search_page]
    page = client.entries.query(
        owner="visible",
        query={"upload_id": "UP1"},
        pagination={"page_size": 10, "order_by": "upload_create_time", "order": "desc"},
        required={"include": ["entry_id"]},
    )
    print("total:", page.pagination.total, [m["entry_id"] for m in page.data])
    # --8<-- [end:entries_search_page]
    assert lines(capsys) == ["total: 1 ['E_relax']"]


def test_search_objects(client, capsys):
    # --8<-- [start:entries_search_objects]
    for metadata in client.entries.iter_query(owner="visible", query={"upload_id": "UP1"},
                                               required={"include": ["entry_id"]}):
        entry = Entry(metadata["entry_id"], client=client)     # continue with an Entry object
        print(entry, entry.folder)
    # --8<-- [end:entries_search_objects]
    assert lines(capsys) == ["<Entry E_relax relax/vasprun.xml> <RawDir UP1:relax/>"]


# ── one entry ──────────────────────────────────────────────────────────────────
def test_get_object(client, capsys):
    # --8<-- [start:entries_get_object]
    metadata = Entry("E_relax", client=client).metadata
    print(metadata.mainfile, metadata.parser_name, metadata.entry_type)
    # --8<-- [end:entries_get_object]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp GeometryOptimization"]


def test_get(client, capsys):
    # --8<-- [start:entries_get]
    metadata = client.entries.get(entry="E_relax").data
    print(metadata["mainfile"], metadata["parser_name"], metadata["entry_type"])
    # --8<-- [end:entries_get]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp GeometryOptimization"]


def test_get_fields(client, capsys):
    # --8<-- [start:entries_get_fields]
    metadata = client.entries.get(entry="E_relax", include=["mainfile", "parser_name", "entry_type"]).data
    print(metadata["mainfile"], metadata["parser_name"], metadata["entry_type"])
    # --8<-- [end:entries_get_fields]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp GeometryOptimization"]


# ── statistics ─────────────────────────────────────────────────────────────────
def test_aggregate(client, capsys):
    # --8<-- [start:entries_aggregate]
    page = client.entries.query(
        owner="visible",
        pagination={"page_size": 0},                    # statistics only, no entries
        aggregations={"elements": {"terms": {"quantity": "results.material.elements"}}},
    )
    for bucket in page.aggregations["elements"]["terms"]["data"]:
        print(bucket["value"], bucket["count"])
    # --8<-- [end:entries_aggregate]
    assert lines(capsys) == ["Si 3"]


def test_aggregate_with_entries(client, capsys):
    # --8<-- [start:entries_aggregate_with_entries]
    page = client.entries.query(
        owner="visible",
        pagination={"page_size": 5},
        required={"include": ["entry_id"]},
        aggregations={"elements": {"terms": {"quantity": "results.material.elements"}}},
    )
    print([m["entry_id"] for m in page.data], page.aggregations["elements"]["terms"]["data"][0]["value"])
    # --8<-- [end:entries_aggregate_with_entries]
    assert lines(capsys) == ["['E_relax', 'E_dos', 'E_workflow', 'E_analysis', 'E_anneal'] Si"]


# ── edit ───────────────────────────────────────────────────────────────────────
def test_edit_object(client, capsys):
    # --8<-- [start:entries_edit_object]
    metadata = Entry("E_relax", client=client).metadata
    metadata.comment = "PBE, ENCUT 520 eV"
    print(metadata.save_changes().comment)
    # --8<-- [end:entries_edit_object]
    assert lines(capsys) == ["PBE, ENCUT 520 eV"]


def test_edit(client, capsys):
    # --8<-- [start:entries_edit]
    client.entries.edit(metadata={"comment": "PBE, ENCUT 520 eV"}, entries=["E_relax"])
    print(client.entries.get(entry="E_relax").data["comment"])
    # --8<-- [end:entries_edit]
    assert lines(capsys) == ["PBE, ENCUT 520 eV"]


def test_edit_query(client, capsys):
    # --8<-- [start:entries_edit_query]
    client.entries.edit(metadata={"comment": "PBE, ENCUT 520 eV"}, owner="user", query={"upload_id": "UP1"})
    print(client.entries.get(entry="E_relax").data["comment"])
    # --8<-- [end:entries_edit_query]
    assert lines(capsys) == ["PBE, ENCUT 520 eV"]


def test_edit_objects(client, capsys):
    # --8<-- [start:entries_edit_objects]
    entries = list(Project("UP1", client=client).entries)
    client.entries.edit(metadata={"references": {"add": ["https://doi.org/10.1103/PhysRevB.54.11169"]}},
                        entries=entries)
    print(client.entries.get(entry="E_relax").data["references"])
    # --8<-- [end:entries_edit_objects]
    assert lines(capsys) == ["['https://doi.org/10.1103/PhysRevB.54.11169']"]


def test_edit_verify(client, nomad_data, capsys):
    # --8<-- [start:entries_edit_verify]
    client.entries.edit(metadata={"comment": "PBE, ENCUT 520 eV"}, entries=["E_relax"], verify_only=True)
    print(client.entries.get(entry="E_relax").data["comment"])     # unchanged
    # --8<-- [end:entries_edit_verify]
    assert lines(capsys) == ["None"]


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
    for listing in client.entries.iter_raw_files(owner="visible", query={"upload_id": "UP1"}):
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
        owner="visible", query={"upload_id": "UP1"}, destination="out/mainfiles.zip")
    print(zipfile.ZipFile(saved).namelist())
    # --8<-- [end:entries_download_raw_query]
    assert lines(capsys) == ["['UP1/relax/vasprun.xml']"]
    assert zipfile.is_zipfile("out/mainfiles.zip")
