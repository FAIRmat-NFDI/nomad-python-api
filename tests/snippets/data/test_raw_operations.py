"""CI-tested examples for the raw-file operations guide (operations layer)."""

import zipfile
from pathlib import Path
from urllib.parse import unquote

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.

pytestmark = pytest.mark.snippet
ROOT = Path(__file__).parent / "fixtures" / "si_vasp"
UPLOAD = {"upload_id": "UP1", "process_status": "PENDING", "process_running": True}


class FakeRawFiles:
    """Serve the fixture folder as the raw files of upload UP1."""

    def __init__(self):
        self.created, self.deleted, self.uploaded = [], [], []

    def __call__(self, request):
        path = unquote(request.url.raw_path.decode().split("/api/v1/uploads/UP1", 1)[1].split("?")[0])
        if path.startswith("/rawdir/"):
            target = ROOT / path.removeprefix("/rawdir/")
            if target.is_file():
                return httpx.Response(200, json={"path": path, "access": "unpublished",
                                                 "file_metadata": {"name": target.name, "size": target.stat().st_size}})
            return httpx.Response(200, json={"path": path, "access": "unpublished", "directory_metadata": {
                "name": target.name, "content": [
                    {"name": child.name, "size": child.stat().st_size if child.is_file() else None,
                     "is_file": child.is_file(),
                     "entry_id": "E_relax" if child.name == "vasprun.xml" else None,
                     "parser_name": "parsers/vasp" if child.name == "vasprun.xml" else None}
                    for child in sorted(target.iterdir())]}})
        if request.method == "GET" and path.startswith("/raw/"):
            data = (ROOT / path.removeprefix("/raw/")).read_bytes()
            offset = int(request.url.params.get("offset", 0))
            length = int(request.url.params.get("length", -1))
            return httpx.Response(200, content=data[offset:] if length < 0 else data[offset:offset + length])
        if request.method == "PUT":
            request.read()
            self.uploaded.append(path)
        elif request.method == "DELETE":
            self.deleted.append(path)
        elif path.startswith("/raw-create-dir/"):
            self.created.append(path)
        return httpx.Response(200, json={"upload_id": "UP1", "data": UPLOAD})


@pytest.fixture
def raw_files(nomad_http, monkeypatch, tmp_path):
    monkeypatch.setenv("NOMAD_PAT", "example-pat")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "notes.md").write_text("# Relaxation notes\n")
    fake = FakeRawFiles()
    nomad_http.respond = fake
    return fake


def test_browse_and_read(raw_files, capsys):
    # --8<-- [start:raw_browse]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))

    # GET /uploads/{upload_id}/rawdir/{path}: list a folder, page by page.
    for item in client.raw.list_dir("UP1", "relax", include_entry_info=True):
        kind = "file" if item.is_file else "folder"
        print(f"{item.name:12} {kind:6} {item.size:>4} B  entry={item.entry_id}")

    # GET /uploads/{upload_id}/raw/{path}: read a byte range of one file.
    head = client.raw.read_bytes("UP1", "relax/INCAR", offset=0, length=31)
    print(head.decode())
    # --8<-- [end:raw_browse]

    assert capsys.readouterr().out.splitlines() == [
        "INCAR        file    153 B  entry=None",
        "KPOINTS      file     48 B  entry=None",
        "POSCAR       file    135 B  entry=None",
        "vasprun.xml  file    514 B  entry=E_relax",
        "SYSTEM = Si bulk, PBE relaxatio",
    ]
    client.close()


def test_paths_in_two_forms(raw_files, capsys):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [start:raw_path_forms]
    by_string = client.raw.get_rawdir("UP1", "relax/POSCAR")
    by_parts = client.raw.get_rawdir("UP1", ("relax", "POSCAR"))
    print(by_string.file_metadata == by_parts.file_metadata, by_string.file_metadata.size)
    # --8<-- [end:raw_path_forms]
    assert capsys.readouterr().out.strip() == "True 135"
    client.close()


def test_download(raw_files, capsys):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [start:raw_download]
    # Streamed to disk in chunks; the file appears only when the transfer finishes.
    saved = client.raw.download("UP1", "relax/POSCAR", destination="out/POSCAR")
    print(saved, saved.read_text().splitlines()[0])

    # An existing file is kept unless you ask to replace it.
    try:
        client.raw.download("UP1", "relax/POSCAR", destination="out/POSCAR")
    except FileExistsError as error:
        print(error)
    client.raw.download("UP1", "relax/POSCAR", destination="out/POSCAR", replace_existing=True)
    # --8<-- [end:raw_download]
    out = capsys.readouterr().out.splitlines()
    assert out[0].replace("\\", "/") == "out/POSCAR Si2 diamond" and "replace_existing=True" in out[1]
    client.close()


def test_change_files(raw_files, capsys, tmp_path):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    with zipfile.ZipFile(tmp_path / "unsafe.zip", "w") as archive:
        archive.writestr("../outside.txt", "x")
    # --8<-- [start:raw_change]
    # POST raw-create-dir, PUT raw (upload into a folder), DELETE raw.
    client.raw.create_dir("UP1", "notes")
    upload = client.raw.upload_files("UP1", files=["notes.md"], path="notes")
    print("processing:", upload.process_status)
    client.raw.delete("UP1", "relax/KPOINTS")

    # Zip and tar files that NOMAD extracts are checked locally first.
    try:
        client.raw.upload_files("UP1", files=["unsafe.zip"], path="notes")
    except ValueError as error:
        print(error)
    # --8<-- [end:raw_change]
    out = capsys.readouterr().out.splitlines()
    assert out == ["processing: PENDING", "unsafe.zip contains an unsafe member '../outside.txt'."]
    assert raw_files.created == ["/raw-create-dir/notes"] and raw_files.uploaded == ["/raw/notes"]
    assert raw_files.deleted == ["/raw/relax/KPOINTS"]
    client.close()
