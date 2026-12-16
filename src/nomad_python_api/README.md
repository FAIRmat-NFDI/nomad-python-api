# `nomad_python_api`

The package, laid out like a client from openapi-python-client. A `NomadClient` connects to one
NOMAD deployment with one credential. Every NOMAD route is a typed operation in
`api/<group>/<operation>.py`; it takes the client as `client=`, and every request goes through a
single request pipeline. Bodies and replies are NOMAD's own models, re-exported by `models/`.

## Request flow

```mermaid
flowchart LR
    User["Your code"] --> Op["get_dataset.sync()<br/>(api/datasets/)"]
    Op -->|"Route + parameters"| Client["NomadClient.call()<br/>(client.py)"]
    Client --> Pipeline["Request pipeline<br/>(_core/)"]
    Pipeline --> NOMAD["NOMAD REST API<br/>Central or Oasis"]
    NOMAD -->|JSON| Parse["Route.parse()<br/>NOMAD's model (models/)"]
```

```python
import os

from nomad_python_api import NomadClient
from nomad_python_api.api.datasets import get_dataset, post_datasets
from nomad_python_api.models import DatasetCreate

client = NomadClient(credential=os.environ["NOMAD_PAT"])  # $NOMAD_URL, else NOMAD Central
get_dataset.sync("DS1", client=client)  # DatasetResponse, NOMAD's own model
get_dataset.sync_detailed("DS1", client=client)  # Response[DatasetResponse]: status, headers, parsed
post_datasets.sync(client=client, body=DatasetCreate(dataset_name="Si"))
```

## Layout

The package grows feature by feature. Entries marked *planned* don't exist yet.

| Path | Holds |
| --- | --- |
| `__init__.py` | Public names: `NomadClient`, the network settings, `Scope`, `__version__` |
| `client.py` | `NomadClient`: the deployment URL, the credential (a token for now), and `call()`, which sends every operation |
| `errors.py` | Typed errors, all under `NomadError` (tree in its docstring) |
| `types.py` | `Response[T]` (what `sync_detailed` returns), the `Caller` protocol, `UploadFiles` |
| `api/` | *Generated.* One module per NOMAD route, `api/<group>/<operation>.py`, with `sync` and `sync_detailed` |
| `models/` | *Generated.* NOMAD's classes the operations use, re-exported from nomad-lab and loaded on first use |
| `_core/` | HTTP core: endpoint rules, connection pool, timeouts, retries, the request pipeline, `Route` |
| `_scopes.py` | NOMAD's own `Scope` enum, re-exported, and helpers for scope checks |
| `auth/` | Sign-in and credential objects that `credential=` will accept (*planned*) |
| `data/` | Connected data objects built on `api/`: entries, uploads, archives, queries (*planned*) |

`api/` and `models/` are written by `tools/rest_wrap.py sync`; never edit them (see `tools/README.md`).

## Patterns

- **Dependency injection.** An operation describes the call (its `ROUTE` and parameters); the
  client it receives sends it. `NomadClient` is this package's client; anything implementing
  `types.Caller` works, which is how tests inject a fake.
- **One pipeline.** The pipeline applies the token, scope policy, timeouts, size caps, and retry
  rules. Nothing else talks to HTTP.
- **NOMAD's models, not copies.** Bodies and replies are NOMAD's own Pydantic models from
  nomad-lab. `Scope` is NOMAD's own enum too.
- **Typed operations.** `sync` returns NOMAD's model, downloads stream to a `sink` and return the
  byte count, and "204 No Content" routes return `None`; `mypy --strict` checks the generated code.
- **Light imports.** `import nomad_python_api`, `api/` and `models/` stay fast; NOMAD's API
  modules load when a reply is first read or a model is first used.

## Where to add things

- A new error: subclass the closest base in `errors.py` (`HttpResponseError`,
  `WriteOutcomeUnknownError`, ...), set its `guidance`, and add it to `__all__`.
- Shared HTTP behaviour: `_core/`, never in an operation.
- A route's behaviour beyond what NOMAD declares (read-only POST, stream, size limit, reply type):
  the overrides in `tools/rest_wrap.toml`, never the generated files.
