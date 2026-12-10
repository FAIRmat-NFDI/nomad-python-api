"""Executable examples for installed Oasis schema packages."""

from nomad.metainfo import MSection
from runschema.calculation import Calculation

from nomad_python_api.data import Schema
from nomad_python_api.data._metainfo import python_source


def test_installed_plugin_class(client, capsys):
    # --8<-- [start:plugins_import]
    from runschema.calculation import Calculation

    calculation = Calculation(n_scf_iterations=8)
    print(isinstance(calculation, MSection))
    print(calculation.m_def.qualified_name())
    print(calculation.n_scf_iterations)
    # --8<-- [end:plugins_import]

    assert capsys.readouterr().out.splitlines()[-1] == "8"


def test_plugin_lookup_uses_installed_class(client):
    # --8<-- [start:plugins_lookup]
    schema = Schema("runschema.calculation.Calculation", client=client)
    cls = schema.section

    assert cls is Calculation
    # --8<-- [end:plugins_lookup]


def test_plugin_import_source_is_safe():
    # --8<-- [start:plugins_import_source]
    source = python_source([Calculation], title="Installed schema imports")
    print(source)
    # --8<-- [end:plugins_import_source]

    assert "from runschema.calculation import Calculation" in source
    assert "class Calculation" not in source


def test_validate_native_data_type(client):
    # --8<-- [start:data_as_model]
    from nomad.datamodel.data import EntryData
    from nomad_python_api.data import Entry

    entry = Entry("E_sample", client=client)
    data = entry.data_as_model(EntryData)

    print(data.m_def.qualified_name())
    # --8<-- [end:data_as_model]

    assert isinstance(data, EntryData)


def test_complete_archive_with_injected_schema(client, capsys):
    # --8<-- [start:complete_archive]
    from nomad.datamodel.data import EntryData
    from nomad_python_api.data import Entry

    entry = Entry.get(
        "E_sample",              # Example ID; NOMAD IDs are generated strings.
        client=client,
        schema=EntryData,        # data must be an EntryData (or a subclass)
        prefetch="*",            # load every archive section in one request
    )
    archive = entry.archive.native   # NOMAD's own EntryArchive, complete

    print(archive.data.sample_id)
    print(type(archive).__name__)
    # --8<-- [end:complete_archive]

    assert capsys.readouterr().out.splitlines() == ["Si-W-01", "EntryArchive"]


def test_automatic_native_data(client, capsys):
    # --8<-- [start:automatic_data]
    from nomad_python_api.data import Entry

    entry = Entry("E_sample", client=client)
    data = entry.data

    print(data.sample_id)
    print(data.m_def.name)
    # --8<-- [end:automatic_data]

    output = capsys.readouterr().out.splitlines()
    assert output == ["Si-W-01", "LabSample"]


def test_generate_editor_stubs(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    # --8<-- [start:plugin_stubs]
    from pathlib import Path
    from runschema.calculation import Calculation
    from nomad_python_api.stubs import generate_stubs

    files = generate_stubs(
        [Calculation],
        Path(".nomad-stubs"),
        include_related=False,
    )
    print(files[0])
    # --8<-- [end:plugin_stubs]

    assert files[0].exists()


def test_check_compatibility(oasis_data, capsys):
    # --8<-- [start:check_compatibility]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import Deployment
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(
        os.environ["NOMAD_OASIS_PAT"],
        endpoint="https://nomad.example.org/nomad-oasis/api/v1",
    )

    with NomadClient(credential=credential) as client:
        compatibility = Deployment(client=client).compatibility()
        print(compatibility.nomad.name, compatibility.nomad.status)
        for check in compatibility.problems:
            print(check.name, check.status, "->", check.fix)
    # --8<-- [end:check_compatibility]

    assert capsys.readouterr().out.splitlines() == [
        "nomad-lab ok",
        'hu_lab missing -> pip install "hu_lab==0.3.0"',
        'runschema different_minor -> pip install "nomad-schema-plugin-run==1.1.2"',
    ]


def test_check_compatibility_chained(oasis_data):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_OASIS_PAT"],
                                       endpoint="https://nomad.example.org/nomad-oasis/api/v1")
    with NomadClient(credential=credential) as client:
        # --8<-- [start:check_compatibility_chained]
        compatibility = client.data.deployment.compatibility()
        print(compatibility.ok)
        # --8<-- [end:check_compatibility_chained]
        assert compatibility.ok is False
