# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The fake NOMAD deployment that offline tests rely on."""

import httpx
import pytest
from fixtures import FakeNomad, nomad_info


def test_routes_match_path_templates_and_record_requests(fake_nomad: FakeNomad) -> None:
    @fake_nomad.route('GET', '/datasets/{dataset_id}')
    def dataset(request: httpx.Request, dataset_id: str) -> dict[str, str]:
        return {'dataset_id': dataset_id}

    with httpx.Client(transport=fake_nomad.transport) as http:
        assert http.get(fake_nomad.url('/datasets/DS1')).json() == {'dataset_id': 'DS1'}
        assert (
            http.get(fake_nomad.url('/datasets/DS1/')).status_code == 200
        )  # trailing slash
    assert fake_nomad.last.url.path == '/api/v1/datasets/DS1/'
    assert len(fake_nomad.requests) == 2


def test_fixed_replies_methods_and_unknown_routes(fake_nomad: FakeNomad) -> None:
    fake_nomad.route(
        'POST', '/datasets', httpx.Response(201, json={'dataset_id': 'DS2'})
    )
    fake_nomad.route('GET', '/info', nomad_info(version='2.1.0'))
    with httpx.Client(transport=fake_nomad.transport) as http:
        assert http.post(fake_nomad.url('/datasets')).status_code == 201
        assert http.get(fake_nomad.url('/info')).json()['version'] == '2.1.0'
        assert (
            http.get(fake_nomad.url('/datasets')).status_code == 404
        )  # GET not registered
        fake_nomad.respond = lambda request: httpx.Response(503)
        assert http.get(fake_nomad.url('/anything')).status_code == 503


def test_last_fails_clearly_without_requests() -> None:
    with pytest.raises(AssertionError, match='no request'):
        _ = FakeNomad().last


def test_path_converter_matches_the_rest_of_the_path(fake_nomad: FakeNomad) -> None:
    fake_nomad.route(
        'GET',
        '/uploads/{upload_id}/raw/{path:path}',
        lambda request, upload_id, path: {'path': path},
    )
    with httpx.Client(transport=fake_nomad.transport) as http:
        assert http.get(fake_nomad.url('/uploads/U1/raw/a/b.txt')).json() == {
            'path': 'a/b.txt'
        }
