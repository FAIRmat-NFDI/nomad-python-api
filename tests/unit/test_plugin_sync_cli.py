"""plugins sync (API and CLI), the schema CLI connection, and untyped-data messages."""

import sys
from types import SimpleNamespace

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.cli import main
from nomad_python_api.data import _compat
from nomad_python_api.data._untyped import untyped
from nomad_python_api.exceptions import ModelNotInstalledError
from nomad_python_api.identity import BearerTokenCredential
from fake_nomad import nomad_info

INFO = nomad_info(**{
    "version": "2.0.1", "deployment": "lab-oasis", "oasis": True,
    "plugin_entry_points": [
        {"id": "hu_lab.schema_packages:xps", "entry_point_type": "schema_package", "plugin_package": "hu_lab"},
        {"id": "zeiss_lab.schema:zeiss", "entry_point_type": "schema_package", "plugin_package": "zeiss_lab"},
        {"id": "runschema:run_schema", "entry_point_type": "schema_package", "plugin_package": "runschema"},
        {"id": "nomad_simulations.schema_packages:simulations", "entry_point_type": "schema_package",
         "plugin_package": "nomad_simulations"},
    ],
    "plugin_packages": [
        {"name": "hu_lab", "version": "0.3.0", "entry_points": ["hu_lab.schema_packages:xps"]},
        {"name": "zeiss_lab", "version": "1.4.0", "repository": "https://github.com/example/zeiss-lab",
         "entry_points": ["zeiss_lab.schema:zeiss"]},
        {"name": "runschema", "version": "1.1.2", "entry_points": ["runschema:run_schema"]},
        {"name": "nomad_simulations", "version": "0.10.0", "entry_points": ["nomad_simulations.schema_packages:simulations"]},
    ],
})


@pytest.fixture
def server(nomad_http):
    def respond(request):
        if request.url.path.endswith("/info"):
            return httpx.Response(200, json=INFO)
        return httpx.Response(404, json={"detail": "not found"})

    nomad_http.respond = respond


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_sync_plans_by_default_and_names_each_source(client, server):
    report = client.data.deployment.sync_plugins()
    by_name = {item.name: item for item in report.items}
    assert by_name["nomad_simulations"].status == "matching"
    run = by_name["runschema"]                                               # installed under another version
    assert (run.requirement, run.confirmed, run.status) == ("nomad-schema-plugin-run==1.1.2", True, "planned")
    assert run.source == "the distribution installed here"
    zeiss = by_name["zeiss_lab"]                                             # a Git tag assumed from the version
    assert zeiss.requirement == "git+https://github.com/example/zeiss-lab@v1.4.0"
    assert (zeiss.confirmed, zeiss.status) == (False, "skipped") and "can be moved" in zeiss.source
    assert zeiss.repository == "https://github.com/example/zeiss-lab"
    hu = by_name["hu_lab"]                                                   # a distribution name guessed
    assert (hu.requirement, hu.confirmed, hu.status) == ("hu_lab==0.3.0", False, "skipped")
    assert "allow_unconfirmed=True" in hu.message and "guess" in hu.source
    assert not report.ok and "hu_lab" in str(report) and "from the distribution installed here" in str(report)
    allowed = client.data.deployment.sync_plugins(allow_unconfirmed=True)
    assert {i.name: i.status for i in allowed.items if i.name in ("hu_lab", "zeiss_lab")} == {
        "hu_lab": "planned", "zeiss_lab": "planned"}


def test_sync_installs_only_confirmed_with_yes(client, server, monkeypatch, tmp_path):
    monkeypatch.setattr(_compat, "installer_command", lambda: ("pip-install",))
    ran = []

    def run(argv):
        ran.append(argv)
        return SimpleNamespace(returncode=1 if "plugin-run" in argv[-1] else 0, stderr="ERROR: no matching distribution")

    report = _compat.sync_plugins(client.data.deployment, yes=True, allow_system=True, run=run,
                                  only=("hu_lab", "zeiss_lab", "runschema", "missing_one"),
                                  requirements=str(tmp_path / "requirements.txt"))
    statuses = {item.name: (item.status, item.message) for item in report.items}
    assert statuses["runschema"] == ("failed", "pip: ERROR: no matching distribution")
    assert statuses["hu_lab"][0] == statuses["zeiss_lab"][0] == "skipped"           # not passed to pip
    assert statuses["missing_one"] == ("skipped", "not a schema plugin of this deployment")
    assert ran == [["pip-install", "nomad-schema-plugin-run==1.1.2"]]
    assert (tmp_path / "requirements.txt").read_text().splitlines() == ["nomad-schema-plugin-run==1.1.2"]


def test_sync_installs_unconfirmed_when_allowed(client, server, monkeypatch):
    monkeypatch.setattr(_compat, "installer_command", lambda: ("pip-install",))
    ran = []
    report = _compat.sync_plugins(client.data.deployment, yes=True, allow_system=True, allow_unconfirmed=True,
                                  only=("hu_lab", "zeiss_lab"),
                                  run=lambda argv: ran.append(argv) or SimpleNamespace(returncode=0, stderr=""))
    assert {item.status for item in report.items} == {"installed"}
    assert ran == [["pip-install", "hu_lab==0.3.0"], ["pip-install", "git+https://github.com/example/zeiss-lab@v1.4.0"]]


@pytest.mark.parametrize(("package", "why"), [
    ({"name": "--index-url=https://evil.example/simple", "version": "1.0"}, "not a valid distribution name"),
    ({"name": "lab", "version": "1.0 --pre"}, "not a valid version"),
    ({"name": "lab", "version": "-1"}, "not a valid version"),
    ({"name": "lab", "version": "1.0", "repository": "http://github.com/example/lab"}, "is not accepted"),
    ({"name": "lab", "version": "1.0", "repository": "https://user:secret@github.com/example/lab"}, "is not accepted"),
    ({"name": "lab", "version": "1.0", "repository": "https://github.com/example/lab?x=1"}, "is not accepted"),
    ({"name": "lab", "version": "1.0", "repository": "https://evil.example/example/lab"}, "is not accepted"),
])
def test_sync_refuses_invalid_values_from_the_deployment(nomad_http, monkeypatch, package, why):
    info = {**INFO, "plugin_entry_points": [{"id": f"{package['name']}:x", "entry_point_type": "schema_package",
                                             "plugin_package": package["name"]}],
            "plugin_packages": [{**package, "entry_points": [f"{package['name']}:x"]}]}
    nomad_http.respond = lambda request: (httpx.Response(200, json=info) if request.url.path.endswith("/info")
                                          else httpx.Response(404, json={"detail": "not found"}))
    monkeypatch.setattr(_compat, "installer_command", lambda: ("pip-install",))
    ran = []
    with NomadClient(credential=BearerTokenCredential("t")) as client:
        report = _compat.sync_plugins(client.data.deployment, yes=True, allow_system=True, allow_unconfirmed=True,
                                      run=lambda argv: ran.append(argv) or SimpleNamespace(returncode=0, stderr=""))
    item = next(i for i in report.items if i.name == package["name"])
    assert item.status == "refused" and why in item.message and not ran and not report.requirements


def test_ssh_repository_becomes_a_pip_git_url():
    assert _compat._git_url("git@gitlab.mpcdf.mpg.de:nomad/lab-plugin") == "ssh://git@gitlab.mpcdf.mpg.de/nomad/lab-plugin"
    assert _compat._git_url("https://gitlab.example.org/group/sub/plugin/") == "https://gitlab.example.org/group/sub/plugin"
    assert _compat._git_url("git@evil.example:x/y") is None


def test_sync_refuses_a_system_python(client, server, monkeypatch):
    monkeypatch.setattr(_compat, "installer_command", lambda: ("pip-install",))
    monkeypatch.setattr(sys, "base_prefix", sys.prefix)
    with pytest.raises(RuntimeError, match="not a virtual environment"):
        client.data.deployment.sync_plugins(yes=True)
    assert client.data.deployment.sync_plugins(dry_run=True).items            # planning is always fine


def test_cli_plugins_sync_dry_run(server, monkeypatch, capsys):
    monkeypatch.setenv("NOMAD_PAT", "t")
    assert main(["plugins", "sync", "--dry-run", "--only", "runschema"]) == 0
    out = capsys.readouterr().out
    assert "runschema" in out and "nomad-schema-plugin-run==1.1.2" in out


def test_cli_plugins_sync_runs_without_a_token(nomad_http, monkeypatch, capsys):
    """/info is public: without NOMAD_PAT, plugins sync reads it anonymously (no Authorization header)."""
    seen = []

    def respond(request):
        seen.append(request.headers.get("Authorization"))
        return httpx.Response(200, json=INFO) if request.url.path.endswith("/info") else httpx.Response(404)

    nomad_http.respond = respond
    monkeypatch.delenv("NOMAD_PAT", raising=False)
    assert main(["plugins", "sync", "--dry-run", "--only", "runschema"]) == 0
    captured = capsys.readouterr()
    assert "nomad-schema-plugin-run==1.1.2" in captured.out and "without logging in" in captured.err
    assert seen and all(header is None for header in seen)


def test_cli_still_needs_the_token_for_schema_generate(server, monkeypatch, capsys):
    monkeypatch.delenv("NOMAD_PAT", raising=False)
    with pytest.raises(SystemExit):
        main(["schema", "generate", "--entry", "E1", "--output", "x.py"])
    assert "Set the environment variable NOMAD_PAT" in capsys.readouterr().err


def test_cli_schema_generate_needs_one_source(server, monkeypatch, capsys):
    monkeypatch.setenv("NOMAD_PAT", "t")
    with pytest.raises(SystemExit):
        main(["schema", "generate", "--definition-id", "a" * 40, "--entry", "E1", "--output", "x.py"])
    assert "Pass one of --definition-id" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        main(["schema", "generate", "--project", "UP1", "--output", "x.py"])
    assert "--project needs --path" in capsys.readouterr().err


@pytest.mark.parametrize(("model", "expected"), [
    ("hu_lab.schema_packages.xps.XPSMeasurement", "nomad-api plugins sync --url"),
    ("../uploads/UP_B/raw/lab.archive.yaml#/definitions/section_definitions/0",
     "in project UP_B is not readable with your credentials"),
    ("lab.LabZeiss@" + "a" * 40, "nomad-api schema generate --definition-id " + "a" * 40),
    (None, "comes from a plugin that is not installed here"),
])
def test_untyped_messages_name_the_fix(client, model, expected):
    values = {"m_def": model, "name": "x"} if model else {"title": "x"}
    section = untyped(values, "/data" if model else "/WKlogic", client.data)
    assert section["name" if model else "title"] == "x" and isinstance(section, dict)
    assert section.raw.__getattr__("name" if model else "title") == "x"
    assert not hasattr(section, "peaks")                    # AttributeError subclass: hasattr works
    with pytest.raises(ModelNotInstalledError, match=expected.replace("(", r"\(").replace("?", r"\?")):
        section.peaks


def test_plugin_hint_uses_info_when_read(client, server):
    client.data.deployment.info
    section = untyped({"m_def": "hu_lab.schema_packages.xps.XPSMeasurement"}, "/data", client.data)
    with pytest.raises(ModelNotInstalledError, match=r'--only hu_lab   \(or pip install "hu_lab==0\.3\.0"\)'):
        section.regions


def test_cli_schema_generate_passes_the_cache_name(server, monkeypatch, capsys, tmp_path):
    from nomad_python_api import schema_tools
    from nomad_python_api.data import _data

    calls = {}

    class Package:
        def to_module(self, output, **options):
            calls.update(options, output=output)
            return (tmp_path / "nomad_schemas" / f"{options['name']}.py",)

    monkeypatch.setenv("NOMAD_PAT", "t")
    monkeypatch.setattr(_data.Data, "schema_package", lambda self, source, path=None: Package())
    monkeypatch.setattr(schema_tools, "schema_cache_dir", lambda: tmp_path)
    assert main(["schema", "generate", "--project", "UP1", "--path", "lab.archive.yaml", "--cache",
                 "--name", "lab_a"]) == 0
    assert calls["name"] == "lab_a" and calls["cache"] is True and calls["output"] is None
    assert "nomad_schemas.lab_a" in capsys.readouterr().out


def test_plugin_scope_and_missing_plugin(client):
    from nomad_python_api.data import PluginScope, plugins
    from nomad_python_api.exceptions import PluginNotInstalledError

    scope = plugins.runschema
    assert isinstance(scope, PluginScope) and repr(scope) == "plugins.runschema"
    from runschema.run import Run

    assert scope.Run is Run and scope.contains(Run)
    with pytest.raises(PluginNotInstalledError, match="--url <deployment> --only no_such_plugin"):
        plugins.no_such_plugin
    with pytest.raises(PluginNotInstalledError, match="--url https://"):
        client.data.plugins.no_such_plugin


def test_check_schema_needs_a_source_for_a_plain_class(client):
    from nomad.datamodel.data import EntryData

    class Plain(EntryData):
        pass

    with pytest.raises(ValueError, match="no recorded origin and is not a plugin class"):
        client.data.check_schema(Plain)
    with pytest.raises(TypeError, match="compares a section class"):
        client.data.check_schema(dict)


def test_section_name_uses_each_stored_definition_id(client):
    from nomad_python_api.data import SchemaPackage
    from nomad_python_api.metainfo import PackageDefinitionResponse

    a, b = "a" * 40, "b" * 40
    package = SchemaPackage(a, client=client)
    # The stored sections carry their own IDs; the result must not depend on list order.
    package._record = PackageDefinitionResponse(
        snapshot_section_ids=(b, a),
        data={"name": "lab", "section_definitions": [{"name": "Sample", "definition_id": a},
                                                     {"name": "Measurement", "definition_id": b}]})
    assert package.section_name(a) == "Sample" and package.section_name(b) == "Measurement"


def test_complex_quantities_and_inner_sections(client, monkeypatch):
    """Complex values are written {"re": ..., "im": ...}; inner sections are not looked up by name."""
    from runschema.method import FrequencyMesh

    from nomad_python_api.data import _schema_arg

    spec = FrequencyMesh.m_def.m_to_json_schema()["properties"]["points"]
    assert _schema_arg._quantity_differences(FrequencyMesh.m_def.all_quantities["points"], spec) == []

    from nomad.datamodel.data import ArchiveSection
    from nomad.metainfo import SubSection

    class Outer(ArchiveSection):
        class Inner(ArchiveSection):
            pass

        inner = SubSection(section_def=Inner)

    monkeypatch.setattr("nomad_python_api.data._schemas._importable", lambda cls: True)
    assert _schema_arg.compare_with_deployment(client.data, Outer.Inner) is None


def test_cli_plugins_sync_allow_unconfirmed(server, monkeypatch, capsys):
    monkeypatch.setenv("NOMAD_PAT", "t")
    assert main(["plugins", "sync", "--dry-run", "--only", "hu_lab"]) == 0
    assert "skipped" in capsys.readouterr().out
    assert main(["plugins", "sync", "--dry-run", "--only", "hu_lab", "--allow-unconfirmed"]) == 0
    assert "planned" in capsys.readouterr().out
