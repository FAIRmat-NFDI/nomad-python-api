# mypy: disable-error-code="attr-defined"
# NOMAD's models mark most fields optional, and build some at runtime (Dataset), so a type checker
# flags reads that are fine on real replies; the examples read them the way a reader would.
"""How-to: handle errors, and give a slow server more time."""

from __future__ import annotations

import httpx
import pytest
from fakes import FakeNomad


def test_handle_errors(central: FakeNomad, capsys: pytest.CaptureFixture[str]) -> None:
    central.route("GET", "/datasets/{dataset_id}", httpx.Response(404, json={"detail": "not found"}))
    from nomad_python_api import NomadClient

    client = NomadClient()
    # --8<-- [start:catch]
    from nomad_python_api.api.datasets import get_dataset
    from nomad_python_api.errors import AuthorizationError, HttpResponseError, NomadError, TransportError

    try:
        dataset = get_dataset.sync("no-such-dataset", client=client)
        print(dataset.data.dataset_name)
    except AuthorizationError:  # 403: the token lacks a scope, or the data is not yours
        print("Not allowed")
    except HttpResponseError as error:  # any other error status from NOMAD
        print(f"NOMAD answered {error.status_code}")
    except TransportError:  # NOMAD could not be reached, or did not answer in time
        print("NOMAD is not reachable right now")
    except NomadError as error:  # anything else this package raises
        print(f"Failed: {error}")
    # --8<-- [end:catch]
    client.close()
    assert capsys.readouterr().out == "NOMAD answered 404\n"


def test_give_a_slow_server_more_time(central: FakeNomad) -> None:
    central.route("GET", "/users/me", {"username": "jdoe"})
    # --8<-- [start:timeouts]
    import os

    from nomad_python_api import NetworkTimeouts, NomadClient, RetryPolicy

    client = NomadClient(
        credential=os.environ["NOMAD_PAT"],
        timeouts=NetworkTimeouts(read=60),  # wait up to 60 s for each part of a reply (default 10 s)
        retry_policy=RetryPolicy(max_attempts=4),  # reads are tried up to 4 times (default 2)
    )
    # --8<-- [end:timeouts]
    from nomad_python_api.api.users import read_users_me

    assert read_users_me.sync(client=client).username == "jdoe"
    client.close()
