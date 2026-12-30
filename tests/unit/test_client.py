# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""``NomadClient``: the deployment URL, the credential, and ``call()`` as the routes' caller."""

import io
import json
import pickle
from http import HTTPStatus

import httpx
import pytest
from fixtures import BASE_URL, FakeNomad, fake_client
from nomad.app.v1.routers.datasets import DatasetCreate, DatasetResponse

from nomad_python_api import NetworkTimeouts, NomadClient, Scope
from nomad_python_api._core.http import CENTRAL
from nomad_python_api._core.route import Route
from nomad_python_api.auth import AnonymousCredential
from nomad_python_api.errors import (
    ClientAuthenticationError,
    HttpResponseError,
    InvalidResponseError,
    NotSignedInError,
    PoolTimeoutError,
    ScopeNotAllowedError,
    TransportError,
    WriteOutcomeUnknownError,
)
from nomad_python_api.models import User

DATASET = {'dataset_id': 'DS1', 'dataset_name': 'Si', 'dataset_type': 'owned'}
GET_DATASET = Route(key="datasets.get_dataset", method="GET", path="/datasets/{dataset_id}",
                    scopes=frozenset({"datasets:read"}), response=lambda: DatasetResponse)  # fmt: skip
GET_DATASETS = Route(
    key='datasets.get_datasets',
    method='GET',
    path='/datasets/',
    scopes=frozenset({'datasets:read'}),
)
POST_DATASETS = Route(key="datasets.post_datasets", method="POST", path="/datasets/", body="json",
                      scopes=frozenset({"datasets:write"}), response=lambda: DatasetResponse)  # fmt: skip
RAW = Route(key="uploads.get_upload_raw_path", method="GET", path="/uploads/{upload_id}/raw/{path}",
            binary=True, file_path_params=frozenset({"path"}), scopes=frozenset({"uploads:read"}))  # fmt: skip
UPLOAD = Route(key="uploads.post_upload", method="POST", path="/uploads", body="multipart",
               scopes=frozenset({"uploads:write"}))  # fmt: skip
TOKEN = Route(
    key='auth.get_token', method='POST', path='/auth/token', body='form', scopes=None
)


# The deployment and the credential ------------------------------------------------------------


def test_url_comes_from_the_argument_then_nomad_url_then_central(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv('NOMAD_URL', raising=False)
    assert NomadClient().endpoint == CENTRAL
    monkeypatch.setenv('NOMAD_URL', 'https://oasis.example.org/nomad-oasis/api/v1/')
    assert NomadClient().endpoint == 'https://oasis.example.org/nomad-oasis/api/v1'
    assert NomadClient(BASE_URL).endpoint == BASE_URL
    monkeypatch.setenv('NOMAD_URL', 'http://insecure.example.org/api/v1')
    with pytest.raises(ValueError, match='HTTPS'):
        NomadClient()


def test_the_credential_is_sent_as_a_bearer_token_or_not_at_all(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route('GET', '/datasets/', {'data': []})
    fake_client(fake_nomad, credential='pat-or-jwt').call(GET_DATASETS)
    assert fake_nomad.last.headers['Authorization'] == 'Bearer pat-or-jwt'
    fake_client(fake_nomad, credential=None).call(GET_DATASETS)
    assert 'Authorization' not in fake_nomad.last.headers


@pytest.mark.parametrize(
    'token', ['', 'Bearer abc', 'two words', 'line\r\nbreak', 'nonascii-é']
)
def test_invalid_tokens_fail_before_any_request(token: str) -> None:
    with pytest.raises(ValueError, match='token'):
        NomadClient(BASE_URL, credential=token)


def test_the_token_is_never_shown_and_clients_cannot_be_pickled() -> None:
    with NomadClient(BASE_URL, credential='secret-token') as client:
        assert repr(
            client
        ) == f'NomadClient({BASE_URL!r})' and 'secret-token' not in repr(client)
        with pytest.raises(TypeError, match='pickled'):
            pickle.dumps(client)


# The signed-in account ------------------------------------------------------------------------

ME = {'user_id': 'U1', 'username': 'jdoe', 'name': 'Jane Doe'}


def test_me_returns_nomads_user_for_the_token(fake_nomad: FakeNomad) -> None:
    fake_nomad.route('GET', '/users/me', ME)
    me = fake_client(fake_nomad, credential='pat').me()
    assert isinstance(me, User) and me.username == 'jdoe'
    assert fake_nomad.last.method == 'GET'
    assert fake_nomad.last.headers['Authorization'] == 'Bearer pat'


@pytest.mark.parametrize('credential', [None, AnonymousCredential()])
def test_me_on_an_anonymous_client_sends_nothing(
    fake_nomad: FakeNomad, credential: AnonymousCredential | None
) -> None:
    with pytest.raises(NotSignedInError, match='credential=') as caught:
        fake_client(fake_nomad, credential=credential).me()
    assert caught.value.operation == 'users.read_users_me'
    assert not fake_nomad.requests


def test_me_reports_a_rejected_credential(fake_nomad: FakeNomad) -> None:
    class SignedOut:
        def access_token(self) -> str | None:
            return None  # a credential of its own, with no token at the moment

    fake_nomad.route(
        'GET', '/users/me', httpx.Response(401, json={'detail': 'Not authenticated'})
    )
    with pytest.raises(ClientAuthenticationError) as caught:
        fake_client(fake_nomad, credential=SignedOut()).me()
    assert caught.value.status_code == HTTPStatus.UNAUTHORIZED
    assert 'Authorization' not in fake_nomad.last.headers


def test_settings_are_checked_at_construction() -> None:
    scopes = {Scope.DATASETS_READ}
    client = NomadClient(BASE_URL, enforced_scopes=scopes)
    scopes.add(Scope.DATASETS_WRITE)
    assert client.enforced_scopes == frozenset({Scope.DATASETS_READ})
    with pytest.raises(TypeError, match='Scope members'):
        NomadClient(BASE_URL, enforced_scopes=['users:read'])  # ty: ignore[invalid-argument-type]
    with pytest.raises(TypeError, match='NetworkTimeouts'):
        NomadClient(BASE_URL, timeouts={})  # ty: ignore[invalid-argument-type]
    with (
        httpx.Client() as external,
        pytest.raises(ValueError, match='http_client supplies'),
    ):
        NomadClient(BASE_URL, http_client=external, timeouts=NetworkTimeouts())


# call(): the caller of every route --------------------------------------------------------------


def test_call_fills_the_path_and_returns_nomads_model(fake_nomad: FakeNomad) -> None:
    fake_nomad.route("GET", "/datasets/{dataset_id}", lambda request, dataset_id: {"dataset_id": dataset_id,
                                                                                   "data": DATASET})  # fmt: skip
    reply = fake_client(fake_nomad).call(GET_DATASET, path={'dataset_id': 'DS 1'})
    assert (
        reply.status_code == HTTPStatus.OK
        and reply.headers['content-type'] == 'application/json'
    )
    assert json.loads(reply.content)['dataset_id'] == 'DS 1'
    assert (
        isinstance(reply.parsed, DatasetResponse)
        and reply.parsed.data.dataset_name == 'Si'
    )
    assert fake_nomad.last.url.raw_path == b'/api/v1/datasets/DS%201'


def test_query_and_headers_skip_none_and_send_plain_values(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route('GET', '/datasets/', {'data': []})
    fake_client(fake_nomad).call(GET_DATASETS, query={"user_id": ["a", "b"], "page_size": 5, "prefix": None,
                                                     "order": Scope.DATASETS_READ, "exact": True},
                                 headers={"upload_token": "t", "skipped": None})  # fmt: skip
    params, headers = fake_nomad.last.url.params, fake_nomad.last.headers
    assert (
        params.get_list('user_id') == ['a', 'b']
        and params['page_size'] == '5'
        and 'prefix' not in params
    )
    assert params['order'] == 'datasets:read' and params['exact'] == 'true'
    assert headers['upload_token'] == 't' and 'skipped' not in headers


def test_json_bodies_from_nomad_models_or_mappings(fake_nomad: FakeNomad) -> None:
    fake_nomad.route('POST', '/datasets/', {'dataset_id': 'DS1', 'data': DATASET})
    client = fake_client(fake_nomad)
    client.call(POST_DATASETS, body=DatasetCreate(dataset_name='Si'))
    assert json.loads(fake_nomad.last.content) == {
        'dataset_name': 'Si'
    }  # only the fields that were set
    client.call(POST_DATASETS, body={'dataset_name': 'Si', 'plugin_field': 1})
    assert json.loads(fake_nomad.last.content) == {
        'dataset_name': 'Si',
        'plugin_field': 1,
    }
    with pytest.raises(TypeError, match='no request body'):
        client.call(GET_DATASET, path={'dataset_id': 'DS1'}, body={'x': 1})


def test_form_bodies_and_multipart_files(fake_nomad: FakeNomad) -> None:
    fake_nomad.route('POST', '/auth/token', {'access_token': 'a'})
    fake_nomad.route('POST', '/uploads', {'upload_id': 'U1'})
    client = fake_client(fake_nomad, credential=None)
    assert client.call(TOKEN, body={'username': 'u', 'password': 'p'}).parsed == {
        'access_token': 'a'
    }
    assert (
        fake_nomad.last.headers['Content-Type'] == 'application/x-www-form-urlencoded'
    )
    assert fake_nomad.last.read() == b'username=u&password=p'
    client.call(UPLOAD, files=[('file', ('a.txt', io.BytesIO(b'hello'), 'text/plain'))])
    request = fake_nomad.last
    assert (
        request.headers['Content-Type'].startswith('multipart/form-data')
        and b'hello' in request.read()
    )
    with pytest.raises(TypeError, match='no file upload'):
        client.call(GET_DATASETS, files=[])


def test_binary_routes_stream_to_a_sink(fake_nomad: FakeNomad) -> None:
    fake_nomad.route(
        'GET',
        '/uploads/{upload_id}/raw/{path:path}',
        httpx.Response(200, content=b'x' * 1000),
    )
    chunks: list[bytes] = []
    client = fake_client(fake_nomad)
    reply = client.call(
        RAW, path={'upload_id': 'U1', 'path': 'a b/c.txt'}, sink=chunks.append
    )
    assert (
        reply.parsed == 1000
        and reply.content == b''
        and reply.status_code == HTTPStatus.OK
    )
    assert (
        fake_nomad.last.url.raw_path == b'/api/v1/uploads/U1/raw/a%20b/c.txt'
        and len(b''.join(chunks)) == 1000
    )
    with pytest.raises(TypeError, match='sink'):
        client.call(RAW, path={'upload_id': 'U1', 'path': 'a'})


def test_enforced_scopes_refuse_routes_outside_the_policy_or_without_scopes(
    fake_nomad: FakeNomad,
) -> None:
    client = fake_client(fake_nomad, enforced_scopes=[Scope.DATASETS_READ])
    with pytest.raises(ScopeNotAllowedError, match='datasets:write'):
        client.call(POST_DATASETS, body={'dataset_name': 'Si'})
    with pytest.raises(ScopeNotAllowedError, match='declares no scope'):
        client.call(TOKEN, body={'username': 'u', 'password': 'p'})
    assert fake_nomad.requests == []


def test_reads_fail_plainly_and_writes_report_an_unknown_outcome(
    fake_nomad: FakeNomad,
) -> None:
    client = fake_client(fake_nomad)

    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError('down', request=request)

    fake_nomad.respond = down
    with pytest.raises(TransportError):
        client.call(GET_DATASET, path={'dataset_id': 'DS1'})
    with pytest.raises(WriteOutcomeUnknownError) as unknown:
        client.call(POST_DATASETS, body={'dataset_name': 'Si'})
    assert unknown.value.__context__ is None
    fake_nomad.respond = lambda request: httpx.Response(502)
    with pytest.raises(WriteOutcomeUnknownError) as status:
        client.call(POST_DATASETS, body={'dataset_name': 'Si'})
    assert status.value.status_code == 502
    fake_nomad.respond = lambda request: httpx.Response(
        200, json={'dataset_id': ['not', 'an', 'id']}
    )
    with pytest.raises(InvalidResponseError):
        client.call(GET_DATASET, path={'dataset_id': 'DS1'})
    with pytest.raises(WriteOutcomeUnknownError):
        client.call(POST_DATASETS, body={'dataset_name': 'Si'})
    fake_nomad.respond = lambda request: httpx.Response(409)
    with pytest.raises(HttpResponseError) as conflict:
        client.call(POST_DATASETS, body={'dataset_name': 'Si'})
    assert (
        type(conflict.value) is HttpResponseError and conflict.value.status_code == 409
    )


def test_a_pool_timeout_is_never_an_unknown_outcome(
    fake_nomad: FakeNomad, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = fake_client(fake_nomad)

    def full(*args: object, **kwargs: object) -> object:
        raise PoolTimeoutError(
            'datasets.post_datasets timed out waiting for a connection before sending.'
        )

    monkeypatch.setattr(client._pipeline, 'send_detailed', full)
    with pytest.raises(PoolTimeoutError):
        client.call(POST_DATASETS, body={'dataset_name': 'Si'})


def test_multipart_routes_send_form_fields_with_the_files(
    fake_nomad: FakeNomad,
) -> None:
    fake_nomad.route('POST', '/uploads', {'upload_id': 'U1'})
    fake_client(fake_nomad).call(UPLOAD, body={"purpose": "input", "skipped": None},
                                 files=[("file", ("a.txt", io.BytesIO(b"hello"), "text/plain"))])  # fmt: skip
    content = fake_nomad.last.read()
    assert (
        b'name="purpose"' in content
        and b'input' in content
        and b'skipped' not in content
    )
