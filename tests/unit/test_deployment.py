import json
from pathlib import Path

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient, Scope
from nomad_python_api.data import Deployment, Parser
from nomad_python_api.exceptions import InvalidResponseError
from nomad_python_api.identity import BearerTokenCredential

INFO = json.loads((Path(__file__).parents[1] / "snippets" / "data" / "fixtures" / "deployment" / "info.json")
                  .read_text(encoding="utf-8"))


@pytest.fixture
def server(nomad_http):
    calls = []

    def respond(request):
        calls.append(request.url.path)
        return httpx.Response(200, json=server.reply)

    server = type("Server", (), {"reply": INFO, "calls": calls})
    nomad_http.respond = respond
    return server


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_info_operation(client, server):
    info = client.info.get()
    assert server.calls == ["/prod/v1/api/v1/info"]
    assert (info.version, info.deployment, info.oasis) == ("2.0.1", "nomad-prod", False)
    assert client.info.get_operation_info("get").required_scopes == {Scope.INFO_READ}
    server.reply = {"plugin_packages": "not a list"}
    with pytest.raises(InvalidResponseError, match="info.get"):
        client.info.get()


def test_one_deployment_per_client_read_once(client, server):
    deployment = Deployment(client=client)
    assert deployment is client.data.deployment and repr(deployment).startswith("<Deployment https://")
    assert deployment.version == "2.0.1" and deployment.name == "nomad-prod" and deployment.oasis is False
    deployment.parsers, deployment.plugins
    assert len(server.calls) == 1
    deployment.refresh()
    assert len(server.calls) == 2 and repr(deployment) == "<Deployment nomad-prod · NOMAD 2.0.1>"


def test_parsers_merge_plugins_and_built_ins(client, server):
    parsers = client.data.deployment.parsers
    assert parsers.names == ["vasp", "quantumespresso", "eln", "archive", "tabular"]
    vasp = parsers["vasp"]
    assert isinstance(vasp, Parser) and not vasp.built_in and vasp.plugin.name == "electronicparsers"
    assert parsers["parsers/vasp"] is vasp and parsers["electronicparsers:vasp_parser_entry_point"] is vasp
    assert parsers["archive"].built_in and parsers["archive"].plugin is None
    with pytest.raises(KeyError, match="no parser 'vaspp'. Did you mean vasp"):
        parsers["vaspp"]
    assert [p.name for p in parsers.find("espresso")] == ["quantumespresso"]


def test_for_file_uses_names_then_contents(client, server):
    parsers = client.data.deployment.parsers
    assert [p.name for p in parsers.for_file("relax/vasprun.xml")] == ["vasp", "quantumespresso"]
    head = (Path(__file__).parents[1] / "snippets" / "data" / "fixtures" / "si_vasp" / "relax"
            / "vasprun.xml").read_text(encoding="utf-8")[:2048]
    assert [p.name for p in parsers.for_file("relax/vasprun.xml", contents=head)] == ["vasp"]
    assert parsers["vasp"].matches("relax/vasprun.xml", contents=head.encode())
    assert [p.name for p in parsers.for_file("relax/POSCAR")] == ["quantumespresso"]   # its name pattern is .*
    assert parsers.for_file("relax/POSCAR", contents="Si\n1.0\n0 2.715 2.715\n") == []


def test_plugins_schema_packages_apps_normalizers(client, server):
    deployment = client.data.deployment
    plugin = deployment.plugins["electronicparsers"]
    assert plugin.version == "1.1.1" and [p.name for p in plugin.entry_points] == ["vasp", "quantumespresso"]
    assert [p.module for p in deployment.schema_packages] == ["runschema", "simulationworkflowschema",
                                                              "nomad_simulations.schema_packages"]
    assert deployment.schema_packages["runschema"].name == "RunSchema"
    assert deployment.apps["entries"].label == "Entries"
    assert deployment.normalizers.names[0] == "DosNormalizer" and "SystemNormalizer" in deployment.normalizers
    assert deployment.codes == {"VASP": "https://www.vasp.at/"}


def test_describe_texts(client, server):
    deployment = client.data.deployment
    text = str(deployment.describe())
    assert "NOMAD     2.0.1" in text and "Oasis     no" in text and "5 parsers, 6 plugins" in text
    vasp = dict(deployment.parsers["vasp"].describe().facts)
    assert vasp["plugin"] == "electronicparsers" and vasp["file name"] == ".*[^/]*xml[^/]*"
    assert deployment.parsers.describe().group("Parsers")[3].kind == "built in"
    assert deployment.plugins["runschema"].describe().group("Entry points")[0].kind == "schema_package"


def test_contents_are_checked_like_nomad_only_at_the_start():
    from nomad_python_api.data._deployment import MATCHING_SIZE, Parser

    parser = Parser(None, {"name": "parsers/x", "mainfile_name_re": r".*\.out", "mainfile_contents_re": "MARK"})
    assert parser.matches("a.out", contents="MARK" + "x" * 10)
    late = "x" * MATCHING_SIZE + "MARK"                       # beyond what NOMAD reads
    assert not parser.matches("a.out", contents=late)
    assert not parser.matches("a.out", contents=late.encode())
    assert parser._pattern("mainfile_contents_re") is parser._pattern("mainfile_contents_re")   # compiled once


def test_an_invalid_deployment_pattern_never_matches():
    from nomad_python_api.data._deployment import Parser

    parser = Parser(None, {"name": "parsers/broken", "mainfile_name_re": "([unclosed"})
    with pytest.warns(RuntimeWarning, match="not a valid pattern"):
        assert not parser.matches("a.out")
    assert not parser.matches("b.out")                        # warned once, still no match
