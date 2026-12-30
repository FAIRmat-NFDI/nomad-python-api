# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Calls to an identity service: HTTPS only, small JSON replies, redacted errors."""

from __future__ import annotations

from collections.abc import Callable

import httpx
import pytest

from nomad_python_api._core.identity import (
    MAX_IDENTITY_BYTES,
    IdentityClient,
    check_identity_url,
)
from nomad_python_api.errors import (
    AuthenticationError,
    HttpResponseError,
    InvalidResponseError,
    RateLimitError,
    TransportError,
)

TOKEN_URL = 'https://id.example.org/realms/nomad/protocol/openid-connect/token'
SECRET = 'pa55word'


def identity(
    answer: Callable[[httpx.Request], httpx.Response],
) -> tuple[IdentityClient, list[httpx.Request]]:
    sent: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return answer(request)

    return IdentityClient(transport=httpx.MockTransport(handle)), sent


def test_post_form_sends_the_fields_and_reads_the_json_reply() -> None:
    client, sent = identity(lambda r: httpx.Response(200, json={'access_token': 'a'}))
    reply = client.post_form('sign-in', TOKEN_URL, {'grant_type': 'password'})
    assert reply == {'access_token': 'a'}
    (request,) = sent
    assert request.method == 'POST' and request.content == b'grant_type=password'
    assert request.headers['Content-Type'] == 'application/x-www-form-urlencoded'
    assert request.headers['Accept-Encoding'] == 'identity'


def test_get_json_reads_a_document() -> None:
    client, sent = identity(lambda r: httpx.Response(200, json={'issuer': 'x'}))
    assert client.get_json('discovery', TOKEN_URL) == {'issuer': 'x'}
    assert sent[0].method == 'GET'


@pytest.mark.parametrize('status', [400, 401])
def test_a_refused_sign_in_keeps_only_the_oauth_error_code(status: int) -> None:
    body = {'error': 'invalid_grant', 'error_description': f'bad {SECRET}'}
    client, _ = identity(lambda r: httpx.Response(status, json=body))
    with pytest.raises(AuthenticationError) as caught:
        client.post_form('sign-in', TOKEN_URL, {'password': SECRET})
    error = caught.value
    assert (error.status_code, error.error) == (status, 'invalid_grant')
    assert str(error).startswith(f'sign-in failed with HTTP {status} (invalid_grant).')
    assert SECRET not in str(error) and error.__context__ is None


@pytest.mark.parametrize(
    'body', [b'not json', b'{"error": "Not a Code!"}', b'[1]', b'{"error": 1}']
)
def test_an_unusual_refusal_has_no_error_code(body: bytes) -> None:
    client, _ = identity(lambda r: httpx.Response(401, content=body))
    with pytest.raises(AuthenticationError) as caught:
        client.post_form('sign-in', TOKEN_URL, {})
    assert caught.value.error is None


def test_other_statuses_are_http_errors() -> None:
    client, _ = identity(lambda r: httpx.Response(429, text=SECRET))
    with pytest.raises(RateLimitError):
        client.post_form('sign-in', TOKEN_URL, {})
    client, _ = identity(
        lambda r: httpx.Response(302, headers={'Location': 'https://elsewhere'})
    )
    with pytest.raises(HttpResponseError) as caught:  # redirects are not followed
        client.get_json('discovery', TOKEN_URL)
    assert caught.value.status_code == 302


def test_a_transport_failure_is_redacted() -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f'cannot connect, form had {SECRET}', request=request)

    client, _ = identity(fail)
    with pytest.raises(TransportError) as caught:
        client.post_form('sign-in', TOKEN_URL, {'password': SECRET})
    assert SECRET not in str(caught.value) and caught.value.__context__ is None


@pytest.mark.parametrize(
    'reply',
    [
        httpx.Response(200, content=b'x' * (MAX_IDENTITY_BYTES + 1)),
        httpx.Response(200, content=b'not json'),
        httpx.Response(200, json=['a list']),
        httpx.Response(
            200,
            headers={'Content-Encoding': 'gzip'},
            stream=httpx.ByteStream(b'{}'),  # not decoded when built
        ),
    ],
)
def test_replies_that_are_not_small_json_objects_are_refused(
    reply: httpx.Response,
) -> None:
    client, _ = identity(lambda r: reply)
    with pytest.raises(InvalidResponseError) as caught:
        client.post_form('sign-in', TOKEN_URL, {})
    assert caught.value.__context__ is None


@pytest.mark.parametrize(
    'url',
    [
        'http://id.example.org/token',
        'https://user:pw@id.example.org/token',
        'https://id.example.org/token?client_secret=x',
        'https://id.example.org/token#part',
        'https:///token',
        'https://id.example.org:0/token',
        'https://id.example.org/to ken',
        42,
    ],
)
def test_only_plain_https_urls_are_used(url: object) -> None:
    with pytest.raises(ValueError, match='HTTPS'):
        check_identity_url(url)  # ty: ignore[invalid-argument-type]
    client, sent = identity(lambda r: httpx.Response(200, json={}))
    if isinstance(url, str):
        with pytest.raises(ValueError, match='HTTPS'):
            client.post_form('sign-in', url, {})
    assert not sent


def test_no_environment_settings_are_used(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv('HTTPS_PROXY', 'http://proxy.example.org:3128')
    client = IdentityClient()
    assert client._http._trust_env is False  # no proxy, .netrc, or SSL_CERT_FILE
    client.close()
