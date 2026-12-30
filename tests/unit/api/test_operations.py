# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The generated operations: one per NOMAD route, each sent through ``NomadClient``."""

from __future__ import annotations

import importlib
import importlib.metadata
import io
import pkgutil
import subprocess
import sys
from collections.abc import Iterator
from http import HTTPStatus
from types import ModuleType
from urllib.parse import parse_qs

import httpx
import pytest
from fastapi.routing import APIRoute
from fixtures import FakeNomad, fake_client
from nomad.app.v1.main import app

from nomad_python_api import api, models
from nomad_python_api._core.route import Route
from nomad_python_api.api.actions import action_asset_upload
from nomad_python_api.api.auth import get_token, revoke_pat_endpoint
from nomad_python_api.api.datasets import get_dataset, get_datasets, post_datasets
from nomad_python_api.api.entries import get_entry_raw_file, post_entries_metadata_query
from nomad_python_api.api.users import read_users_me
from nomad_python_api.models import (
    ActionAssetPurpose,
    ActionAssetUploadResult,
    DatasetCreate,
    DatasetResponse,
    DatasetsResponse,
    Direction,
    OIDCToken,
    User,
)

DATASET = {'dataset_id': 'DS1', 'dataset_name': 'Si', 'dataset_type': 'owned'}


def one_dataset(request: httpx.Request, dataset_id: str) -> dict[str, object]:
    return {'dataset_id': dataset_id, 'data': DATASET}


def _operations() -> Iterator[ModuleType]:
    for group in api.GROUPS:
        package = importlib.import_module(f'nomad_python_api.api.{group}')
        for info in pkgutil.iter_modules(package.__path__):
            yield importlib.import_module(f'{package.__name__}.{info.name}')


def test_every_nomad_route_has_exactly_one_operation() -> None:
    nomad = [
        (method, route.path_format)
        for route in app.routes
        if isinstance(route, APIRoute) and route.include_in_schema
        for method in route.methods - {'HEAD', 'OPTIONS'}
    ]
    operations = list(_operations())
    assert sorted((m.ROUTE.method, m.ROUTE.path) for m in operations) == sorted(nomad)
    for module in operations:
        group, name = module.__name__.split('.')[-2:]
        assert isinstance(module.ROUTE, Route) and module.ROUTE.key == f'{group}.{name}'
        assert callable(module.sync) and callable(module.sync_detailed)


def test_the_generated_files_name_the_installed_nomad_version() -> None:
    assert api.NOMAD_VERSION == importlib.metadata.version('nomad-lab')


def test_route_records_carry_what_nomad_declares() -> None:
    assert (
        get_dataset.ROUTE.scopes == frozenset({'datasets:read'})
        and not get_dataset.ROUTE.login
    )
    assert post_datasets.ROUTE.body == 'json' and post_datasets.ROUTE.login
    assert get_token.ROUTE.body == 'form' and get_token.ROUTE.scopes is None
    assert (
        get_entry_raw_file.ROUTE.binary
        and get_entry_raw_file.ROUTE.file_path_params == frozenset({'path'})
    )
    assert (
        post_entries_metadata_query.ROUTE.retryable
        and not post_entries_metadata_query.ROUTE.is_write
    )


def test_sync_returns_nomads_model_and_sync_detailed_the_whole_reply(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route('GET', '/datasets/{dataset_id}', one_dataset)
    with fake_client(fake_nomad) as client:
        assert isinstance(get_dataset.sync('DS1', client=client), DatasetResponse)
        reply = get_dataset.sync_detailed('DS1', client=client)
    assert (
        reply.status_code == HTTPStatus.OK
        and reply.headers['content-type'] == 'application/json'
    )
    assert (
        isinstance(reply.parsed, DatasetResponse) and reply.parsed.dataset_id == 'DS1'
    )
    assert fake_nomad.last.url.path == '/api/v1/datasets/DS1'


def test_query_parameters_send_enum_values_and_leave_out_none(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route('GET', '/datasets', {'data': [DATASET]})
    with fake_client(fake_nomad) as client:
        reply = get_datasets.sync(
            client=client, dataset_name='Si', order=Direction.desc, user_id=['u1', 'u2']
        )
    assert (
        isinstance(reply, DatasetsResponse)
        and reply.data is not None
        and len(reply.data) == 1
    )
    sent = parse_qs(fake_nomad.last.url.query.decode())
    assert sent == {'dataset_name': ['Si'], 'order': ['desc'], 'user_id': ['u1', 'u2']}


def test_a_json_body_is_nomads_model_with_only_the_fields_set(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route('POST', '/datasets', {'dataset_id': 'DS1', 'data': DATASET})
    with fake_client(fake_nomad) as client:
        post_datasets.sync(client=client, body=DatasetCreate(dataset_name='Si'))
    assert fake_nomad.last.read() == b'{"dataset_name":"Si"}'


def test_form_fields_are_sent_url_encoded(fake_nomad: FakeNomad) -> None:
    fake_nomad.route(
        'POST', '/auth/token', {'access_token': 'jwt', 'token_type': 'Bearer'}
    )
    with fake_client(fake_nomad, credential=None) as client:
        token = get_token.sync(
            client=client, grant_type='password', username='u', password='p w'
        )
    assert isinstance(token, OIDCToken) and token.access_token == 'jwt'
    assert (
        fake_nomad.last.headers['content-type'] == 'application/x-www-form-urlencoded'
    )
    sent = parse_qs(fake_nomad.last.read().decode())
    assert sent == {'grant_type': ['password'], 'username': ['u'], 'password': ['p w']}


def test_multipart_uploads_send_the_files_and_form_fields(
    fake_nomad: FakeNomad,
) -> None:
    reply = {
        'nomad_type': 'action_asset_ref',
        'filename': 'a.txt',
        'purpose': 'action_start',
    }
    fake_nomad.route('POST', '/actions/assets/upload', reply)
    with fake_client(fake_nomad) as client:
        result = action_asset_upload.sync(client=client, files=[("file", ("a.txt", io.BytesIO(b"hi"), "text/plain"))],
                                          purpose=ActionAssetPurpose.ACTION_START)  # fmt: skip
    assert isinstance(result, ActionAssetUploadResult) and result.filename == 'a.txt'
    request = fake_nomad.last
    body = request.read()
    assert (
        request.headers['content-type'].startswith('multipart/form-data')
        and b'hi' in body
    )
    assert b'name="purpose"' in body and b'action_start' in body


def test_a_binary_reply_streams_to_the_sink_and_returns_its_size(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route(
        'GET',
        '/entries/{entry_id}/raw/{path:path}',
        httpx.Response(200, content=b'abc'),
    )
    chunks: list[bytes] = []
    with fake_client(fake_nomad) as client:
        size = get_entry_raw_file.sync(
            'E1', 'dir/a.txt', client=client, offset=1, sink=chunks.append
        )
    assert size == 3 and b''.join(chunks) == b'abc'
    assert (
        fake_nomad.last.url.path == '/api/v1/entries/E1/raw/dir/a.txt'
        and fake_nomad.last.url.query == b'offset=1'
    )


def test_no_content_replies_return_none(fake_nomad: FakeNomad) -> None:
    fake_nomad.route('DELETE', '/auth/pats/{pat_id}', httpx.Response(204))
    with fake_client(fake_nomad) as client:
        revoke_pat_endpoint.sync('P1', client=client)  # typed -> None
        reply = revoke_pat_endpoint.sync_detailed('P1', client=client)
    assert (
        reply.status_code == HTTPStatus.NO_CONTENT
        and reply.parsed is None
        and fake_nomad.last.method == 'DELETE'
    )


def test_models_nomad_builds_at_runtime_are_nomads_own_class(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route('GET', '/users/me', {'user_id': 'U1', 'username': 'ada'})
    with fake_client(fake_nomad) as client:
        me = read_users_me.sync(
            client=client
        )  # typed Any: NOMAD builds User at runtime
    assert isinstance(me, User) and me.user_id == 'U1' and me.username == 'ada'
    assert type(me).__module__.startswith('nomad.')


def test_models_are_nomads_classes_loaded_on_first_use() -> None:
    assert DatasetResponse.__module__ == 'nomad.app.v1.routers.datasets'
    assert 'DatasetResponse' in dir(models) and set(models.__all__) <= set(dir(models))
    with pytest.raises(AttributeError, match='NoSuchModel'):
        models.NoSuchModel  # noqa: B018


def test_importing_operations_and_models_stays_light() -> None:
    # NOMAD's API modules load when a reply is first read, not when an operation or models/ is imported.
    code = (
        'import sys; from nomad_python_api.api.datasets import get_dataset; import nomad_python_api.models; '
        "print('nomad.app' in sys.modules, 'fastapi' in sys.modules)"
    )
    loaded = subprocess.run(
        [sys.executable, '-c', code], capture_output=True, text=True, check=True
    ).stdout
    assert loaded.split() == ['False', 'False']
