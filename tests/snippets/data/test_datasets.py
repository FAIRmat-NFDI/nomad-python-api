"""CI-tested examples for "Datasets"."""

import pytest

pytestmark = pytest.mark.snippet


def lines(capsys):
    return capsys.readouterr().out.splitlines()


def test_create(nomad_data, capsys):
    # --8<-- [start:datasets_create]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        dataset = client.datasets.create(dataset_name="Si PBE benchmark", entries=["E_relax"])
        print(dataset.dataset_id, dataset.dataset_name, dataset.entries)
    # --8<-- [end:datasets_create]
    assert lines(capsys) == ["DS1 Si PBE benchmark ('E_relax',)"]


def test_list_and_get(nomad_data, capsys):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as setup:
        setup.datasets.create(dataset_name="Si PBE benchmark", entries=["E_relax"])
    # --8<-- [start:datasets_list]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        for dataset in client.datasets.list(user_id="alice-id", prefix="Si"):
            print(dataset.dataset_id, dataset.dataset_name, dataset.doi)
        print(client.datasets.get("DS1").dataset_create_time.date())
    # --8<-- [end:datasets_list]
    assert lines(capsys) == ["DS1 Si PBE benchmark None", "2026-11-27"]


def test_add_entries(nomad_data, capsys):
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    with NomadClient(credential=BearerTokenCredential(os.environ["NOMAD_PAT"])) as setup:
        setup.datasets.create(dataset_name="Si PBE benchmark")
    # --8<-- [start:datasets_add_entries]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        client.entries.edit(metadata={"datasets": {"add": ["DS1"]}}, entries=["E_relax"])
        print(client.datasets.get("DS1").entries)
    # --8<-- [end:datasets_add_entries]
    assert lines(capsys) == ["('E_relax',)"]


def test_doi_and_delete(nomad_data, capsys):
    # --8<-- [start:datasets_doi]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        dataset = client.datasets.create(dataset_name="Si PBE benchmark", entries=["E_relax"])
        dataset = client.datasets.assign_doi(dataset)
        print("DOI:", dataset.doi)
    # --8<-- [end:datasets_doi]

    # --8<-- [start:datasets_delete]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.exceptions import DatasetRequestError
    from nomad_python_api.identity import BearerTokenCredential

    credential = BearerTokenCredential(os.environ["NOMAD_PAT"])
    with NomadClient(credential=credential) as client:
        draft = client.datasets.create(dataset_name="scratch selection")
        client.datasets.delete(draft)
        print("deleted:", draft.dataset_id)
        try:
            client.datasets.delete("DS1")                 # has a DOI
        except DatasetRequestError as error:
            print(error)
    # --8<-- [end:datasets_delete]
    out = lines(capsys)
    assert out[0] == "DOI: 10.17172/NOMAD/2026.11.27-1" and out[1] == "deleted: DS2"
    assert out[2].startswith("datasets.delete failed with HTTP 400.")
