# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The error tree and its messages."""

import pytest

from nomad_python_api import Scope, errors
from nomad_python_api.errors import (
    AuthorizationError,
    ClientAuthenticationError,
    HttpResponseError,
    NomadError,
    PoolTimeoutError,
    RateLimitError,
    ScopeNotAllowedError,
    TransportError,
    WriteOutcomeUnknownError,
)


def test_every_public_error_is_a_nomad_error() -> None:
    for name in errors.__all__:
        assert issubclass(getattr(errors, name), NomadError), name
    assert issubclass(PoolTimeoutError, TransportError)


@pytest.mark.parametrize(
    ('status', 'kind', 'hint'),
    [
        (401, ClientAuthenticationError, 'Check the token'),
        (403, AuthorizationError, "Check the token's scopes"),
        (429, RateLimitError, 'Wait before'),
        (500, HttpResponseError, 'Check the operation'),
    ],
)
def test_for_status_picks_the_subclass_and_its_guidance(
    status: int, kind: type, hint: str
) -> None:
    error = HttpResponseError.for_status('get_upload', status)
    assert type(error) is kind
    assert (error.operation, error.status_code) == ('get_upload', status)
    assert str(error).startswith(f'get_upload failed with HTTP {status}. {hint}')


def test_guidance_can_be_overridden_per_error() -> None:
    assert (
        str(HttpResponseError('op', 409, guidance='Refresh first.'))
        == 'op failed with HTTP 409. Refresh first.'
    )
    assert str(WriteOutcomeUnknownError('edit_upload')).endswith(
        'Verify the server state before another write.'
    )
    assert WriteOutcomeUnknownError('edit_upload', 502).status_code == 502


def test_scope_errors_name_the_missing_scopes() -> None:
    needed = frozenset({Scope.UPLOADS_WRITE, Scope.ENTRIES_READ})
    assert "outside this client's policy: entries:read, uploads:write." in str(
        ScopeNotAllowedError('op', needed)
    )
    assert 'declares no scope' in str(ScopeNotAllowedError('op', frozenset()))
