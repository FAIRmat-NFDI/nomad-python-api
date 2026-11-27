"""CI-tested examples for "Archive data"."""

import json
import zipfile

import pytest

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


def test_part(nomad_data, capsys):
    # --8<-- [start:archive_part]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        entry = client.entries.get_archive("E_relax", required={"results": {"material": "*"}})
        material = entry.archive["results"]["material"]
        print(material["chemical_formula_hill"], material["symmetry"]["space_group_symbol"])
        print(list(entry.archive))                       # only the requested branch came back
    # --8<-- [end:archive_part]
    assert lines(capsys) == ["Si2 Fd-3m", "['results']"]


def test_run_with_units(nomad_data, capsys):
    # --8<-- [start:archive_run]
    import os

    from nomad_python_api import NomadClient, units as u
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        entry = client.entries.get_archive("E_relax", required={"run": "*", "workflow2": "*"})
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


def test_follow_reference(nomad_data, capsys):
    # --8<-- [start:archive_reference]
    import os

    from nomad_python_api import NomadClient, units as u
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        run = client.entries.get_archive("E_relax", required={"run": "*"}).archive["run"][0]
        final = run["calculation"][-1]
        print(final["system_ref"])                                # a reference inside the same archive

        index = int(final["system_ref"].rsplit("/", 1)[1])        # "#/run/0/system/1" → 1
        atoms = run["system"][index]["atoms"]
        lattice = u.Quantity(atoms["lattice_vectors"], u.meter)
        print(atoms["labels"], lattice.angstrom[0])
    # --8<-- [end:archive_reference]
    assert lines(capsys) == ["#/run/0/system/1", "['Si', 'Si'] [0.0, 2.715, 2.715]"]


def test_many(nomad_data, capsys):
    # --8<-- [start:archive_many]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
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


def test_download_one(nomad_data, capsys):
    # --8<-- [start:archive_download]
    import json
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        saved = client.entries.download_archive("E_relax", destination="out/E_relax.archive.json")
        print(sorted(json.loads(saved.read_text())))
    # --8<-- [end:archive_download]
    assert lines(capsys) == ["['metadata', 'results', 'run', 'workflow2']"]


def test_download_many(nomad_data, capsys):
    # --8<-- [start:archive_download_many]
    import os
    import zipfile

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        saved = client.entries.download_archives(
            owner="visible", query={"upload_id": "UP1"}, destination="out/archives.zip")
        print(zipfile.ZipFile(saved).namelist())
    # --8<-- [end:archive_download_many]
    assert lines(capsys) == ["['E_relax.json']"]
    assert json.loads(zipfile.ZipFile("out/archives.zip").read("E_relax.json"))["metadata"]["entry_id"] == "E_relax"


def test_schema_package(nomad_data, capsys):
    # --8<-- [start:archive_schema_package]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        package = client.metainfo.get_package("9f1e2d3c4b5a69788776655443322110ffeeddcc")
        print(package.data["name"], "from upload", package.upload_id)
        for section in package.data["section_definitions"]:
            fields = [(q["name"], q.get("unit")) for q in section["quantities"]]
            print(section["name"], fields)
    # --8<-- [end:archive_schema_package]
    assert lines(capsys) == ["Lab samples from upload UP7",
                             "LabSample [('sample_id', None), ('mass', 'milligram'), ('anneal_T', 'kelvin')]"]
