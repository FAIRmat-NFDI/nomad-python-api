# `nomad_python_api`

The SDK package. A `NomadClient` connects to one NOMAD deployment with one credential, and every
request it makes goes through a single request pipeline.

## Request flow

```mermaid
flowchart LR
    User["Your code"] --> Client["NomadClient"]
    Client --> Rest["client.rest<br/>(rest/)"]
    Rest --> Pipeline["Request pipeline<br/>(_core/)"]
    Credential["Credential<br/>(identity/)"] --> Pipeline
    Pipeline --> NOMAD["NOMAD REST API<br/>Central or Oasis"]
```

## Layout

The package grows feature by feature. Entries marked *planned* don't exist yet.

| Path | Holds |
| --- | --- |
| `__init__.py` | Public names and `__version__` |
| `_core/` | HTTP core: endpoint, connection pool, timeouts, retries, request pipeline (*planned*) |
| `exceptions.py` | Typed errors, all under `NomadError` (*planned*) |
| `client.py` | `NomadClient` (*planned*) |
| `rest/` | Every NOMAD route, from a client generated with openapi-python-client (*planned*) |
| `identity/` | Credentials and sign-in, users, groups, tokens (*planned*) |
| `data/` | Connected data objects: projects, entries, archives, queries (*planned*) |

## Patterns

- **One pipeline.** Features describe an operation (method, path, scopes); the pipeline applies the
  credential, scope policy, timeouts, size caps, and retry rules. No feature talks to HTTP directly.
- **NOMAD's models, not copies.** Replies are parsed into NOMAD's own Pydantic models from
  nomad-lab, and SDK records inherit them.
- **Generated, not hand-written, routes.** The HTTP calls come from a client generated from NOMAD's
  OpenAPI spec. Generated files are never edited by hand.
- **Light imports.** `import nomad_python_api` stays fast; NOMAD's server modules load only when a
  feature needs them.

## Where to add things

- A new route policy (retry-safe POST, size cap): `rest/overrides.py`.
- A new feature group: a module next to `uploads.py`, built on `rest/` and the pipeline.
- Shared HTTP behaviour: `_core/`, never inside a feature.
