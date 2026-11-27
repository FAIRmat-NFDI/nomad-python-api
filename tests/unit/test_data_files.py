import io
import pickle
import zipfile
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import RawDir, RawFile
from nomad_python_api.exceptions import RawFileNotFoundError
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.uploads import _operations as upload_ops

TREE = {"relax": {"INCAR": b"ENCUT = 520\n", "vasprun.xml": b"<modeling/>"}, "notes.md": b"# notes\n"}


def upload(**fields):
    return {"upload_id": "UP1", "upload_name": "Si", "published": False, "process_running": False,
            "process_status": "SUCCESS", "errors": [], "warnings": [], **fields}


def node(path):
    current = TREE
    for part in [p for p in path.split("/") if p]:
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def element(name, value):
    is_file = not isinstance(value, dict)
    return {"name": name, "is_file": is_file, "size": len(value) if is_file else None,
            "entry_id": "E1" if name == "vasprun.xml" else None}


@pytest.fixture
def server(nomad_http, monkeypatch):
    monkeypatch.setattr(upload_ops.time, "sleep", lambda seconds: None)
    state = {"upload": upload(), "calls": [], "page_size": None}

    def respond(request):
        path = request.url.raw_path.decode().split("/api/v1", 1)[1].split("?", 1)[0]
        query = parse_qs(urlsplit(str(request.url)).query)
        state["calls"].append((request.method, path, query))
        if path == "/uploads/UP1":
            state["upload"] = upload(published=state["upload"]["published"])
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path.startswith("/uploads/UP1/rawdir"):
            target = path[len("/uploads/UP1/rawdir/"):]
            value = node(target)
            if value is None:
                return httpx.Response(404, json={"detail": "not found"})
            if not isinstance(value, dict):
                return httpx.Response(200, json={"path": target, "access": "unpublished", "file_metadata": {
                    "name": target.rsplit("/", 1)[-1], "size": len(value)}})
            children = [element(k, v) for k, v in sorted(value.items())]
            body = {"path": target, "access": "unpublished",
                    "directory_metadata": {"name": target, "content": children}}
            if state["page_size"]:
                body["pagination"] = {"total": len(children), "page_size": 1, "next_page_after_value": "1"}
                body["directory_metadata"]["content"] = children[:1]
            return httpx.Response(200, json=body)
        if path == "/uploads/UP1/raw" and request.method == "GET":
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w") as archive:
                archive.writestr("notes.md", TREE["notes.md"])
            return httpx.Response(200, content=buffer.getvalue())
        if path.startswith("/uploads/UP1/raw/") and request.method == "GET":
            value = node(path[len("/uploads/UP1/raw/"):])
            return httpx.Response(200, content=value if isinstance(value, bytes) else b"zip")
        if request.method in ("PUT", "DELETE", "POST"):
            running = request.method != "POST"
            state["upload"] = upload(process_running=running, process_status="PENDING" if running else "SUCCESS")
            return httpx.Response(200, json={"upload_id": "UP1", "data": state["upload"]})
        if path == "/entries/E1":
            return httpx.Response(200, json={"entry_id": "E1", "data": {
                "entry_id": "E1", "upload_id": "UP1", "mainfile": "relax/vasprun.xml"}})
        return httpx.Response(404)

    nomad_http.respond = respond
    return state


@pytest.fixture
def project(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as client:
        yield client.data.project("UP1")


def gets(server):
    return [path for method, path, _ in server["calls"] if method == "GET"]


def test_all_path_forms_name_the_same_file(project, server):
    forms = [project["relax/INCAR"], project["relax"]["INCAR"], project["relax", "INCAR"],
             project / "relax" / "INCAR", project.files["/relax//INCAR/"]]
    assert all(isinstance(f, RawFile) and f == forms[0] for f in forms)
    assert len({hash(f) for f in forms}) == 1
    assert repr(forms[0]) == "<RawFile UP1:relax/INCAR 12 B>"


def test_folder_lookup_caches_listing(project, server):
    relax = project["relax"]
    assert isinstance(relax, RawDir) and repr(relax) == "<RawDir UP1:relax/>"
    assert relax["INCAR"].size == 12 and relax["vasprun.xml"].entry.id == "E1"
    assert gets(server) == ["/uploads/UP1/rawdir/relax"]
    relax.refresh()["INCAR"]
    assert gets(server)[-1] == "/uploads/UP1/rawdir/relax/INCAR"


def test_incomplete_listing_is_not_cached(project, server):
    server["page_size"] = 1
    relax = project["relax"]
    relax["vasprun.xml"]
    assert gets(server) == ["/uploads/UP1/rawdir/relax", "/uploads/UP1/rawdir/relax/vasprun.xml"]


def test_unsafe_and_missing_paths(project, server):
    for bad in ("../x", "relax/../../x", "a\\b"):
        with pytest.raises(ValueError):
            project[bad]
    with pytest.raises(TypeError):
        project[3]
    with pytest.raises(TypeError):
        project["relax", "a/b"]
    with pytest.raises(RawFileNotFoundError):
        project["relax/OUTCAR"]
    with pytest.raises(TypeError):
        project["relax/INCAR"] / "x"


def test_iteration_split_recursion_and_contains(project, server):
    assert [n.name for n in project.files] == ["notes.md", "relax"]
    assert [f.path for f in project.files.all_files()] == ["notes.md", "relax/INCAR", "relax/vasprun.xml"]
    assert [d.name for d in project.files.folders()] == ["relax"]
    assert [f.name for f in project.files.files()] == ["notes.md"]
    top = project.files
    assert "relax" in top and "missing" not in top
    assert top["relax"].parent == top and top.parent is None


def test_entry_links_both_ways(project, server):
    mainfile = project["relax"]["vasprun.xml"]
    assert mainfile.entry is project._data.entry("E1") and project["notes.md"].entry is None
    folder = mainfile.entry.folder
    assert folder == project["relax"] and folder.project is project


def test_read_and_download(project, server, tmp_path):
    incar = project["relax/INCAR"]
    assert incar.read_text() == "ENCUT = 520\n"
    incar.read_bytes(offset=2, length=3)
    assert server["calls"][-1][2] == {"offset": ["2"], "length": ["3"]}
    saved = incar.download_file(destination=tmp_path / "INCAR")
    assert saved.read_bytes() == b"ENCUT = 520\n"
    with pytest.raises(FileExistsError):
        incar.download_file(destination=tmp_path / "INCAR")
    project["relax"].download_folder(destination=tmp_path / "relax.zip", glob_pattern="*CAR")
    assert server["calls"][-1][2] == {"compress": ["true"], "glob_pattern": ["*CAR"]}


def test_download_top_folder_needs_publication(project, server, tmp_path):
    with pytest.raises(ValueError, match="only after publishing"):
        project.files.download_folder(destination=tmp_path / "all.zip")
    with pytest.raises(ValueError, match="glob_pattern"):
        project.files.download_folder(destination=tmp_path / "all.zip", glob_pattern="*")
    server["upload"]["published"] = True
    project.refresh()
    saved = project.files.download_folder(destination=tmp_path / "all.zip")
    assert zipfile.ZipFile(saved).namelist() == ["notes.md"] and gets(server)[-1] == "/uploads/UP1/raw"


def test_upload_files_options_and_wait(project, server, tmp_path):
    (tmp_path / "a.txt").write_text("a")
    relax = project["relax"]
    assert relax.upload_files(files=[tmp_path / "a.txt"]) is relax
    method, path, query = next(c for c in server["calls"] if c[0] == "PUT")
    assert path == "/uploads/UP1/raw/relax" and query["overwrite_if_exists"] == ["true"]
    assert not project.metadata.process_running and relax._children is None
    relax.upload_files(files=[tmp_path / "a.txt"], replace_existing=False, extract_archives=False, process=False)
    query = [c for c in server["calls"] if c[0] == "PUT"][-1][2]
    assert query == {"overwrite_if_exists": ["false"], "auto_decompress": ["false"], "trigger_processing": ["false"]}
    assert project.metadata.process_running       # no wait without processing


def test_create_folder_returns_empty_folder(project, server):
    plots = project.files.create_folder("analysis/plots")
    assert plots.path == "analysis/plots" and plots._children == {}
    assert server["calls"][-1][:2] == ("POST", "/uploads/UP1/raw-create-dir/analysis/plots")
    nested = project.files.create_folder("analysis").create_folder(("plots", "2026"))
    assert nested.path == "analysis/plots/2026"


def test_delete_needs_confirm_and_root_deletes_everything(project, server):
    with pytest.raises(ValueError, match="confirm=True"):
        project["relax/INCAR"].delete_file()
    with pytest.raises(ValueError, match="every file in the project"):
        project.files.delete_folder(confirm="yes")
    assert not [c for c in server["calls"] if c[0] == "DELETE"]
    project["relax/INCAR"].delete_file(confirm=True, wait=False)
    project.files.delete_folder(confirm=True)
    deletes = [c[1] for c in server["calls"] if c[0] == "DELETE"]
    assert deletes == ["/uploads/UP1/raw/relax/INCAR", "/uploads/UP1/raw/"]


def test_nodes_are_not_picklable(project, server):
    with pytest.raises(TypeError, match="cannot be pickled"):
        pickle.dumps(project.files)


def test_project_from_upload_record_reuses_it(nomad_http, server):
    with NomadClient(credential=BearerTokenCredential("token")) as client:
        record = client.uploads.get("UP1")
        count = len(server["calls"])
        project = client.data.project(record)
        assert project.name == "Si" and len(server["calls"]) == count
