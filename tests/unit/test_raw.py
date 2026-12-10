import io
import tarfile
import zipfile
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api._core.values import check_archive, upload_path
from nomad_python_api.exceptions import (
    DataWriteOutcomeUnknownError, InvalidResponseError, RawFileNotFoundError, TransportError,
)
from nomad_python_api.identity import BearerTokenCredential

UPLOAD = {"upload_id": "UP1", "process_status": "PENDING", "process_running": True}


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def raw_path(request):
    return request.url.raw_path.decode().split("/api/v1", 1)[1].split("?", 1)[0]


def folder(cursor_next=None, names=("OUTCAR", "vasprun.xml")):
    return {"path": "relax", "access": "unpublished",
            "directory_metadata": {"name": "relax", "size": 3, "content": [
                {"name": n, "size": 1, "is_file": True,
                 "entry_id": "E1" if n == "vasprun.xml" else None,
                 "parser_name": "parsers/vasp" if n == "vasprun.xml" else None} for n in names]},
            "pagination": {"total": 3, "page_size": 2, "next_page_after_value": cursor_next}}


@pytest.mark.parametrize("value, expected", [
    ("relax/OUTCAR", "relax/OUTCAR"), ("/relax//OUTCAR/", "relax/OUTCAR"), (("relax", "OUTCAR"), "relax/OUTCAR"),
])
def test_upload_paths_normalise(value, expected):
    assert upload_path(value) == expected


@pytest.mark.parametrize("value", ["relax/../secret", "./x", "relax\\OUTCAR", "a\nb", ("a/b",), 5])
def test_upload_paths_reject_unsafe_values(value):
    with pytest.raises((ValueError, TypeError)):
        upload_path(value)


def test_rawdir_keeps_slashes_and_lists_across_pages(client, nomad_http):
    def respond(request):
        cursor = request.url.params.get("page_after_value")
        return httpx.Response(200, json=folder(None, ("POSCAR",)) if cursor else folder("p2"))

    nomad_http.respond = respond
    names = [(e.name, e.entry_id) for e in client.raw.list_dir("UP1", "relax/sub dir", include_entry_info=True)]
    assert names == [("OUTCAR", None), ("vasprun.xml", "E1"), ("POSCAR", None)]
    assert raw_path(nomad_http.requests[0]) == "/uploads/UP1/rawdir/relax/sub%20dir"
    assert nomad_http.requests[0].url.params["include_entry_info"] == "true"


def test_rawdir_file_and_not_found(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={
        "path": "relax/OUTCAR", "access": "unpublished", "file_metadata": {"name": "OUTCAR", "size": 7}})
    info = client.raw.get_rawdir("UP1", ("relax", "OUTCAR"))
    assert info.is_file and info.file_metadata.size == 7 and info.data == ()
    nomad_http.respond = lambda r: httpx.Response(404)
    with pytest.raises(RawFileNotFoundError):
        client.raw.get_rawdir("UP1", "relax/NOPE")


def test_read_bytes_sends_range_and_caps_size(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, content=b"ENCUT")
    assert client.raw.read_bytes("UP1", "relax/INCAR", offset=0, length=5) == b"ENCUT"
    assert dict(nomad_http.requests[0].url.params) == {"offset": "0", "length": "5"}
    with pytest.raises(InvalidResponseError, match="4-byte limit"):
        client.raw.read_bytes("UP1", "relax/INCAR", max_bytes=4)
    with pytest.raises(ValueError):
        client.raw.read_bytes("UP1", "relax/INCAR", length=0)


def test_download_is_atomic_and_never_overwrites_by_default(client, nomad_http, tmp_path):
    nomad_http.respond = lambda r: httpx.Response(200, content=b"OUTCAR data")
    target = tmp_path / "out" / "OUTCAR"
    assert client.raw.download("UP1", "relax/OUTCAR", destination=target) == target
    assert target.read_bytes() == b"OUTCAR data"
    count = len(nomad_http.requests)
    with pytest.raises(FileExistsError):
        client.raw.download("UP1", "relax/OUTCAR", destination=target)
    assert len(nomad_http.requests) == count                       # refused before any request
    client.raw.download("UP1", "relax/OUTCAR", destination=target, replace_existing=True)


def test_interrupted_download_leaves_no_file(client, nomad_http, tmp_path):
    class Broken(httpx.SyncByteStream):
        def __iter__(self):
            yield b"x" * 70000
            raise httpx.ReadTimeout("slow")

    nomad_http.respond = lambda r: httpx.Response(200, stream=Broken())
    with pytest.raises(TransportError):
        client.raw.download("UP1", "relax/OUTCAR", destination=tmp_path / "OUTCAR")
    assert list(tmp_path.iterdir()) == []


def test_folder_download_options(client, nomad_http, tmp_path):
    nomad_http.respond = lambda r: httpx.Response(200, content=b"PK")
    client.raw.download("UP1", "relax", destination=tmp_path / "relax.zip", compress=True,
                        include_files=["INCAR", "POSCAR"], glob_pattern="*.xml")
    params = parse_qs(urlsplit(str(nomad_http.requests[0].url)).query)
    assert params == {"compress": ["true"], "include_files": ["INCAR", "POSCAR"], "glob_pattern": ["*.xml"]}
    with pytest.raises(ValueError, match="single files"):
        client.raw.download("UP1", "relax", destination=tmp_path / "x", compress=True, offset=1)
    client.raw.download_upload("UP1", destination=tmp_path / "all.zip")
    assert raw_path(nomad_http.requests[-1]) == "/uploads/UP1/raw"


def _zip(path, member):
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(member, "x")
    return path


def test_upload_files_to_folder_and_checks_archives(client, nomad_http, tmp_path):
    nomad_http.respond = lambda r: (r.read(), httpx.Response(200, json={"upload_id": "UP1", "data": UPLOAD}))[1]
    (tmp_path / "INCAR").write_text("ENCUT = 520")
    up = client.raw.upload_files("UP1", files=[tmp_path / "INCAR"], path="relax", trigger_processing=False)
    request = nomad_http.requests[0]
    assert up.is_processing and request.method == "PUT" and raw_path(request) == "/uploads/UP1/raw/relax"
    assert dict(request.url.params) == {"overwrite_if_exists": "true", "auto_decompress": "true",
                                        "trigger_processing": "false"}
    evil = _zip(tmp_path / "evil.zip", "../escape.txt")
    with pytest.raises(ValueError, match="unsafe member"):
        client.raw.upload_files("UP1", files=[evil])
    client.raw.upload_files("UP1", files=[evil], auto_decompress=False)      # stored as-is: no check
    with pytest.raises(ValueError):
        client.raw.upload_files("UP1", files=[])
    with pytest.raises(ValueError, match="custom fields"):
        client.raw.upload_files("UP1", files=[tmp_path / "INCAR"], extra_query={"local_path": "/srv"})


def test_tar_with_symlink_is_rejected(tmp_path):
    path = tmp_path / "data.tar.gz"
    with tarfile.open(path, "w:gz") as archive:
        link = tarfile.TarInfo("link")
        link.type, link.linkname = tarfile.SYMTYPE, "/etc/passwd"
        archive.addfile(link)
        data = tarfile.TarInfo("ok.txt"); data.size = 1
        archive.addfile(data, io.BytesIO(b"x"))
    with pytest.raises(ValueError, match="special member"):
        check_archive(path)
    check_archive(_zip(tmp_path / "fine.zip", "relax/OUTCAR"))


def test_delete_guards_and_write_outcomes(client, nomad_http):
    nomad_http.respond = lambda r: httpx.Response(200, json={"upload_id": "UP1", "data": UPLOAD})
    client.raw.delete("UP1", "relax/POSCAR", trigger_processing=False)
    assert raw_path(nomad_http.requests[0]) == "/uploads/UP1/raw/relax/POSCAR"
    assert nomad_http.requests[0].url.params["trigger_processing"] == "false"
    with pytest.raises(ValueError, match="delete_everything=True"):
        client.raw.delete("UP1", "")
    client.raw.delete("UP1", "", delete_everything=True)
    assert raw_path(nomad_http.requests[-1]) == "/uploads/UP1/raw/"
    nomad_http.respond = lambda r: httpx.Response(404)
    with pytest.raises(RawFileNotFoundError):
        client.raw.delete("UP1", "missing")
    nomad_http.respond = lambda r: httpx.Response(503)
    with pytest.raises(DataWriteOutcomeUnknownError):
        client.raw.create_dir("UP1", "notes")
