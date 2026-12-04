"""Read-only live check of the science paths the offline fakes cannot prove.

Reads one public, fully processed VASP entry on a real deployment and reports, per
step, the time taken and the number of HTTP requests sent:

- ``run[0].system[0]`` and its atoms,
- ``run[0].calculation[-1].energy.total`` with units,
- ``results.material``,
- ``workflow2``,
- the structure as CIF via ``/systems`` (written to a temporary folder),
- ``deployment.compatibility()``.

It writes nothing to the deployment. Not part of CI. Run with the same variables as
the integration suite; the token is never printed::

    uv run --env-file .env python tools/live/check_science_paths.py [ENTRY_ID]

``NOMAD_TEST_API_URL`` defaults to NOMAD Central; ``NOMAD_TEST_PAT`` is required.
"""

from __future__ import annotations

import os
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import httpx

DEFAULT_ENTRY = "wCi9PHPpdVboKDh0uEWzRVOvdF_a"          # public VASP calculation on NOMAD Central
CENTRAL = "https://nomad-lab.eu/prod/v1/api/v1"

_requests = 0
_send = httpx.Client.send


def _counting_send(self, request, *args, **kwargs):  # noqa: ANN001, ANN202
    global _requests
    _requests += 1
    return _send(self, request, *args, **kwargs)


@contextmanager
def step(name: str, results: list[tuple[str, float, int, str]]):
    start, before = time.perf_counter(), _requests
    outcome = {"text": ""}
    try:
        yield outcome
    except Exception as error:  # report and continue with the next step
        outcome["text"] = f"FAILED: {type(error).__name__}: {error}"
    results.append((name, time.perf_counter() - start, _requests - before, outcome["text"]))


def main() -> int:
    token = os.environ.get("NOMAD_TEST_PAT", "").strip()
    if not token:
        print("Set NOMAD_TEST_PAT (a PAT for the deployment); it is never printed.", file=sys.stderr)
        return 2
    endpoint = os.environ.get("NOMAD_TEST_API_URL", "").strip() or CENTRAL
    entry_id = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_ENTRY

    httpx.Client.send = _counting_send
    from nomad_python_api import NomadClient
    from nomad_python_api.data import Entry
    from nomad_python_api.identity import BearerTokenCredential

    results: list[tuple[str, float, int, str]] = []
    with NomadClient(credential=BearerTokenCredential(token, endpoint=endpoint)) as client:
        entry = Entry(entry_id, client=client)
        with step("run[0].system[0]", results) as out:
            system = entry.run[0].system[0]
            out["text"] = f"{len(system.atoms.labels)} atoms, {system.chemical_composition_reduced or '?'}"
        with step("calculation[-1].energy.total", results) as out:
            energy = entry.run[0].calculation[-1].energy.total.value
            out["text"] = f"{energy.to('eV'):.4f~P}"
        with step("results.material", results) as out:
            material = entry.results.material
            out["text"] = f"{material.chemical_formula_hill}, elements {list(material.elements)}"
        with step("workflow2", results) as out:
            workflow = entry.workflow2
            out["text"] = workflow.m_def.qualified_name() if workflow is not None else "none"
        with step("system as CIF (/systems)", results) as out, tempfile.TemporaryDirectory() as folder:
            saved = client.entries.download_system(entry, path=entry.run[0].system[0].m_path(),
                                                   destination=Path(folder) / "structure.cif")
            first = saved.read_text(encoding="utf-8").splitlines()[:1]
            out["text"] = f"{saved.stat().st_size} bytes, starts {first}"
        with step("deployment.compatibility()", results) as out:
            compatibility = client.data.deployment.compatibility()
            out["text"] = f"NOMAD {client.data.deployment.version}: {compatibility!r}"

    print(f"Entry {entry_id} on {endpoint}\n")
    width = max(len(name) for name, *_ in results)
    for name, seconds, requests, text in results:
        print(f"{name:<{width}}  {seconds:6.2f} s  {requests:2d} req  {text}")
    return 1 if any(text.startswith("FAILED") for *_, text in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
