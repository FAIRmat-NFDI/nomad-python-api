# mypy: disable-error-code="attr-defined"
# NOMAD's models mark most fields optional, and build some at runtime (Dataset), so a type checker
# flags reads that are fine on real replies; the examples read them the way a reader would.
"""How-to: create a dataset from search results, and find your datasets."""

from __future__ import annotations

import json

import pytest
from fakes import FakeNomad
from fakes.samples import DATASET, dataset


def test_create_a_dataset_and_list_yours(central: FakeNomad, capsys: pytest.CaptureFixture[str]) -> None:
    central.route("POST", "/datasets", dataset)
    central.route("GET", "/datasets", {"pagination": {"total": 1, "page_size": 10}, "data": [DATASET]})
    # --8<-- [start:create]
    import os

    from nomad_python_api import NomadClient
    from nomad_python_api.api.datasets import post_datasets
    from nomad_python_api.models import DatasetCreate

    with NomadClient(credential=os.environ["NOMAD_PAT"]) as client:
        created = post_datasets.sync(
            client=client,
            body=DatasetCreate(
                dataset_name="SiO2 polymorphs",
                query={"results.material.chemical_formula_reduced": "O2Si"},  # every matching entry of yours
            ),
        )
        print(created.dataset_id)
    # --8<-- [end:create]
    sent = json.loads(central.last.content)
    assert sent == {"dataset_name": "SiO2 polymorphs", "query": {"results.material.chemical_formula_reduced": "O2Si"}}

    # --8<-- [start:list]
    from nomad_python_api.api.datasets import get_datasets

    with NomadClient(credential=os.environ["NOMAD_PAT"]) as client:
        mine = get_datasets.sync(client=client, dataset_name="SiO2 polymorphs")
        for found in mine.data:
            print(found.dataset_id, found.dataset_name, found.doi)
    # --8<-- [end:list]
    assert central.last.url.params["dataset_name"] == "SiO2 polymorphs"
    assert capsys.readouterr().out.splitlines() == [
        DATASET["dataset_id"],
        f"{DATASET['dataset_id']} SiO2 polymorphs None",
    ]
