"""CI-tested examples for "Entries and metadata"."""

import zipfile

import pytest

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


def test_owner(nomad_data, capsys):
    # --8<-- [start:entries_owner]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        public = client.entries.query(query={"upload_id": "UP1"})                  # NOMAD's default: public
        mine = client.entries.query(owner="visible", query={"upload_id": "UP1"})   # + your unpublished data
        print("public:", public.pagination.total, "| visible:", mine.pagination.total)
    # --8<-- [end:entries_owner]
    assert lines(capsys) == ["public: 0 | visible: 1"]


def test_search(nomad_data, capsys):
    # --8<-- [start:entries_search]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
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


def test_get(nomad_data, capsys):
    # --8<-- [start:entries_get]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        metadata = client.entries.get("E_relax").data
        print(metadata["mainfile"], metadata["parser_name"], metadata["entry_type"])
    # --8<-- [end:entries_get]
    assert lines(capsys) == ["relax/vasprun.xml parsers/vasp GeometryOptimization"]


def test_aggregate(nomad_data, capsys):
    # --8<-- [start:entries_aggregate]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        page = client.entries.query(
            owner="visible",
            pagination={"page_size": 0},                    # statistics only, no entries
            aggregations={"elements": {"terms": {"quantity": "results.material.elements"}}},
        )
        for bucket in page.aggregations["elements"]["terms"]["data"]:
            print(bucket["value"], bucket["count"])
    # --8<-- [end:entries_aggregate]
    assert lines(capsys) == ["Si 1"]


def test_edit(nomad_data, capsys):
    # --8<-- [start:entries_edit]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        change = {"comment": "PBE, ENCUT 520 eV"}
        client.entries.edit(metadata=change, entries=["E_relax"], verify_only=True)   # check only
        client.entries.edit(metadata=change, entries=["E_relax"])                     # apply
        print(client.entries.get("E_relax").data["comment"])
    # --8<-- [end:entries_edit]
    assert lines(capsys) == ["PBE, ENCUT 520 eV"]


def test_raw_files(nomad_data, capsys):
    # --8<-- [start:entries_raw_files]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        listing = client.entries.get_raw_files("E_relax")
        print("mainfile:", listing.mainfile)
        for file in listing.files:
            print(f"  {file.path:20} {file.size:>4} B")
    # --8<-- [end:entries_raw_files]
    assert lines(capsys) == ["mainfile: relax/vasprun.xml", "  relax/vasprun.xml     514 B",
                             "  relax/INCAR           153 B", "  relax/KPOINTS          48 B",
                             "  relax/POSCAR          135 B"]


def test_download_raw(nomad_data, capsys):
    # --8<-- [start:entries_download_raw]
    import os
    import zipfile

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        saved = client.entries.download_raw("E_relax", destination="out/E_relax-raw.zip")
        print(sorted(zipfile.ZipFile(saved).namelist()))
        incar = client.entries.download_raw_file("E_relax", "INCAR", destination="out/INCAR")
        print(incar.read_text().splitlines()[2])
    # --8<-- [end:entries_download_raw]
    assert lines(capsys) == ["['relax/INCAR', 'relax/KPOINTS', 'relax/POSCAR', 'relax/vasprun.xml']",
                             "ENCUT  = 520"]


def test_download_raw_of_search(nomad_data, capsys):
    # --8<-- [start:entries_download_raw_query]
    import os
    import zipfile

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        saved = client.entries.download_raw_query(
            owner="visible", query={"upload_id": "UP1"}, destination="out/mainfiles.zip")
        print(zipfile.ZipFile(saved).namelist())
    # --8<-- [end:entries_download_raw_query]
    assert lines(capsys) == ["['UP1/relax/vasprun.xml']"]
    assert zipfile.is_zipfile("out/mainfiles.zip")
