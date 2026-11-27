import json
import zipfile

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.datasets import Dataset
from nomad_python_api.exceptions import (
    DataWriteOutcomeUnknownError, DatasetNotFoundError, DatasetRequestError, DefinitionNotFoundError,
    UploadRequestError,
)
from nomad_python_api.identity import BearerTokenCredential

DS = {"dataset_id": "DS1", "dataset_name": "Si benchmark", "user_id": "alice-id", "dataset_type": "owned",
      "entries": ["E_relax"], "doi": None, "dataset_create_time": "2026-11-27T10:00:00Z"}
SECTION = "a" * 40


@pytest.fixture
def client(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as c:
        yield c


def test_dataset_lifecycle(client, nomad_http):
    def respond(request):
        if request.method == "GET" and request.url.path.endswith("/datasets"):
            return httpx.Response(200, json={"pagination": {"total": 1}, "data": [DS]})
        return httpx.Response(200, json={"dataset_id": "DS1", "data": DS})

    nomad_http.respond = respond
    created = client.datasets.create(dataset_name="Si benchmark", entries=["E_relax"])
    assert isinstance(created, Dataset) and created.entries == ("E_relax",)
    assert json.loads(nomad_http.requests[0].read()) == {
        "dataset_name": "Si benchmark", "dataset_type": "owned", "entries": ["E_relax"]}
    assert [d.dataset_id for d in client.datasets.list(user_id="alice-id", prefix="Si")] == ["DS1"]
    assert client.datasets.get(created).dataset_name == "Si benchmark"
    client.datasets.assign_doi("DS1")
    assert nomad_http.requests[-1].url.path.endswith("/datasets/DS1/action/doi")
    client.datasets.delete(created)
    assert nomad_http.requests[-1].method == "DELETE"


def test_dataset_validation_and_errors(client, nomad_http):
    with pytest.raises(ValueError):
        client.datasets.create(dataset_name=" ")
    with pytest.raises(ValueError):
        client.datasets.create(dataset_name="x", dataset_type="public")
    with pytest.raises(ValueError, match="Unknown dataset listing options"):
        client.datasets.list(owner="me")
    nomad_http.respond = lambda r: httpx.Response(404)
    with pytest.raises(DatasetNotFoundError):
        client.datasets.get("DS9")
    nomad_http.respond = lambda r: httpx.Response(400, json={"detail": "has a DOI"})
    with pytest.raises(DatasetRequestError):
        client.datasets.delete("DS1")
    nomad_http.respond = lambda r: httpx.Response(500)
    with pytest.raises(DataWriteOutcomeUnknownError):
        client.datasets.assign_doi("DS1")


def test_metainfo_package_lookup(client, nomad_http):
    package = {"entry_id": "E_schema", "upload_id": "UP1", "snapshot_package_id": "b" * 40,
               "snapshot_section_id": SECTION, "snapshot_section_ids": [SECTION],
               "data": {"name": "Lab samples", "section_definitions": [{"name": "LabSample"}]}}
    nomad_http.respond = lambda r: httpx.Response(200, json=package)
    result = client.metainfo.get_package(SECTION)
    assert result.upload_id == "UP1" and result.data["section_definitions"][0]["name"] == "LabSample"
    with pytest.raises(ValueError, match="40-character"):
        client.metainfo.get_package("LabSample")
    nomad_http.respond = lambda r: httpx.Response(404)
    with pytest.raises(DefinitionNotFoundError):
        client.metainfo.get_package(SECTION)


def test_bundle_export_and_admin_import(client, nomad_http, tmp_path):
    bundle = tmp_path / "src.zip"
    with zipfile.ZipFile(bundle, "w") as archive:
        archive.writestr("bundle_info.json", "{}")
    nomad_http.respond = lambda r: httpx.Response(200, content=bundle.read_bytes())
    saved = client.uploads.download_bundle("UP1", destination=tmp_path / "UP1.bundle.zip",
                                           include_archive_files=False, include_schemas=True)
    assert zipfile.ZipFile(saved).namelist() == ["bundle_info.json"]
    assert dict(nomad_http.requests[0].url.params) == {"include_archive_files": "false", "include_schemas": "true"}

    nomad_http.respond = lambda r: (r.read(), httpx.Response(200, json={"upload_id": "UP2", "data": {
        "upload_id": "UP2", "process_status": "PENDING", "process_running": True}}))[1]
    imported = client.uploads.import_bundle(file=bundle, embargo_length=3)
    assert imported.upload_id == "UP2"
    request = nomad_http.requests[-1]
    assert request.url.path.endswith("/uploads/bundle") and dict(request.url.params) == {"embargo_length": "3"}

    nomad_http.respond = lambda r: httpx.Response(400)
    with pytest.raises(UploadRequestError):
        client.uploads.download_bundle("UP1", destination=tmp_path / "again.zip")
    assert not (tmp_path / "again.zip").exists()
