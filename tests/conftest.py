# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Shared test setup: markers per folder, the integration-test switch, and the fake NOMAD fixtures."""

from __future__ import annotations

import os
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from fixtures import FakeNomad, fake_pipeline
from fixtures.samples import CENTRAL

HERE = Path(__file__).parent


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    """Mark tests by folder, and skip integration tests unless a NOMAD token is configured."""
    no_token = pytest.mark.skip(
        reason='integration test: set NOMAD_TEST_PAT (and NOMAD_TEST_URL) to run it'
    )
    for item in items:
        folder = Path(item.path).relative_to(HERE).parts[0]
        if folder in ('docs', 'integration'):
            item.add_marker(getattr(pytest.mark, folder))
        if item.get_closest_marker('integration') and not os.environ.get(
            'NOMAD_TEST_PAT'
        ):
            item.add_marker(no_token)


@pytest.fixture
def fake_nomad() -> FakeNomad:
    """A fresh stand-in NOMAD deployment (see ``tests/fixtures/nomad.py``)."""
    return FakeNomad()


@pytest.fixture
def pipeline(fake_nomad: FakeNomad) -> Iterator[Any]:
    """A ``RequestPipeline`` wired to ``fake_nomad``."""
    wired = fake_pipeline(fake_nomad)
    yield wired
    wired.close()


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Retries never wait in tests; the waits they asked for are recorded instead."""
    waits: list[float] = []
    monkeypatch.setattr('nomad_python_api._core.http.sleep', waits.append)
    return waits


# The guides' examples (docs/) are written as a reader types them (NomadClient(), tokens from
# os.environ), so these fixtures put fakes behind httpx's own transport instead of passing them in.


@pytest.fixture
def serve(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> Callable[[str], FakeNomad]:
    """Start a fake NOMAD at a URL; requests to any other URL fail the test, none reach the network.

    The examples run in an empty folder, with ``NOMAD_PAT`` set to a test token and no ``NOMAD_URL``.
    """
    fakes: dict[str, FakeNomad] = {}

    def handle(
        transport: httpx.HTTPTransport, request: httpx.Request
    ) -> httpx.Response:
        request.read()
        for base, fake in fakes.items():
            if str(request.url).startswith(base + '/'):
                return fake.handle(request)
        raise AssertionError(
            f'the example called {request.url}, where no fake NOMAD runs'
        )

    monkeypatch.setattr(httpx.HTTPTransport, 'handle_request', handle)
    monkeypatch.setenv('NOMAD_PAT', 'test-token')
    monkeypatch.delenv('NOMAD_URL', raising=False)
    monkeypatch.chdir(tmp_path)

    def start(url: str = CENTRAL) -> FakeNomad:
        fakes[url] = FakeNomad(url)
        return fakes[url]

    return start


@pytest.fixture
def central(serve: Callable[[str], FakeNomad]) -> FakeNomad:
    """A fake NOMAD Central, where ``NomadClient()`` connects by default."""
    return serve(CENTRAL)
