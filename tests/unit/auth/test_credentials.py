# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Credentials: token and anonymous credentials, and ``credential=`` on the client."""

import pickle

import pytest
from fixtures import BASE_URL, FakeNomad, fake_client

from nomad_python_api import NomadClient
from nomad_python_api._core.route import Route
from nomad_python_api.auth import AnonymousCredential, Credential, TokenCredential

GET_DATASETS = Route(
    key='datasets.get_datasets',
    method='GET',
    path='/datasets/',
    scopes=frozenset({'datasets:read'}),
)


class Rotating:
    """A credential of the caller's own: a new token for every request."""

    def __init__(self) -> None:
        self.calls = 0

    def access_token(self) -> str | None:
        self.calls += 1
        return f'token-{self.calls}'


def _datasets(fake_nomad: FakeNomad) -> None:
    fake_nomad.route('GET', '/datasets/', {'data': []})


def test_a_token_credential_sends_its_token(fake_nomad: FakeNomad) -> None:
    _datasets(fake_nomad)
    fake_client(fake_nomad, credential=TokenCredential('pat')).call(GET_DATASETS)
    assert fake_nomad.last.headers['Authorization'] == 'Bearer pat'


def test_a_string_is_the_same_as_a_token_credential(fake_nomad: FakeNomad) -> None:
    _datasets(fake_nomad)
    fake_client(fake_nomad, credential='pat').call(GET_DATASETS)
    assert fake_nomad.last.headers['Authorization'] == 'Bearer pat'


@pytest.mark.parametrize('credential', [None, AnonymousCredential()])
def test_anonymous_requests_carry_no_authorization(
    fake_nomad: FakeNomad, credential: AnonymousCredential | None
) -> None:
    _datasets(fake_nomad)
    fake_client(fake_nomad, credential=credential).call(GET_DATASETS)
    assert 'Authorization' not in fake_nomad.last.headers


def test_the_token_is_asked_for_on_every_request(fake_nomad: FakeNomad) -> None:
    _datasets(fake_nomad)
    rotating = Rotating()
    client = fake_client(fake_nomad, credential=rotating)
    client.call(GET_DATASETS)
    client.call(GET_DATASETS)
    assert [r.headers['Authorization'] for r in fake_nomad.requests] == [
        'Bearer token-1',
        'Bearer token-2',
    ]
    assert isinstance(rotating, Credential)


@pytest.mark.parametrize(
    'token', ['', 'Bearer abc', 'two words', 'line\r\nbreak', 'nonascii-é']
)
def test_invalid_tokens_are_refused(token: str) -> None:
    with pytest.raises(ValueError, match='token'):
        TokenCredential(token)


def test_a_token_credential_needs_a_token() -> None:
    with pytest.raises(ValueError, match='AnonymousCredential'):
        TokenCredential(None)  # ty: ignore[invalid-argument-type]


def test_an_invalid_token_from_a_credential_is_never_sent(
    fake_nomad: FakeNomad,
) -> None:
    class Broken:
        def access_token(self) -> str | None:
            return 'two words'

    _datasets(fake_nomad)
    with pytest.raises(ValueError, match='token'):
        fake_client(fake_nomad, credential=Broken()).call(GET_DATASETS)
    assert not fake_nomad.requests


@pytest.mark.parametrize('credential', [42, b'pat', object()])
def test_other_values_are_refused_before_any_request(credential: object) -> None:
    with pytest.raises(TypeError, match='credential'):
        NomadClient(BASE_URL, credential=credential)  # ty: ignore[invalid-argument-type]


def test_a_token_is_never_shown_and_cannot_be_pickled() -> None:
    credential = TokenCredential('secret-token')
    assert repr(credential) == 'TokenCredential(token=<hidden>)'
    assert 'secret-token' not in repr(NomadClient(BASE_URL, credential=credential))
    with pytest.raises(TypeError, match='pickled'):
        pickle.dumps(credential)


def test_an_anonymous_credential_holds_no_secret() -> None:
    credential = pickle.loads(pickle.dumps(AnonymousCredential()))
    assert repr(credential) == 'AnonymousCredential()'
    assert credential.access_token() is None
