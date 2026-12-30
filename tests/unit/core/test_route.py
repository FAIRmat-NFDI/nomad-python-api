# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""``Route``: a NOMAD route's record, and reading its reply with NOMAD's model."""

import pytest
from nomad.app.v1.routers.datasets import Dataset, DatasetResponse

from nomad_python_api._core.route import Route
from nomad_python_api.errors import InvalidResponseError

DATASET = {'dataset_id': 'DS1', 'dataset_name': 'Si', 'dataset_type': 'owned'}


def test_parse_reads_the_reply_as_nomads_model() -> None:
    route = Route(key="datasets.get_dataset", method="GET", path="/datasets/{dataset_id}",
                  response=lambda: DatasetResponse)  # fmt: skip
    reply = route.parse({'dataset_id': 'DS1', 'data': DATASET, 'unknown': 1})
    assert isinstance(reply, DatasetResponse) and isinstance(reply.data, Dataset)
    assert reply.data.dataset_name == 'Si'


def test_parse_handles_generic_replies_and_routes_without_a_model() -> None:
    listing = Route(
        key='x.list', method='GET', path='/x', response=lambda: list[Dataset]
    )
    assert [d.dataset_id for d in listing.parse([DATASET, DATASET])] == ['DS1', 'DS1']
    assert Route(key='x.raw', method='GET', path='/x').parse({'any': 'json'}) == {
        'any': 'json'
    }


def test_a_mismatching_reply_is_an_invalid_response_without_the_payload() -> None:
    route = Route(
        key='datasets.get_dataset',
        method='GET',
        path='/d',
        response=lambda: DatasetResponse,
    )
    with pytest.raises(
        InvalidResponseError, match="does not match NOMAD's model"
    ) as caught:
        route.parse({'dataset_id': ['secret-value']})
    assert 'secret-value' not in str(caught.value) and caught.value.__context__ is None


def test_writes_are_everything_but_gets_and_read_only_posts() -> None:
    assert not Route(key='a', method='GET', path='/a').is_write
    assert Route(key='b', method='POST', path='/b').is_write
    assert not Route(key='c', method='POST', path='/c', retryable=True).is_write
