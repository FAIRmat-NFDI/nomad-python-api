"""Runnable examples for docs/user/rest/index.md: ``client.rest`` over the generated NOMAD client."""

import json

import httpx
import pytest

pytestmark = pytest.mark.snippet

DATASET = {"dataset_id": "DS1", "dataset_name": "Si relaxations", "user_id": "owner-id",
           "dataset_type": "owned"}


@pytest.fixture(autouse=True)
def deployment(nomad_http, monkeypatch):
    monkeypatch.setenv("NOMAD_PAT", "rest-fixture")

    def respond(request):
        path = request.url.path.split("/api/v1", 1)[1]
        if path == "/datasets/DS1":
            return httpx.Response(200, json={"dataset_id": "DS1", "data": DATASET})
        if path == "/datasets" and request.method == "GET":
            return httpx.Response(200, json={"pagination": {"total": 1, "page_size": 1}, "data": [DATASET]})
        if path == "/datasets" and request.method == "POST":
            body = json.loads(request.content)
            if not isinstance(body.get("dataset_name"), str):
                return httpx.Response(422, json={"detail": [{"msg": "dataset_name must be a string"}]})
            return httpx.Response(200, json={"dataset_id": "DS2", "data": {**DATASET, **body, "dataset_id": "DS2"}})
        if path == "/entries/E1/raw":
            return httpx.Response(200, content=b"PK\x05\x06" + b"\0" * 18)
        return httpx.Response(404, json={"detail": "not found"})

    nomad_http.respond = respond


def test_rest_call():
    # --8<-- [start:rest_call]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        # GET /datasets/{dataset_id}: path parameters are positional, query parameters keywords.
        reply = client.rest.datasets.get_dataset("DS1")
        print(type(reply).__name__, reply.data.dataset_name)   # the generated DatasetResponse
        page = client.rest.datasets.get_datasets(dataset_type="owned", page_size=1)
        print(page.pagination.total, [d.dataset_id for d in page.data])
    # --8<-- [end:rest_call]
    assert type(reply).__name__ == "DatasetResponse" and reply.data.dataset_name == "Si relaxations"
    assert page.pagination.total == 1


def test_rest_discover():
    # --8<-- [start:rest_discover]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as client:
        print(client.rest.nomad_version)              # the NOMAD release the layer was generated from
        print(client.rest.group_names()[:5])          # ['apps', 'auth', 'datasets', 'entries', 'graph']
        for operation in client.rest.find("dataset"):
            print(operation)                          # <datasets.get_dataset: GET /datasets/{dataset_id}>
        print(client.rest.datasets.get_datasets.describe())   # parameters, scopes, and reply kind
    # --8<-- [end:rest_discover]
    described = client.rest.datasets.get_datasets.describe()
    assert "scopes:" in described and "query:" in described
    assert any(op.key == "datasets.get_dataset" for op in client.rest.find("dataset"))


def test_rest_body():
    # --8<-- [start:rest_body]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as client:
        from nomad_python_api.exceptions import HttpResponseError
        from nomad_python_api.rest.generated.models import DatasetCreate

        # A generated request model, or a mapping that is sent exactly as given.
        created = client.rest.datasets.post_datasets(body=DatasetCreate(dataset_name="Si relaxations, round 2"))
        print(created.dataset_id)
        try:
            client.rest.datasets.post_datasets(body={"dataset_name": 42})
        except HttpResponseError as error:
            print(error.status_code)                  # 422: NOMAD rejects the body
    # --8<-- [end:rest_body]
    assert created.dataset_id == "DS2"


def test_rest_download(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    # --8<-- [start:rest_download]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as client:
        # Binary replies stream to a sink and return the byte count; nothing is held in memory.
        with open("E1-raw.zip", "wb") as file:
            size = client.rest.entries.get_entry_raw("E1", sink=file.write, max_response_bytes=50_000_000)
        print(size, "bytes")
    # --8<-- [end:rest_download]
    assert size == 22 and (tmp_path / "E1-raw.zip").stat().st_size == 22


def test_rest_typed():
    # --8<-- [start:rest_typed]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential
    from nomad_python_api.rest.generated.api.datasets import get_dataset

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as client:
        # The generated function, statically typed, sent through the same pipeline.
        reply = get_dataset.sync("DS1", client=client.rest.http_client)
        print(reply.data.dataset_name if reply is not None else None)
    # --8<-- [end:rest_typed]
    assert reply is not None and type(reply).__name__ == "DatasetResponse"


def test_binary_downloads_respect_the_byte_cap():
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.exceptions import NomadError
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as client:
        with pytest.raises(NomadError):
            client.rest.entries.get_entry_raw("E1", sink=lambda chunk: None, max_response_bytes=10)
