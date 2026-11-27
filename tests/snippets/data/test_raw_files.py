"""CI-tested examples for "Raw files"."""

import zipfile

import pytest

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


def test_list_folder(nomad_data, capsys):
    # --8<-- [start:raw_list]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        for item in client.raw.list_dir("UP1", "relax", include_entry_info=True):
            print(f"{item.name:12} {item.size:>4} B  entry={item.entry_id}")
    # --8<-- [end:raw_list]
    assert lines(capsys) == ["INCAR         153 B  entry=None", "KPOINTS        48 B  entry=None",
                             "POSCAR        135 B  entry=None", "vasprun.xml   514 B  entry=E_relax"]


def test_describe(nomad_data, capsys):
    # --8<-- [start:raw_describe]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        info = client.raw.get_rawdir("UP1", "relax/POSCAR")
        print(info.is_file, info.file_metadata.name, info.file_metadata.size)
        folder = client.raw.get_rawdir("UP1", "relax")
        print(folder.is_file, [child.name for child in folder.data])
    # --8<-- [end:raw_describe]
    assert lines(capsys) == ["True POSCAR 135", "False ['INCAR', 'KPOINTS', 'POSCAR', 'vasprun.xml']"]


def test_path_forms(nomad_data, capsys):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as client:
        # --8<-- [start:raw_path_string]
        info = client.raw.get_rawdir("UP1", "relax/POSCAR")
        # --8<-- [end:raw_path_string]
        first = info.file_metadata
        # --8<-- [start:raw_path_tuple]
        info = client.raw.get_rawdir("UP1", ("relax", "POSCAR"))
        # --8<-- [end:raw_path_tuple]
        assert info.file_metadata == first


def test_read(nomad_data, capsys):
    # --8<-- [start:raw_read]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        poscar = client.raw.read_bytes("UP1", "relax/POSCAR")
        print(poscar.decode().splitlines()[0])
        head = client.raw.read_bytes("UP1", "relax/INCAR", offset=0, length=31)
        print(head.decode())
    # --8<-- [end:raw_read]
    assert lines(capsys) == ["Si2 diamond", "SYSTEM = Si bulk, PBE relaxatio"]


def test_download_file(nomad_data, capsys):
    # --8<-- [start:raw_download_file]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        saved = client.raw.download("UP1", "relax/POSCAR", destination="out/POSCAR")
        print(saved.as_posix(), saved.stat().st_size, "bytes")
        try:
            client.raw.download("UP1", "relax/POSCAR", destination="out/POSCAR")
        except FileExistsError as error:
            print(error)
        client.raw.download("UP1", "relax/POSCAR", destination="out/POSCAR", replace_existing=True)
    # --8<-- [end:raw_download_file]
    out = lines(capsys)
    assert out[0] == "out/POSCAR 135 bytes" and out[1].endswith("Pass replace_existing=True to replace it.")


def test_download_folder(nomad_data, capsys):
    # --8<-- [start:raw_download_folder]
    import os
    import zipfile

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        saved = client.raw.download("UP1", "relax", destination="out/relax.zip", compress=True)
        print(sorted(zipfile.ZipFile(saved).namelist()))
    # --8<-- [end:raw_download_folder]
    assert lines(capsys) == ["['relax/INCAR', 'relax/KPOINTS', 'relax/POSCAR', 'relax/vasprun.xml']"]


def test_download_upload(nomad_data, capsys):
    # --8<-- [start:raw_download_upload]
    import os
    import zipfile

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        saved = client.raw.download_upload("UP1", destination="out/UP1-raw.zip")
        print(len(zipfile.ZipFile(saved).namelist()), "files")
    # --8<-- [end:raw_download_upload]
    assert lines(capsys) == ["4 files"]


def test_upload_into_folder(nomad_data, capsys):
    # --8<-- [start:raw_upload]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        upload = client.raw.upload_files("UP1", files=["notes.md"], path="notes")
        print("processing:", upload.process_status)
        print([item.name for item in client.raw.list_dir("UP1", "notes")])
    # --8<-- [end:raw_upload]
    assert lines(capsys) == ["processing: PENDING", "['notes.md']"]


def test_create_folder(nomad_data, capsys):
    # --8<-- [start:raw_create_dir]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        client.raw.create_dir("UP1", "analysis/plots")
        print([item.name for item in client.raw.list_dir("UP1", "analysis")])
    # --8<-- [end:raw_create_dir]
    assert lines(capsys) == ["['plots']"]


def test_delete(nomad_data, capsys):
    # --8<-- [start:raw_delete]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        client.raw.delete("UP1", "relax/KPOINTS")
        print([item.name for item in client.raw.list_dir("UP1", "relax")])
    # --8<-- [end:raw_delete]
    assert lines(capsys) == ["['INCAR', 'POSCAR', 'vasprun.xml']"]


def test_unsafe_archive(nomad_data, capsys):
    # --8<-- [start:raw_unsafe_archive]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        try:
            client.raw.upload_files("UP1", files=["unsafe.zip"], path="notes")
        except ValueError as error:
            print(error)
    # --8<-- [end:raw_unsafe_archive]
    assert lines(capsys) == ["unsafe.zip contains an unsafe member '../outside.txt'."]
    assert zipfile.ZipFile("unsafe.zip").namelist() == ["../outside.txt"]
