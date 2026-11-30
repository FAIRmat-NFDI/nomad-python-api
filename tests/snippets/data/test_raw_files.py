"""CI-tested examples for "Raw files".

The page shows the setup once (``files_setup``); every other example runs with the
``client`` and ``project`` it creates. Tabs on the page show equivalent forms of
the same call, each tested here.
"""

import zipfile

import pytest

from nomad_python_api.data import Entry, Project

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def setup(nomad_data, capsys):
    # --8<-- [start:files_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Entry, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    project = Project("UP1", client=client)
    # --8<-- [end:files_setup]
    with client:
        yield client, project
    capsys.readouterr()


def requests(nomad_data):
    return [path for method, path in nomad_data.requests if method == "GET"]


# ── name a file or folder ──────────────────────────────────────────────────────
def test_path_forms(setup, nomad_data, capsys):
    client, project = setup
    # --8<-- [start:files_path_string]
    poscar = project["relax/POSCAR"]
    # --8<-- [end:files_path_string]
    forms = [poscar]
    # --8<-- [start:files_path_chain]
    poscar = project["relax"]["POSCAR"]
    # --8<-- [end:files_path_chain]
    forms.append(poscar)
    # --8<-- [start:files_path_tuple]
    poscar = project["relax", "POSCAR"]
    # --8<-- [end:files_path_tuple]
    forms.append(poscar)
    # --8<-- [start:files_path_slash]
    poscar = project / "relax" / "POSCAR"
    # --8<-- [end:files_path_slash]
    forms.append(poscar)
    # --8<-- [start:files_path_files]
    poscar = project.files["relax/POSCAR"]
    # --8<-- [end:files_path_files]
    forms.append(poscar)
    assert all(form == forms[0] for form in forms) and repr(poscar) == "<RawFile UP1:relax/POSCAR 135 B>"
    # --8<-- [start:files_path_operation]
    info = client.raw.get_rawdir(upload="UP1", path="relax/POSCAR")
    print(info.file_metadata.name, info.file_metadata.size)
    # --8<-- [end:files_path_operation]
    assert lines(capsys) == ["POSCAR 135"]


def test_path_from_variables(setup, capsys):
    client, project = setup
    # --8<-- [start:files_path_variables]
    step = "relax"
    for name in ("INCAR", "KPOINTS", "POSCAR"):
        print(project[step, name])
    # --8<-- [end:files_path_variables]
    assert lines(capsys) == ["<RawFile UP1:relax/INCAR 153 B>", "<RawFile UP1:relax/KPOINTS 48 B>",
                             "<RawFile UP1:relax/POSCAR 135 B>"]


def test_reuse_folder(setup, nomad_data, capsys):
    client, project = setup
    # --8<-- [start:files_reuse_folder]
    relax = project["relax"]              # one request: the folder and its listing
    for name in ("INCAR", "KPOINTS", "POSCAR"):
        file = relax[name]                # known from the listing: no request
        print(file.name, file.size)
    # --8<-- [end:files_reuse_folder]
    assert lines(capsys) == ["INCAR 153", "KPOINTS 48", "POSCAR 135"]
    assert requests(nomad_data) == ["/uploads/UP1/rawdir/relax"]


def test_missing_path(setup, capsys):
    client, project = setup
    # --8<-- [start:files_missing]
    from nomad_python_api.exceptions import RawFileNotFoundError

    try:
        project["relax/OUTCAR"]
    except RawFileNotFoundError:
        print("relax/OUTCAR is not in the project")
    # --8<-- [end:files_missing]
    assert lines(capsys) == ["relax/OUTCAR is not in the project"]


# ── browse ─────────────────────────────────────────────────────────────────────
def test_browse_iterate(setup, capsys):
    client, project = setup
    # --8<-- [start:files_browse_iterate]
    for node in project["relax"]:
        print(node)
    # --8<-- [end:files_browse_iterate]
    assert lines(capsys) == ["<RawFile UP1:relax/INCAR 153 B>", "<RawFile UP1:relax/KPOINTS 48 B>",
                             "<RawFile UP1:relax/POSCAR 135 B>", "<RawFile UP1:relax/vasprun.xml 514 B>"]


def test_browse_split(setup, capsys):
    client, project = setup
    # --8<-- [start:files_browse_split]
    print([folder.name for folder in project.files.folders()])
    print([file.name for file in project["relax"].files()])
    print("POSCAR" in project["relax"])
    # --8<-- [end:files_browse_split]
    assert lines(capsys) == ["['relax']", "['INCAR', 'KPOINTS', 'POSCAR', 'vasprun.xml']", "True"]


def test_browse_all(setup, capsys):
    client, project = setup
    # --8<-- [start:files_browse_all]
    for file in project.files.all_files():
        print(file.path, file.size)
    # --8<-- [end:files_browse_all]
    assert lines(capsys) == ["relax/INCAR 153", "relax/KPOINTS 48", "relax/POSCAR 135", "relax/vasprun.xml 514"]


def test_browse_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:files_browse_operation]
    for child in client.raw.list_dir(upload="UP1", path="relax", include_entry_info=True):
        print(child.name, child.size, child.entry_id)
    # --8<-- [end:files_browse_operation]
    assert lines(capsys) == ["INCAR 153 None", "KPOINTS 48 None", "POSCAR 135 None", "vasprun.xml 514 E_relax"]


# ── files and entries ──────────────────────────────────────────────────────────
def test_file_to_entry(setup, capsys):
    client, project = setup
    # --8<-- [start:files_to_entry]
    mainfile = project["relax/vasprun.xml"]
    print(mainfile.entry)                      # the entry parsed from this file
    print(project["relax/INCAR"].entry)        # not a mainfile
    # --8<-- [end:files_to_entry]
    assert lines(capsys) == ["<Entry E_relax>", "None"]


def test_entry_to_files(setup, capsys):
    client, project = setup
    # --8<-- [start:files_from_entry]
    entry = Entry("E_relax", client=client)
    folder = entry.folder                      # the folder that holds the mainfile
    print(folder)
    print(folder["INCAR"].read_text().splitlines()[0])
    # --8<-- [end:files_from_entry]
    assert lines(capsys) == ["<RawDir UP1:relax/>", "SYSTEM = Si bulk, PBE relaxation"]


# ── read ───────────────────────────────────────────────────────────────────────
def test_read_text(setup, capsys):
    client, project = setup
    # --8<-- [start:files_read_text]
    text = project["relax/POSCAR"].read_text()
    print(text.splitlines()[0])
    # --8<-- [end:files_read_text]
    assert lines(capsys) == ["Si2 diamond"]


def test_read_range(setup, capsys):
    client, project = setup
    # --8<-- [start:files_read_range]
    head = project["relax/INCAR"].read_bytes(offset=0, length=31)
    print(head.decode())
    # --8<-- [end:files_read_range]
    assert lines(capsys) == ["SYSTEM = Si bulk, PBE relaxatio"]


def test_read_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:files_read_operation]
    data = client.raw.read_bytes(upload="UP1", path="relax/POSCAR")
    print(data.decode().splitlines()[0])
    # --8<-- [end:files_read_operation]
    assert lines(capsys) == ["Si2 diamond"]


# ── download ───────────────────────────────────────────────────────────────────
def test_download_file(setup, capsys):
    client, project = setup
    # --8<-- [start:files_download_file]
    saved = project["relax/POSCAR"].download_file(destination="out/POSCAR")
    print(saved.as_posix(), saved.stat().st_size, "bytes")
    # --8<-- [end:files_download_file]
    # --8<-- [start:files_download_existing]
    try:
        project["relax/POSCAR"].download_file(destination="out/POSCAR")
    except FileExistsError as error:
        print(error)
    project["relax/POSCAR"].download_file(destination="out/POSCAR", replace_existing=True)
    # --8<-- [end:files_download_existing]
    out = lines(capsys)
    assert out[0] == "out/POSCAR 135 bytes" and out[1].endswith("POSCAR exists. Pass replace_existing=True to replace it.")


def test_download_file_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:files_download_file_operation]
    saved = client.raw.download(upload="UP1", path="relax/POSCAR", destination="out/POSCAR")
    print(saved.as_posix(), saved.stat().st_size, "bytes")
    # --8<-- [end:files_download_file_operation]
    assert lines(capsys) == ["out/POSCAR 135 bytes"]


def test_download_folder(setup, capsys):
    client, project = setup
    # --8<-- [start:files_download_folder]
    import zipfile

    saved = project["relax"].download_folder(destination="out/relax.zip")
    print(sorted(zipfile.ZipFile(saved).namelist()))
    # --8<-- [end:files_download_folder]
    assert lines(capsys) == ["['relax/INCAR', 'relax/KPOINTS', 'relax/POSCAR', 'relax/vasprun.xml']"]


def test_download_folder_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:files_download_folder_operation]
    import zipfile

    saved = client.raw.download(upload="UP1", path="relax", destination="out/relax.zip", compress=True)
    print(sorted(zipfile.ZipFile(saved).namelist()))
    # --8<-- [end:files_download_folder_operation]
    assert lines(capsys) == ["['relax/INCAR', 'relax/KPOINTS', 'relax/POSCAR', 'relax/vasprun.xml']"]


def test_download_project(setup, nomad_data, capsys):
    client, project = setup
    nomad_data.uploads["UP1"]["published"] = True
    # --8<-- [start:files_download_project]
    import zipfile

    saved = project.files.download_folder(destination="out/UP1.zip")     # published projects
    print(len(zipfile.ZipFile(saved).namelist()), "files")
    # --8<-- [end:files_download_project]
    assert lines(capsys) == ["4 files"]


def test_download_project_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:files_download_project_operation]
    import zipfile

    saved = client.raw.download_upload(upload="UP1", destination="out/UP1.zip")
    print(len(zipfile.ZipFile(saved).namelist()), "files")
    # --8<-- [end:files_download_project_operation]
    assert lines(capsys) == ["4 files"]


def test_download_project_unpublished(setup, capsys):
    client, project = setup
    # --8<-- [start:files_download_project_unpublished]
    try:
        project.files.download_folder(destination="out/UP1.zip")
    except ValueError as error:
        print(error)
    # --8<-- [end:files_download_project_unpublished]
    assert lines(capsys) == ["NOMAD offers the whole project as one zip only after publishing. "
                             "Download its folders one by one instead."]


# ── upload ─────────────────────────────────────────────────────────────────────
def test_upload_into_folder(setup, capsys):
    client, project = setup
    # --8<-- [start:files_upload_folder]
    project["relax"].upload_files(files=["notes.md"])     # waits until NOMAD has processed again
    print(project.metadata.process_status)
    print([file.name for file in project["relax"].files()])
    # --8<-- [end:files_upload_folder]
    assert lines(capsys) == ["SUCCESS", "['INCAR', 'KPOINTS', 'POSCAR', 'notes.md', 'vasprun.xml']"]


def test_upload_top(setup, capsys):
    client, project = setup
    # --8<-- [start:files_upload_top]
    project.files.upload_files(files=["notes.md"])
    print([node.name for node in project.files])
    # --8<-- [end:files_upload_top]
    assert lines(capsys) == ["['notes.md', 'relax']"]


def test_upload_no_processing(setup, capsys):
    client, project = setup
    # --8<-- [start:files_upload_no_processing]
    project["relax"].upload_files(files=["notes.md"], process=False)
    print(project.metadata.process_status)                # unchanged: no processing started
    # --8<-- [end:files_upload_no_processing]
    assert lines(capsys) == ["SUCCESS"]


def test_upload_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:files_upload_operation]
    upload = client.raw.upload_files(upload="UP1", path="relax", files=["notes.md"])
    print(upload.process_status)                          # returns at once
    upload = client.uploads.wait(upload).result(timeout=600)
    print(upload.process_status)
    # --8<-- [end:files_upload_operation]
    assert lines(capsys) == ["PENDING", "SUCCESS"]


def test_unsafe_archive(setup, capsys):
    client, project = setup
    # --8<-- [start:files_unsafe_archive]
    try:
        project["relax"].upload_files(files=["unsafe.zip"])
    except ValueError as error:
        print(error)
    # --8<-- [end:files_unsafe_archive]
    assert lines(capsys) == ["unsafe.zip contains an unsafe member '../outside.txt'."]
    assert zipfile.ZipFile("unsafe.zip").namelist() == ["../outside.txt"]


# ── folders and deleting ───────────────────────────────────────────────────────
def test_create_folder(setup, capsys):
    client, project = setup
    # --8<-- [start:files_create_folder]
    plots = project.files.create_folder("analysis/plots")    # parents are created too
    print(plots, [node.name for node in project["analysis"]])
    # --8<-- [end:files_create_folder]
    assert lines(capsys) == ["<RawDir UP1:analysis/plots/> ['plots']"]


def test_create_folder_chain(setup, capsys):
    client, project = setup
    # --8<-- [start:files_create_folder_chain]
    plots = project.files.create_folder("analysis").create_folder("plots")
    print(plots)
    # --8<-- [end:files_create_folder_chain]
    assert lines(capsys) == ["<RawDir UP1:analysis/plots/>"]


def test_create_folder_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:files_create_folder_operation]
    client.raw.create_dir(upload="UP1", path="analysis/plots")
    print([child.name for child in client.raw.list_dir(upload="UP1", path="analysis")])
    # --8<-- [end:files_create_folder_operation]
    assert lines(capsys) == ["['plots']"]


def test_delete_file(setup, capsys):
    client, project = setup
    # --8<-- [start:files_delete_file]
    project["relax/KPOINTS"].delete_file(confirm=True)
    print([file.name for file in project["relax"].files()])
    # --8<-- [end:files_delete_file]
    assert lines(capsys) == ["['INCAR', 'POSCAR', 'vasprun.xml']"]


def test_delete_folder(setup, capsys):
    client, project = setup
    project.files.create_folder("analysis/plots")
    # --8<-- [start:files_delete_folder]
    project["analysis"].delete_folder(confirm=True)
    print([node.name for node in project.files])
    # --8<-- [end:files_delete_folder]
    assert lines(capsys) == ["['relax']"]


def test_delete_needs_confirm(setup, capsys):
    client, project = setup
    # --8<-- [start:files_delete_confirm]
    try:
        project.files.delete_folder()
    except ValueError as error:
        print(error)
    # --8<-- [end:files_delete_confirm]
    assert lines(capsys) == ["Deleting every file in the project cannot be undone. Pass confirm=True."]


def test_delete_operation(setup, capsys):
    client, project = setup
    # --8<-- [start:files_delete_operation]
    client.raw.delete(upload="UP1", path="relax/KPOINTS")
    print([child.name for child in client.raw.list_dir(upload="UP1", path="relax")])
    # --8<-- [end:files_delete_operation]
    assert lines(capsys) == ["['INCAR', 'POSCAR', 'vasprun.xml']"]
