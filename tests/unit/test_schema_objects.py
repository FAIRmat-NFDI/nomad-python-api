import json
from pathlib import Path

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import Schema, SchemaPackage
from nomad_python_api.exceptions import SchemaNotFoundError
from nomad_python_api.identity import BearerTokenCredential
from nomad.datamodel.metainfo import eln

ELN = json.loads((Path(__file__).parent / "fixtures" / "jsonschema" / "nomad.datamodel.metainfo.eln.ELNSample.json")
                 .read_text(encoding="utf-8"))
ID = "9f1e2d3c4b5a69788776655443322110ffeeddcc"


@pytest.fixture
def server(nomad_http):
    calls = []

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        calls.append((path, dict(request.url.params)))
        if path == f"/metainfo/{ID}":
            return httpx.Response(200, json={"entry_id": "E_schema", "upload_id": "UPL", "snapshot_section_ids": [ID],
                                             "data": {"name": "Lab samples", "section_definitions": []}})
        if path == "/schemas/nomad.datamodel.metainfo.eln.ELNSample":
            return httpx.Response(200, json=ELN)
        return httpx.Response(404, json={"detail": "not found"})

    nomad_http.respond = respond
    return calls


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_schema_package_identity_and_lazy_record(client, server):
    package = SchemaPackage(ID, client=client)
    assert package is SchemaPackage(ID, client=client) and repr(package) == f"<SchemaPackage {ID}>"
    assert not server                                                      # nothing read yet
    assert package.name == "Lab samples" and package.project.id == "UPL" and package.definition_ids == (ID,)
    assert package.entry.id == "E_schema" and len(server) == 1
    with pytest.raises(ValueError, match="40-character"):
        SchemaPackage("LabSample", client=client)


def test_schema_from_a_class_or_a_name(client, server):
    schema = Schema(eln.ELNSample, client=client)
    assert schema is Schema("nomad.datamodel.metainfo.eln.ELNSample@" + "0" * 40, client=client)
    assert schema.section is eln.ELNSample and not server                 # a generated class needs no request
    assert schema.definition_id == ELN["$id"].rsplit("@", 1)[1]
    schema.json_schema()
    schema.json_schema(unit_value=True)
    assert len(server) == 2 and server[1][1]["unit_value"] == "true"
    assert schema.describe().title == "ELNSample"


def test_schema_errors(client, server):
    missing = Schema("hu_lab.schema_packages.xps.Missing", client=client)
    with pytest.raises(SchemaNotFoundError):
        missing.section
    with pytest.raises(ValueError, match="project's schema file"):
        Schema("../upload/raw/schema.archive.yaml#/definitions/section_definitions/0", client=client)
    with pytest.raises(TypeError):
        Schema(42, client=client)
