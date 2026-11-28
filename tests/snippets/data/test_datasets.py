"""CI-tested examples for "Datasets".

The page shows the setup once (``datasets_setup``); the other examples run with the
``client`` it creates. Tabs show equivalent forms of the same call.
"""

import pytest

from nomad_python_api.data import F, Project

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def client(nomad_data, capsys):
    # --8<-- [start:datasets_setup]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.data import F, Project
    from nomad_python_api.identity import BearerTokenCredential

    client = NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"]))
    # --8<-- [end:datasets_setup]
    with client:
        yield client
    capsys.readouterr()


@pytest.fixture
def benchmark(client):
    return client.datasets.create(dataset_name="Si PBE benchmark", entries=["E_relax"])


# ── create ─────────────────────────────────────────────────────────────────────
def test_create(client, capsys):
    # --8<-- [start:datasets_create]
    dataset = client.datasets.create(dataset_name="Si PBE benchmark", entries=["E_relax"])
    print(dataset.dataset_id, dataset.dataset_name, dataset.entries)
    # --8<-- [end:datasets_create]
    assert lines(capsys) == ["DS1 Si PBE benchmark ('E_relax',)"]


def test_create_objects(client, capsys):
    # --8<-- [start:datasets_create_objects]
    entries = list(Project("UP1", client=client).entries)          # Entry objects
    dataset = client.datasets.create(dataset_name="Si PBE benchmark", entries=entries)
    print(dataset.dataset_id, dataset.entries)
    # --8<-- [end:datasets_create_objects]
    assert lines(capsys) == ["DS1 ('E_relax',)"]


def test_create_query(client, capsys):
    # --8<-- [start:datasets_create_query]
    dataset = client.datasets.create(dataset_name="Si PBE benchmark", query=F.upload_id == "UP1")
    print(dataset.dataset_id, dataset.entries)
    # --8<-- [end:datasets_create_query]
    assert lines(capsys) == ["DS1 ('E_relax',)"]


def test_create_empty(client, capsys):
    # --8<-- [start:datasets_create_empty]
    dataset = client.datasets.create(dataset_name="Si PBE benchmark")     # fill it later
    print(dataset.dataset_id, dataset.entries)
    # --8<-- [end:datasets_create_empty]
    assert lines(capsys) == ["DS1 ()"]


# ── list and look up ───────────────────────────────────────────────────────────
def test_list(client, benchmark, capsys):
    # --8<-- [start:datasets_list]
    for dataset in client.datasets.list(user_id="alice-id", prefix="Si"):
        print(dataset.dataset_id, dataset.dataset_name, dataset.doi)
    # --8<-- [end:datasets_list]
    assert lines(capsys) == ["DS1 Si PBE benchmark None"]


def test_list_by_name(client, benchmark, capsys):
    # --8<-- [start:datasets_list_by_name]
    found = list(client.datasets.list(dataset_name="Si PBE benchmark"))
    print([dataset.dataset_id for dataset in found])
    # --8<-- [end:datasets_list_by_name]
    assert lines(capsys) == ["['DS1']"]


def test_get(client, benchmark, capsys):
    # --8<-- [start:datasets_get]
    dataset = client.datasets.get(dataset="DS1")
    print(dataset.dataset_name, dataset.dataset_create_time.date())
    # --8<-- [end:datasets_get]
    assert lines(capsys) == ["Si PBE benchmark 2026-11-27"]


def test_get_record(client, benchmark, capsys):
    # --8<-- [start:datasets_get_record]
    created = client.datasets.create(dataset_name="Si PBE convergence")
    dataset = client.datasets.get(dataset=created)            # read the current state again
    print(dataset.dataset_id, dataset.dataset_name)
    # --8<-- [end:datasets_get_record]
    assert lines(capsys) == ["DS2 Si PBE convergence"]


# ── membership ─────────────────────────────────────────────────────────────────
def test_add_entries(client, capsys):
    client.datasets.create(dataset_name="Si PBE benchmark")
    # --8<-- [start:datasets_add_entries_rest_json]
    client.entries.edit(metadata={"datasets": {"add": ["DS1"]}}, entries=["E_relax"])
    print(client.datasets.get(dataset="DS1").entries)
    # --8<-- [end:datasets_add_entries_rest_json]
    assert lines(capsys) == ["('E_relax',)"]


def test_add_entries_query(client, capsys):
    client.datasets.create(dataset_name="Si PBE benchmark")
    # --8<-- [start:datasets_add_entries_query_rest_json]
    client.entries.edit(metadata={"datasets": {"add": ["DS1"]}}, owner="user", query=F.upload_id == "UP1")
    print(client.datasets.get(dataset="DS1").entries)
    # --8<-- [end:datasets_add_entries_query_rest_json]
    assert lines(capsys) == ["('E_relax',)"]


def test_remove_entries(client, benchmark, nomad_data, capsys):
    nomad_data.entries["E_relax"]["datasets"] = ["DS1"]
    # --8<-- [start:datasets_remove_entries_rest_json]
    client.entries.edit(metadata={"datasets": {"remove": ["DS1"]}}, entries=["E_relax"])
    print(client.datasets.get(dataset="DS1").entries)
    # --8<-- [end:datasets_remove_entries_rest_json]
    assert lines(capsys) == ["()"]


# ── DOI and delete ─────────────────────────────────────────────────────────────
def test_doi(client, benchmark, capsys):
    # --8<-- [start:datasets_doi]
    dataset = client.datasets.assign_doi(dataset="DS1")
    print("DOI:", dataset.doi)
    # --8<-- [end:datasets_doi]
    assert lines(capsys) == ["DOI: 10.17172/NOMAD/2026.11.27-1"]


def test_doi_record(client, capsys):
    # --8<-- [start:datasets_doi_record]
    dataset = client.datasets.create(dataset_name="Si PBE benchmark", entries=["E_relax"])
    dataset = client.datasets.assign_doi(dataset=dataset)
    print("DOI:", dataset.doi)
    # --8<-- [end:datasets_doi_record]
    assert lines(capsys) == ["DOI: 10.17172/NOMAD/2026.11.27-1"]


def test_delete(client, capsys):
    # --8<-- [start:datasets_delete]
    draft = client.datasets.create(dataset_name="scratch selection")
    client.datasets.delete(dataset=draft)
    print("deleted:", draft.dataset_id)
    # --8<-- [end:datasets_delete]
    assert lines(capsys) == ["deleted: DS1"]


def test_delete_id(client, capsys):
    client.datasets.create(dataset_name="scratch selection")
    # --8<-- [start:datasets_delete_id]
    deleted = client.datasets.delete(dataset="DS1")
    print("deleted:", deleted.dataset_id)
    # --8<-- [end:datasets_delete_id]
    assert lines(capsys) == ["deleted: DS1"]


def test_delete_with_doi(client, benchmark, capsys):
    client.datasets.assign_doi(dataset="DS1")
    # --8<-- [start:datasets_delete_doi]
    from nomad_python_api.exceptions import DatasetRequestError

    try:
        client.datasets.delete(dataset="DS1")                 # has a DOI
    except DatasetRequestError as error:
        print(error)
    # --8<-- [end:datasets_delete_doi]
    assert lines(capsys)[0].startswith("datasets.delete failed with HTTP 400.")
