# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The sign-in core: token sets, renewal before expiry, refresh, and signing in again."""

from __future__ import annotations

import pickle
import threading
import time
from collections.abc import Mapping
from typing import Any

import pytest
from fixtures import FakeNomad, fake_client

from nomad_python_api._core.route import Route
from nomad_python_api.auth import Credential
from nomad_python_api.auth._session import TokenSession, TokenSet
from nomad_python_api.errors import (
    AuthenticationError,
    InvalidResponseError,
    ReauthenticationRequiredError,
)

GET_DATASETS = Route(
    key='datasets.get_datasets',
    method='GET',
    path='/datasets/',
    scopes=frozenset({'datasets:read'}),
)


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


class Session(TokenSession):
    """A sign-in method of the tests: numbered tokens, a refresh that can be switched off."""

    operation = 'test sign-in'

    def __init__(self, clock: Clock, **options: Any) -> None:
        super().__init__(clock=clock, **options)
        self.lifetime: dict[str, Any] = {'expires_in': 300, 'refresh_expires_in': 1800}
        self.calls: list[str] = []
        self.refresh_refused = False
        self.can_refresh = True
        self.needs_user = False

    def _reply(self, kind: str) -> dict[str, Any]:
        self.calls.append(kind)
        number = len(self.calls)
        return {
            'access_token': f'access-{number}',
            'token_type': 'Bearer',
            'refresh_token': f'refresh-{number}',
            **self.lifetime,
        }

    def _sign_in(self) -> Mapping[str, Any]:
        if self.needs_user:
            raise ReauthenticationRequiredError(self.operation)
        return self._reply('sign-in')

    def _refresh(self, refresh_token: str) -> Mapping[str, Any] | None:
        if not self.can_refresh:
            return None
        if self.refresh_refused:
            raise AuthenticationError(self.operation, 400, error='invalid_grant')
        assert refresh_token == f'refresh-{len(self.calls)}'
        return self._reply('refresh')


@pytest.fixture
def clock() -> Clock:
    return Clock()


def test_signs_in_on_the_first_request_and_keeps_the_token(clock: Clock) -> None:
    session = Session(clock)
    assert session.access_token() == 'access-1'
    clock.now += 269  # 300 s lifetime, renewed 30 s before it ends
    assert session.access_token() == 'access-1'
    assert session.calls == ['sign-in']
    assert isinstance(session, Credential)


def test_renews_with_the_refresh_token_within_the_margin(clock: Clock) -> None:
    session = Session(clock)
    session.access_token()
    clock.now += 270
    assert session.access_token() == 'access-2'
    assert session.calls == ['sign-in', 'refresh']


def test_the_margin_is_at_most_half_the_lifetime(clock: Clock) -> None:
    session = Session(clock)
    session.lifetime = {'expires_in': 20}
    session.access_token()
    clock.now += 9
    session.access_token()
    clock.now += 1  # 10 s: half of the 20 s lifetime
    session.access_token()
    assert session.calls == ['sign-in', 'refresh']


def test_a_refused_refresh_signs_in_again(clock: Clock) -> None:
    session = Session(clock)
    session.access_token()
    session.refresh_refused = True
    clock.now += 300
    assert session.access_token() == 'access-2'
    assert session.calls == ['sign-in', 'sign-in']


def test_an_expired_refresh_token_signs_in_again(clock: Clock) -> None:
    session = Session(clock)
    session.access_token()
    clock.now += 1800
    session.access_token()
    assert session.calls == ['sign-in', 'sign-in']


def test_a_method_without_refresh_signs_in_again(clock: Clock) -> None:
    session = Session(clock)
    session.can_refresh = False
    session.access_token()
    clock.now += 300
    session.access_token()
    assert session.calls == ['sign-in', 'sign-in']


def test_when_signing_in_needs_the_user_it_says_so(clock: Clock) -> None:
    session = Session(clock)
    session.access_token()
    session.refresh_refused, session.needs_user = True, True
    clock.now += 300
    with pytest.raises(ReauthenticationRequiredError, match='sign in again'):
        session.access_token()


def test_a_token_without_a_lifetime_is_kept(clock: Clock) -> None:
    session = Session(clock)
    session.lifetime = {}
    session.access_token()
    clock.now += 10**6
    session.access_token()
    assert session.calls == ['sign-in']


def test_a_refresh_token_with_zero_lifetime_does_not_expire(clock: Clock) -> None:
    session = Session(clock)
    session.lifetime = {'expires_in': 300, 'refresh_expires_in': 0}
    session.access_token()
    clock.now += 10**6
    session.access_token()
    assert session.calls == ['sign-in', 'refresh']


def test_sign_out_forgets_the_tokens(clock: Clock) -> None:
    session = Session(clock)
    session.access_token()
    session.sign_out()
    assert session.access_token() == 'access-2'
    assert session.calls == ['sign-in', 'sign-in']


def test_two_threads_renew_only_once(clock: Clock) -> None:
    class Slow(Session):
        def _sign_in(self) -> Mapping[str, Any]:
            time.sleep(0.05)  # a slow identity service
            return super()._sign_in()

    session = Slow(clock)
    tokens: list[str] = []
    start = threading.Barrier(2)

    def work() -> None:
        start.wait()
        tokens.append(session.access_token())

    threads = [threading.Thread(target=work) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert tokens == ['access-1', 'access-1'] and session.calls == ['sign-in']


def test_the_session_signs_a_client_and_renews_between_requests(
    fake_nomad: FakeNomad, clock: Clock
) -> None:
    fake_nomad.route('GET', '/datasets/', {'data': []})
    session = Session(clock)
    client = fake_client(fake_nomad, credential=session)
    client.call(GET_DATASETS)
    clock.now += 300
    client.call(GET_DATASETS)
    assert [r.headers['Authorization'] for r in fake_nomad.requests] == [
        'Bearer access-1',
        'Bearer access-2',
    ]


@pytest.mark.parametrize(
    'reply',
    [
        {},
        {'access_token': ''},
        {'access_token': 'two words'},
        {'access_token': 'a', 'token_type': 'mac'},
        {'access_token': 'a', 'expires_in': 0},
        {'access_token': 'a', 'expires_in': -5},
        {'access_token': 'a', 'expires_in': '300'},
        {'access_token': 'a', 'expires_in': True},
        {'access_token': 'a', 'expires_in': float('inf')},
        {'access_token': 'a', 'expires_in': float('nan')},
        {'access_token': 'a', 'refresh_token': 5},
        {'access_token': 'a', 'refresh_expires_in': -1},
    ],
)
def test_invalid_token_replies_are_refused(reply: dict[str, Any]) -> None:
    with pytest.raises(InvalidResponseError) as caught:
        TokenSet.from_reply(reply, issued_at=0, margin=30, operation='sign-in')
    assert str(caught.value) == 'sign-in returned an invalid token reply.'
    assert caught.value.__context__ is None


def test_tokens_are_never_shown_or_pickled(clock: Clock) -> None:
    session = Session(clock)
    session.access_token()
    tokens = session._tokens
    assert tokens is not None
    assert 'access-1' not in repr(tokens) and 'refresh-1' not in repr(tokens)
    assert repr(session) == 'Session()'
    for value in (session, tokens):
        with pytest.raises(TypeError, match='pickled'):
            pickle.dumps(value)


def test_the_margin_is_checked() -> None:
    with pytest.raises(ValueError, match='refresh_margin'):
        TokenSession(refresh_margin=-1)
    with pytest.raises(NotImplementedError):
        TokenSession().access_token()
