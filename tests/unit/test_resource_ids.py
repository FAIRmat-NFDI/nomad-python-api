import pytest

from nomad_python_api import NomadClient
from nomad_python_api._core.values import resource_id
from nomad_python_api.datasets import Dataset
from nomad_python_api.entries._operations import entry_id
from nomad_python_api.identity import BearerTokenCredential
from nomad_python_api.uploads import Upload
from nomad_python_api.uploads._operations import upload_id


@pytest.fixture
def data(nomad_http):
    with NomadClient(credential=BearerTokenCredential("token")) as client:
        yield client.data


def test_upload_forms(data):
    forms = ["UP1", Upload(upload_id="UP1"), data.project("UP1"), "nomad:/uploads/UP1", "/uploads/UP1",
             {"upload_id": "UP1"}]
    assert {upload_id(form) for form in forms} == {"UP1"}


def test_entry_forms(data):
    forms = ["E1", data.entry("E1"), "nomad:/uploads/UP1/archive/E1", "/uploads/UP1/archive/E1",
             {"entry_id": "E1"}]
    assert {entry_id(form) for form in forms} == {"E1"}


def test_dataset_forms():
    assert resource_id(Dataset(dataset_id="DS1"), "dataset_id") == resource_id({"dataset_id": "DS1"}, "dataset_id")


@pytest.mark.parametrize("form, message", [
    ("nomad:/uploads/UP1/archive/E1", "names an entry"),
    ("nomad:/uploads/UP1/archive/E1#/run/0", "points inside an archive"),
    ("../UP1", "Supply an upload ID"),
    ({"entry_id": "E1"}, "Supply an upload ID"),
    (42, "Supply an upload ID"),
    ("nomad:/elsewhere", "not a NOMAD reference"),
])
def test_upload_rejections(form, message):
    with pytest.raises(ValueError, match=message):
        upload_id(form)


def test_entry_and_dataset_rejections():
    with pytest.raises(ValueError, match="names a project"):
        entry_id("nomad:/uploads/UP1")
    with pytest.raises(ValueError, match="no nomad: reference"):
        resource_id("nomad:/uploads/UP1", "dataset_id")
