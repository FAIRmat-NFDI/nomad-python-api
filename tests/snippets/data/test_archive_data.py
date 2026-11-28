"""CI-tested examples for "Archive data".

The page shows the setup once (``archive_setup``); the other examples run with the
``client`` it creates. Tabs show equivalent forms of the same call.
"""

import json
import zipfile

import pytest

from nomad_python_api.data import Entry, Project

from nomad_python_api import units as u  # the setup snippet imports it the same way

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:archive_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api import units as u
    from nomad_python_api.data import Entry, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:archive_setup]
    with client:
        yield client
    capsys.readouterr()


# ── read part of an archive ────────────────────────────────────────────────────
def test_part(client, capsys):
    # --8<-- [start:archive_part]
    entry = client.entries.get_archive(entry="E_relax", required={"results": {"material": "*"}})
    material = entry.archive["results"]["material"]
    print(material["chemical_formula_hill"], material["symmetry"]["space_group_symbol"])
    print(list(entry.archive))                       # only the requested branch came back
    # --8<-- [end:archive_part]
    assert lines(capsys) == ["Si2 Fd-3m", "['results']"]


def test_part_several(client, capsys):
    # --8<-- [start:archive_part_several]
    entry = client.entries.get_archive(
        entry="E_relax",
        required={"results": {"material": "*", "method": "*"}, "workflow2": "*"},
    )
    print(sorted(entry.archive), sorted(entry.archive["results"]))
    # --8<-- [end:archive_part_several]
    assert lines(capsys) == ["['results', 'workflow2'] ['material', 'method']"]


def test_part_all(client, capsys):
    # --8<-- [start:archive_part_all]
    entry = client.entries.get_archive(entry="E_relax", required="*")     # the whole archive
    print(sorted(entry.archive))
    # --8<-- [end:archive_part_all]
    assert lines(capsys) == ["['metadata', 'results', 'run', 'workflow2']"]


def test_part_object(client, capsys):
    # --8<-- [start:archive_part_object]
    entry = Project("UP1", client=client)["relax/vasprun.xml"].entry          # an Entry object
    archive = client.entries.get_archive(entry=entry, required={"results": {"material": "*"}}).archive
    print(archive["results"]["material"]["chemical_formula_hill"])
    # --8<-- [end:archive_part_object]
    assert lines(capsys) == ["Si2"]


# ── simulation data and units ──────────────────────────────────────────────────
def test_run_with_units(client, capsys):
    # --8<-- [start:archive_run]
    entry = client.entries.get_archive(entry="E_relax", required={"run": "*", "workflow2": "*"})
    run = entry.archive["run"][0]
    print(run["program"]["name"], run["program"]["version"])
    print(run["method"][0]["dft"]["xc_functional"]["exchange"][0]["name"])
    for step, calculation in enumerate(run["calculation"]):
        energy = u.Quantity(calculation["energy"]["total"]["value"], u.joule)    # stored in SI
        print(f"step {step}: {energy.eV:.3f} eV")
    print("converged:", entry.archive["workflow2"]["results"]["is_converged_geometry"])
    # --8<-- [end:archive_run]
    assert lines(capsys) == ["VASP 6.4.2", "GGA_X_PBE", "step 0: -10.792 eV", "step 1: -10.800 eV",
                             "converged: True"]


def test_run_other_units(client, capsys):
    # --8<-- [start:archive_run_units]
    run = client.entries.get_archive(entry="E_relax", required={"run": "*"}).archive["run"][0]
    energy = u.Quantity(run["calculation"][-1]["energy"]["total"]["value"], u.joule)
    print(f"{energy.eV:.3f} eV | {energy.to('hartree').magnitude:.4f} Ha | {energy.to('Ry').magnitude:.4f} Ry")
    # --8<-- [end:archive_run_units]
    assert lines(capsys) == ["-10.800 eV | -0.3969 Ha | -0.7938 Ry"]


def test_run_si(client, capsys):
    # --8<-- [start:archive_run_si]
    run = client.entries.get_archive(entry="E_relax", required={"run": "*"}).archive["run"][0]
    print(run["calculation"][-1]["energy"]["total"]["value"], "J")          # the stored SI number
    # --8<-- [end:archive_run_si]
    assert lines(capsys) == ["-1.7304e-18 J"]


# ── references ─────────────────────────────────────────────────────────────────
def test_follow_reference(client, capsys):
    # --8<-- [start:archive_reference]
    run = client.entries.get_archive(entry="E_relax", required={"run": "*"}).archive["run"][0]
    final = run["calculation"][-1]
    print(final["system_ref"])                                # a reference inside the same archive
    index = int(final["system_ref"].rsplit("/", 1)[1])        # "#/run/0/system/1" → 1
    atoms = run["system"][index]["atoms"]
    lattice = u.Quantity(atoms["lattice_vectors"], u.meter)
    print(atoms["labels"], lattice.angstrom[0])
    # --8<-- [end:archive_reference]
    assert lines(capsys) == ["#/run/0/system/1", "['Si', 'Si'] [0.0, 2.715, 2.715]"]


def test_follow_reference_path(client, capsys):
    # --8<-- [start:archive_reference_path]
    archive = client.entries.get_archive(entry="E_relax", required={"run": "*"}).archive
    reference = archive["run"][0]["calculation"][-1]["system_ref"]
    node = archive
    for part in reference.lstrip("#/").split("/"):            # run → 0 → system → 1
        node = node[int(part)] if part.isdigit() else node[part]
    print(node["atoms"]["labels"])
    # --8<-- [end:archive_reference_path]
    assert lines(capsys) == ["['Si', 'Si']"]


# ── many entries ───────────────────────────────────────────────────────────────
def test_many(client, capsys):
    # --8<-- [start:archive_many]
    archives = client.entries.iter_archives(
        owner="visible",
        query={"upload_id": "UP1"},
        required={"results": {"material": "*", "method": "*"}},
        page_size=20,
    )
    for entry in archives:
        results = entry.archive["results"]
        print(entry.entry_id, results["material"]["chemical_formula_hill"],
              results["method"]["simulation"]["program_name"])
    # --8<-- [end:archive_many]
    assert lines(capsys) == ["E_relax Si2 VASP"]


def test_many_page(client, capsys):
    # --8<-- [start:archive_many_page]
    page = client.entries.query_archives(
        owner="visible",
        query={"upload_id": "UP1"},
        required={"results": {"material": "*"}},
        pagination={"page_size": 20},
    )
    print("total:", page.pagination.total, [entry.entry_id for entry in page.data])
    # --8<-- [end:archive_many_page]
    assert lines(capsys) == ["total: 1 ['E_relax']"]


# ── downloads ──────────────────────────────────────────────────────────────────
def test_download_one(client, capsys):
    # --8<-- [start:archive_download]
    import json

    saved = client.entries.download_archive(entry="E_relax", destination="out/E_relax.archive.json")
    print(sorted(json.loads(saved.read_text())))
    # --8<-- [end:archive_download]
    assert lines(capsys) == ["['metadata', 'results', 'run', 'workflow2']"]


def test_download_one_reference(client, capsys):
    # --8<-- [start:archive_download_reference]
    import json

    reference = Entry("E_relax", client=client).reference        # e.g. stored by an earlier job
    saved = client.entries.download_archive(entry=reference, destination="out/E_relax.archive.json")
    print(sorted(json.loads(saved.read_text())))
    # --8<-- [end:archive_download_reference]
    assert lines(capsys) == ["['metadata', 'results', 'run', 'workflow2']"]


def test_download_many(client, capsys):
    # --8<-- [start:archive_download_many]
    import zipfile

    saved = client.entries.download_archives(
        owner="visible", query={"upload_id": "UP1"}, destination="out/archives.zip")
    print(zipfile.ZipFile(saved).namelist())
    # --8<-- [end:archive_download_many]
    assert lines(capsys) == ["['E_relax.json']"]
    assert json.loads(zipfile.ZipFile("out/archives.zip").read("E_relax.json"))["metadata"]["entry_id"] == "E_relax"


def test_download_many_sections(client, capsys):
    # --8<-- [start:archive_download_many_sections]
    import zipfile

    saved = client.entries.download_archives(
        owner="visible",
        query={"upload_id": "UP1"},
        required={"results": "*", "metadata": "*"},        # only these sections in each file
        destination="out/results.zip",
    )
    print(zipfile.ZipFile(saved).namelist())
    # --8<-- [end:archive_download_many_sections]
    assert lines(capsys) == ["['E_relax.json']"]


# ── schema packages ────────────────────────────────────────────────────────────
def test_schema_package(client, capsys):
    # --8<-- [start:archive_schema_package]
    package = client.metainfo.get_package(definition_id="9f1e2d3c4b5a69788776655443322110ffeeddcc")
    print(package.data["name"], "from upload", package.upload_id)
    for section in package.data["section_definitions"]:
        fields = [(q["name"], q.get("unit")) for q in section["quantities"]]
        print(section["name"], fields)
    # --8<-- [end:archive_schema_package]
    assert lines(capsys) == ["Lab samples from upload UPL",
                             "LabSample [('sample_id', None), ('mass', 'milligram'), ('anneal_T', 'kelvin'), ('simulation', None)]"]


def test_schema_package_record(client, capsys):
    # --8<-- [start:archive_schema_package_record]
    package = client.metainfo.get_package(definition_id="9f1e2d3c4b5a69788776655443322110ffeeddcc")
    print("defined in entry", package.entry_id, "of upload", package.upload_id)
    project = Project(package.upload_id, client=client)          # continue with the project object
    print(project)
    # --8<-- [end:archive_schema_package_record]
    out = lines(capsys)
    assert out[0].startswith("defined in entry ") and out[1] == "<Project UPL>"
