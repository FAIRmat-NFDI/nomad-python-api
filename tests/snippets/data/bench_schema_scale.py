"""Scale benchmarks for local schema work (not part of the default test run).

Run:  python -m pytest tests/snippets/data/bench_schema_scale.py -q -s -p no:cacheprovider

They time what the SDK does locally when reading stored-schema data — finding your local class,
marking sections, deserializing — against the in-process fake NOMAD, so network time is near zero
and the numbers show the SDK's own cost. Each prints one line per scenario; the asserts only check
that the work was done, not how fast (machines differ).
"""

from __future__ import annotations

import copy
import gc
import statistics
import sys
import time
import tracemalloc
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from nomad.datamodel.data import EntryData
from nomad.metainfo import MSection, Quantity, SubSection

from nomad_python_api.data import Entry, Project

sys.path.insert(0, str(Path(__file__).parent))
from test_using_schemas import cache  # noqa: E402,F401  (the per-test schema cache fixture)

ENTRIES = 1000


class Layer(MSection):
    thickness = Quantity(type=float, unit="nm")
    note = Quantity(type=str)


class Stack(EntryData):
    name = Quantity(type=str)
    values = Quantity(type=float, shape=["*"])
    layers = SubSection(sub_section=Layer, repeats=True)


def _report(name: str, seconds: float, count: int = 1, extra: str = "") -> None:
    per = f", {seconds / count * 1e3:.3f} ms each" if count > 1 else ""
    print(f"\n[bench] {name}: {seconds:.3f} s{per}{(' · ' + extra) if extra else ''}")


def _clone(nomad_data, source_id: str, count: int) -> list[str]:
    """``count`` server-side copies of one processed entry (same data, new IDs)."""
    ids = []
    for index in range(count):
        entry_id = f"E_bench_{index:05d}"
        nomad_data.entries[entry_id] = {**nomad_data.entries[source_id], "entry_id": entry_id,
                                        "mainfile": f"bench_{index:05d}.archive.json"}
        nomad_data.archives[entry_id] = copy.deepcopy(nomad_data.archives[source_id])
        ids.append(entry_id)
    return ids


def _noise_modules(cache_dir: Path, template: str, count: int) -> None:
    """``count`` cached modules for other schema files: candidates the index must skip."""
    folder = cache_dir / "nomad_schemas"
    for index in range(count):
        text = template.replace("'stack.archive.json'", f"'other_{index}.archive.json'")
        (folder / f"other_{index:03d}.py").write_text(text, encoding="utf-8")


def _setup(client, nomad_data, *, layers: int = 3, values: int = 10):
    project = Project("UP1", client=client)
    project.schemas.create(Layer, Stack, file_name="stack")
    data = Stack(name="S", values=[float(i) for i in range(values)],
                 layers=[Layer(thickness=float(i), note=f"layer {i}") for i in range(layers)])
    entry = Entry.create(project=project, data=data, file_name="seed")
    client.data._origins.clear()                       # a fresh session: classes come from the cache only
    return project, entry


def _read_all(client, ids: list[str]) -> list[object]:
    out = []
    for entry_id in ids:
        entry = Entry(entry_id, client=client)
        entry.refresh() if entry._archive is not None else None
        out.append(entry.data)
    return out


@pytest.mark.parametrize("noise", [0, 100])
def test_read_many_entries(client, nomad_data, cache, noise):
    project, seed = _setup(client, nomad_data)
    client.data.schema_package(project, path="stack.archive.json").to_module(cache=True, name="stack_mod")
    template = (cache / "nomad_schemas" / "stack_mod.py").read_text(encoding="utf-8")
    _noise_modules(cache, template, noise)
    from nomad_python_api.schema_tools import enable_schema_cache

    enable_schema_cache()
    from nomad_schemas.stack_mod import Stack as Cached

    ids = _clone(nomad_data, seed.id, ENTRIES)
    start = time.perf_counter()
    cold = _read_all(client, ids)
    first = time.perf_counter() - start
    start = time.perf_counter()
    warm = _read_all(client, ids)                     # a notebook cell run again
    second = time.perf_counter() - start
    assert all(isinstance(d, Cached) for d in cold + warm)
    _report(f"read {ENTRIES} entries, {noise} other cached modules, cold", first, ENTRIES)
    _report(f"read {ENTRIES} entries, {noise} other cached modules, warm", second, ENTRIES)


def test_read_many_entries_without_local_classes(client, nomad_data, cache):
    _, seed = _setup(client, nomad_data)
    ids = _clone(nomad_data, seed.id, ENTRIES)
    start = time.perf_counter()
    data = _read_all(client, ids)
    _report(f"read {ENTRIES} entries, no local classes (baseline)", time.perf_counter() - start, ENTRIES)
    assert all(d.name == "S" for d in data)


@pytest.mark.parametrize("local", [False, True])
def test_large_nested_data(client, nomad_data, cache, local):
    project, seed = _setup(client, nomad_data, layers=20_000, values=200_000)
    if local:
        client.data.schema_package(project, path="stack.archive.json").to_module(cache=True, name="stack_mod")
    timings = []
    for _ in range(3):
        entry = Entry(seed.id, client=client).refresh()
        start = time.perf_counter()
        data = entry.data
        timings.append(time.perf_counter() - start)
    assert len(data.layers) == 20_000
    tracemalloc.start()
    entry = Entry(seed.id, client=client).refresh()
    before = tracemalloc.take_snapshot()
    _ = entry.data
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    del before
    _report(f"one entry, 20k layers + 200k values, local classes={local}", statistics.median(timings),
            extra=f"peak {peak / 2**20:.1f} MiB")


def test_parallel_reads(client, nomad_data, cache):
    project, seed = _setup(client, nomad_data)
    client.data.schema_package(project, path="stack.archive.json").to_module(cache=True, name="stack_mod")
    ids = _clone(nomad_data, seed.id, ENTRIES)
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=8) as pool:
        names = list(pool.map(lambda entry_id: Entry(entry_id, client=client).data.name, ids))
    _report(f"read {ENTRIES} entries with 8 threads", time.perf_counter() - start, ENTRIES)
    assert names == ["S"] * ENTRIES


def test_memory_after_refresh(client, nomad_data, cache):
    project, seed = _setup(client, nomad_data)
    client.data.schema_package(project, path="stack.archive.json").to_module(cache=True, name="stack_mod")
    ids = _clone(nomad_data, seed.id, ENTRIES)
    _read_all(client, ids[:10])                       # warm imports and caches
    gc.collect()
    tracemalloc.start()
    baseline = tracemalloc.take_snapshot()
    _read_all(client, ids)
    loaded = tracemalloc.get_traced_memory()[0]
    for entry_id in ids:
        Entry(entry_id, client=client).refresh()
    gc.collect()
    retained = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    del baseline
    _report(f"memory, {ENTRIES} entries read then refresh()", 0.0,
            extra=f"after reading {loaded / 2**20:.1f} MiB, retained after refresh {retained / 2**20:.1f} MiB")
