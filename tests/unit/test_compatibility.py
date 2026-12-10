"""Installed nomad-lab and plugins compared with a deployment, and the warnings while reading data."""

import warnings

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import Compatibility, Entry
from nomad_python_api.data import _compat
from nomad_python_api.exceptions import DeploymentVersionWarning, UntypedDataWarning
from nomad_python_api.identity import BearerTokenCredential
from fake_nomad import nomad_info

INFO = nomad_info(**{
    "version": "2.0.1", "deployment": "lab-oasis", "oasis": True,
    "plugin_entry_points": [{"id": "hu_lab.schema_packages:xps", "entry_point_type": "schema_package",
                             "name": "SurfaceLabXPS", "plugin_package": "hu_lab"},
                            {"id": "runschema:run_schema", "entry_point_type": "schema_package",
                             "name": "RunSchema", "plugin_package": "runschema"},
                            {"id": "electronicparsers:vasp", "entry_point_type": "parser",
                             "name": "parsers/vasp", "plugin_package": "electronicparsers"}],
    "plugin_packages": [{"name": "hu_lab", "version": "0.3.0", "entry_points": ["hu_lab.schema_packages:xps"]},
                        {"name": "runschema", "version": "1.1.2", "entry_points": ["runschema:run_schema"]},
                        {"name": "electronicparsers", "version": "1.0.0", "entry_points": ["electronicparsers:vasp"]}],
})
XPS = {"data": {"m_def": "hu_lab.schema_packages.xps.XPSMeasurement", "lab_id": "XPS-03"}}


@pytest.fixture
def server(nomad_http):
    state = {"info": dict(INFO), "calls": []}

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        state["calls"].append(path)
        if path == "/info":
            return httpx.Response(200, json=state["info"])
        if path.endswith("/archive/query"):
            entry_id = path.split("/")[2]
            return httpx.Response(200, json={"entry_id": entry_id, "data": {
                "entry_id": entry_id, "upload_id": "UPX", "archive": XPS}})
        return httpx.Response(404, json={"detail": "not found"})

    nomad_http.respond = respond
    return state


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


@pytest.mark.parametrize(("deployed", "installed", "status"), [
    ("2.0.1", "2.0.3", "ok"), ("2.1.0", "2.0.1", "different_minor"), ("3.0.0", "2.0.1", "different_major"),
    ("2.0.1", None, "missing"), ("main", "2.0.1", "unknown"), ("v1.4.2.dev3+g1", "1.4.0", "ok"),
])
def test_compare_release_lines(deployed, installed, status):
    assert _compat.compare(deployed, installed) == status


def test_compatibility_lists_nomad_and_each_plugin(client, server):
    result = client.data.deployment.compatibility()
    assert isinstance(result, Compatibility) and not result.ok
    assert result.nomad.status == "ok" and result.nomad.fix is None
    assert result["hu_lab"].status == "missing"
    assert result["hu_lab"].fix == 'pip install "hu_lab==0.3.0"'
    run = result["runschema"]                       # /info's import name; installed as nomad-schema-plugin-run 1.0.5
    assert (run.status, run.distribution, run.installed) == ("different_minor", "nomad-schema-plugin-run", "1.0.5")
    assert run.fix == 'pip install "nomad-schema-plugin-run==1.1.2"'
    assert [c.name for c in result.checks] == ["nomad-lab", "hu_lab", "runschema"]   # parsers are server-side only
    assert [c.name for c in result.problems] == ["hu_lab", "runschema"]
    text = str(result.describe())
    assert "hu_lab" in text and "deployment 0.3.0 · installed —" in text
    assert server["calls"].count("/info") == 1
    with pytest.raises(KeyError, match="hu_lab"):
        result["nope"]


def test_untyped_plugin_data_warns_once_with_the_package_to_install(client, server):
    client.data.deployment.info                                       # /info already read: the hint names hu_lab
    with pytest.warns(UntypedDataWarning, match=r'hu_lab\.schema_packages\.xps\.XPSMeasurement.*pip install "hu_lab==0\.3\.0"'):
        data = Entry("E_xps", client=client).archive.data
    assert data["lab_id"] == "XPS-03"                                 # still readable as a mapping
    with warnings.catch_warnings():
        warnings.simplefilter("error", UntypedDataWarning)
        Entry("E_xps2", client=client).archive.data                  # same class: no second warning


def test_untyped_warning_never_reads_info_itself(client, server):
    with pytest.warns(UntypedDataWarning, match=r"deployment\.compatibility\(\).*project\.schemas"):
        Entry("E_xps", client=client).archive.data
    assert "/info" not in server["calls"]


def test_version_warning_once_after_info_was_read(client, server):
    server["info"]["version"] = "2.1.0"
    client.data.deployment.info
    with pytest.warns(DeploymentVersionWarning, match=r'runs NOMAD 2\.1\.0.*nomad-lab=='):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UntypedDataWarning)
            Entry("E_xps", client=client).archive.data
    with warnings.catch_warnings():
        warnings.simplefilter("error", DeploymentVersionWarning)
        warnings.simplefilter("ignore", UntypedDataWarning)
        Entry("E_xps2", client=client).archive.data


def test_a_listed_plugin_that_is_missing_here_says_what_to_install(client, server):
    xps = client.data.deployment.schema_packages["SurfaceLabXPS"]
    with pytest.raises(KeyError, match=r'pip install "hu_lab==0\.3\.0"'):
        xps.section("hu_lab.schema_packages.xps.XPSMeasurement")


def test_writing_a_plugin_class_of_another_version_warns_once(client, server):
    from runschema.calculation import Calculation

    from nomad_python_api.data._compat import warn_plugin_version

    client.data.deployment.info                                     # /info read: versions known
    with pytest.warns(DeploymentVersionWarning, match=r"deployment runs 1\.1\.2, 1\.0\.5 is installed"):
        warn_plugin_version(client.data, Calculation)
    with warnings.catch_warnings():
        warnings.simplefilter("error", DeploymentVersionWarning)
        warn_plugin_version(client.data, Calculation)                # once per plugin
