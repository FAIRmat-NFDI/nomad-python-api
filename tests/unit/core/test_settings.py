# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Network settings and endpoint rules: validated before anything is sent."""

from threading import TIMEOUT_MAX

import httpx
import pytest

from nomad_python_api._core.http import (
    CENTRAL,
    ConnectionLimits,
    NetworkTimeouts,
    RetryPolicy,
    normalize_endpoint,
)


@pytest.mark.parametrize(
    ('settings', 'field', 'value'),
    [
        (ConnectionLimits, 'max_connections', 0),
        (ConnectionLimits, 'max_connections', True),
        (ConnectionLimits, 'max_keepalive_connections', -1),
        (ConnectionLimits, 'max_keepalive_connections', 2.5),
        (ConnectionLimits, 'keepalive_expiry', float('inf')),
        (NetworkTimeouts, 'connect', float('nan')),
        (NetworkTimeouts, 'pool', 0),
        (NetworkTimeouts, 'pool', TIMEOUT_MAX * 2),
        (NetworkTimeouts, 'read', '10'),
        (NetworkTimeouts, 'write', -1),
        (RetryPolicy, 'max_attempts', 0),
        (RetryPolicy, 'backoff_factor', -1),
        (RetryPolicy, 'status_codes', frozenset({200})),
    ],
)
def test_invalid_settings_name_the_field(
    settings: type, field: str, value: object
) -> None:
    with pytest.raises(ValueError, match=field):
        settings(**{field: value})


def test_limits_keep_keepalive_within_the_pool() -> None:
    assert ConnectionLimits(
        max_connections=2, max_keepalive_connections=3
    ).to_httpx() == httpx.Limits(
        max_connections=2, max_keepalive_connections=2, keepalive_expiry=5
    )
    with pytest.raises(ValueError, match='backoff_factor must not exceed'):
        RetryPolicy(backoff_factor=2, max_backoff=1)


def test_retry_delay_honours_bounded_retry_after_and_backs_off() -> None:
    policy = RetryPolicy(
        backoff_factor=0.5, max_backoff=4, jitter=0, retry_after_limit=3
    )
    assert policy.delay(1, '1.5') == 1.5
    assert policy.delay(1, '30') == 3
    assert policy.delay(1, 'Wed, 21 Oct 2015 07:28:00 GMT') == 0  # a date in the past
    assert [policy.delay(n, None) for n in (1, 2, 3, 4, 5)] == [0.5, 1, 2, 4, 4]
    assert policy.delay(1, 'soon') == 0.5  # unreadable header: normal backoff


@pytest.mark.parametrize(
    ('given', 'expected'),
    [
        ('prod', CENTRAL),
        (
            'https://oasis.example.org/nomad-oasis/api/v1/',
            'https://oasis.example.org/nomad-oasis/api/v1',
        ),
        (
            'https://OASIS.example.org:8443/api/v1',
            'https://oasis.example.org:8443/api/v1',
        ),
    ],
)
def test_endpoints_are_normalized(given: str, expected: str) -> None:
    assert normalize_endpoint(given) == expected


@pytest.mark.parametrize(
    'endpoint',
    [
        'http://oasis.example.org/api/v1',
        'https://user:secret@oasis.example.org/api/v1',
        'https://oasis.example.org/api/v1?token=secret',
        'https://oasis.example.org/api/v1#secret',
        'https://oasis.example.org/sub/../api/v1',
        'https://oasis.example.org/%2e%2e/api/v1',
        'https://oasis.example.org:0/api/v1',
        'https://oasis.example.org:65536/api/v1',
        'https://oasis.example.org/api',
    ],
)
def test_invalid_endpoints_are_rejected_without_echoing_them(endpoint: str) -> None:
    with pytest.raises(ValueError) as caught:
        normalize_endpoint(endpoint)
    assert 'secret' not in str(caught.value)
