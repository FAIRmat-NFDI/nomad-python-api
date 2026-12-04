"""The identity map gives one object per ID and client, also from several threads."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.data import Dataset, Deployment, Entry, Project, Schema
from nomad_python_api.identity import BearerTokenCredential

THREADS = 16


def _all_same(make):
    barrier = Barrier(THREADS)

    def run(_):
        barrier.wait()                    # start together to provoke the race
        return make()

    with ThreadPoolExecutor(THREADS) as pool:
        made = list(pool.map(run, range(THREADS)))
    return all(obj is made[0] for obj in made)


def test_objects_are_one_per_id_across_threads(nomad_http):
    with NomadClient(credential=BearerTokenCredential("t")) as client:
        assert _all_same(lambda: Entry("E1", client=client))
        assert _all_same(lambda: Project("UP1", client=client))
        assert _all_same(lambda: Dataset("DS1", client=client))
        assert _all_same(lambda: Schema("runschema.calculation.Calculation", client=client))
        assert _all_same(lambda: Deployment(client=client))


def test_client_data_is_made_once_across_threads(nomad_http, monkeypatch):
    """Threads touching a fresh client's ``data`` at once share one ``Data`` (one identity map)."""
    import time

    from nomad_python_api.data import Data

    make = Data._make.__func__

    def slow_make(cls, client):                      # widen the window the race needs
        time.sleep(0.05)
        return make(cls, client)

    monkeypatch.setattr(Data, "_make", classmethod(slow_make))
    with NomadClient(credential=BearerTokenCredential("t")) as client:
        assert _all_same(lambda: client.data)
        assert _all_same(lambda: Entry("E2", client=client))
