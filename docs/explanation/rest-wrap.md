# Where the operations come from

The package has one function per NOMAD route, 104 of them. Nobody writes them by hand: a
generator, `tools/rest_wrap.py` ("rest-wrap"), reads NOMAD's own code and writes them, together
with the [reference pages](../reference/api/index.md).

```mermaid
flowchart LR
    App["NOMAD's API code<br/>(installed nomad-lab)"] -->|"routes, parameters,<br/>scopes, models"| Tool["rest-wrap"]
    Config["rest_wrap.toml<br/>what NOMAD's code leaves out"] --> Tool
    Tool --> Ops["one module per route<br/>sync, sync_detailed"]
    Tool --> Pages["the reference pages"]
```

## Why read NOMAD's code instead of its OpenAPI file

NOMAD publishes an OpenAPI description (`openapi.json`), and tools such as
openapi-python-client turn such files into Python clients. The description lacks what a safe
client needs:

- **Permissions.** Which scopes a route needs is in NOMAD's code, not in `openapi.json`, so a
  generated client could not check them before sending.
- **NOMAD's models.** A generated client copies every model into new classes. rest-wrap uses
  NOMAD's own classes, so replies have exactly NOMAD's fields, validation, and documentation.
- **What is safe to repeat.** Some searches are POSTs that only read. The generator cannot know
  that, so a generated client either never retries them or risks repeating real changes.
- **Downloads.** Some routes stream large files or logs; a generated client reads them into
  memory.

rest-wrap keeps openapi-python-client's layout and calling style (`api/<group>/<operation>.py`,
`sync`, `sync_detailed`), so it feels familiar, and adds what NOMAD's code declares.

## What NOMAD's code does not say

A few facts are not in NOMAD's code at all: which POSTs only read, which replies are streams, how
large replies may be. They are listed in `tools/rest_wrap.toml`, keyed by method and path as in
NOMAD's API documentation:

```toml
[overrides]
retry_safe = ["POST /entries/query", "POST /entries/archive/query"]
streamed = ["GET /actions/{action_instance_id}/logs"]
```

## Kept in step with NOMAD

The generated files record the nomad-lab version they come from. Continuous integration runs
`rest_wrap.py sync --check`, which fails when the files differ from what the tool writes, so they
cannot be edited by hand or go stale after a NOMAD upgrade. See the [rest-wrap reference](../reference/rest-wrap.md)
for the tool's options.
