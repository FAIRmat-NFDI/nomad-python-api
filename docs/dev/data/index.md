# Data layer architecture

The data layer turns NOMAD's REST operations for projects (uploads), raw files, entries,
archives, datasets, and schemas into connected Python objects. It is built in increments;
this page records the parts that exist and the rules later parts follow.

## Layers

```mermaid
flowchart TB
    subgraph L3["Data objects (client.data)"]
        project[Project] --> files[RawDir / RawFile]
        project --> entries[Entry]
        entries --> archive[Section / Quantity]
    end
    subgraph L2["Operations (REST 1:1)"]
        uploads[client.uploads] --- raw[client.raw] --- entryops[client.entries] --- datasets[client.datasets]
    end
    subgraph L1["RequestPipeline"]
        json[send: bounded JSON] --- stream[stream: chunked download] --- upload[send: multipart / content upload]
    end
    L3 --> L2 --> L1 --> nomad[(NOMAD API)]
```

Data objects call operations; operations call the pipeline. Nothing above the pipeline
creates HTTP requests, so every request gets the same endpoint binding, scope checks,
credential handling, TLS, timeouts, and error mapping.

## Pipeline transfers

`RequestPipeline` has three transfer forms. All share one request path (`_call`), so
status mapping, content-encoding checks, redaction, and pool-timeout handling stay
identical.

| Method | Body | Response | Bounds |
| --- | --- | --- | --- |
| `send(..., json_body=…)` | JSON | Parsed JSON | 256 KiB response limit |
| `send(..., files=…)` / `send(..., content=…)` | Multipart files or a byte stream, read in chunks | Parsed JSON | Optional `overall_timeout`; each file read checks it |
| `stream(..., sink=…)` | JSON or none | Chunks passed to `sink` | 64 KiB chunks, optional `max_bytes`, optional `overall_timeout` |

- The per-phase network timeouts (`NetworkTimeouts`) still bound inactivity. The overall
  timeout adds a total budget for long transfers.
- Responses must use identity encoding, because the SDK requests `Accept-Encoding: identity`
  so size limits apply to real bytes.
- Transport and deadline failures raise SDK errors without exception context, so tokens
  and internal details cannot leak through chaining.
- Uploads are never replayed. A failure after sending is reported, not retried.

```mermaid
sequenceDiagram
    participant Op as Operation
    participant P as RequestPipeline
    participant N as NOMAD
    Op->>P: stream(operation, sink, max_bytes, overall_timeout)
    P->>P: scope + granted checks, token, deadline start
    P->>N: GET … (Accept-Encoding: identity)
    N-->>P: 200 + body chunks
    loop each 64 KiB chunk
        P->>P: deadline check, byte budget
        P->>Op: sink(chunk)
    end
    P-->>Op: total bytes
```

## Local files

`_core/_files.write_file` writes downloads safely:

1. Refuse a folder target, and refuse an existing file unless `replace_existing=True`.
2. Write to a temporary `.part` file in the destination folder.
3. Move it into place only after the transfer finishes. Without `replace_existing`, the
   move is an atomic link that fails if the file appeared meanwhile.
4. Remove the partial file on any failure, including interrupted downloads.

## Units

`nomad_python_api.units` wraps pint. NOMAD stores SI values and keeps units in schema
definitions, so archive quantities become `units.Quantity(magnitude, schema_unit)`.
Unit attributes (`q.eV`) are resolved at runtime and offered for completion only within
the quantity's dimension. Lists convert element by element, so numpy is optional.

pint is a core dependency (`pint>=0.24.4,<0.27`). pint 0.26 needs Python 3.12 and 0.25
needs 3.11, so the lock resolves a version per interpreter and keeps the 3.10 floor.

## Scopes

`Scope` lists the scope names NOMAD 2.0.1 declares on its routes, including the data
scopes `uploads:process/publish/assign_doi/export/import`, `entries:read/write`,
`datasets:*`, `metainfo:read`, and `graph:read`. A unit test pins the members to the server
catalog. `Scope.resource` and `Scope.action` split a value the way NOMAD's own enum does.

## Upload operations (`client.uploads`)

`uploads/_operations.py` registers each REST route once (`_OPS`), with its method, path,
and scopes from NOMAD 2.0.1's route declarations. Methods take REST names unchanged.

| Rule | Where |
| --- | --- |
| Reads map 404 to `UploadNotFoundError` | `_send_read` |
| Writes never retry. Transport failures, invalid replies, 5xx, and unexpected 2xx raise `DataWriteOutcomeUnknownError`; 400/409/422 raise `UploadRequestError`; 404 raises `UploadNotFoundError`; 401/403/429 keep their identity errors | `_write` |
| A pool timeout means the request was not sent, so it keeps `PoolTimeoutError` | `_write` |
| `publish_directly=True` uses a separate operation that also requires `uploads:publish` (the server route checks only `uploads:write`) | `_OPS["create_published"]` |
| Server-side options `local_path`, `example_upload_id` (in `extra_query`), `Upload-Token`, `to_central_nomad`, and `wait_for_processing` are not sent | `create`, `begin_publish` |
| Response models ignore unknown fields, so server additions do not break clients, and server file-system paths are dropped | `uploads/_models.py` |

Processing follows NOMAD's `ProcessStatus` (`nomad/models/common.py`). `UploadPoller`
polls `GET /uploads/{upload_id}` with intervals growing from 2 s to 15 s, within a finite
timeout:

```mermaid
stateDiagram-v2
    [*] --> PENDING : create / process / publish
    PENDING --> RUNNING
    RUNNING --> WAITING_FOR_RESULT
    WAITING_FOR_RESULT --> RUNNING
    RUNNING --> SUCCESS
    RUNNING --> FAILURE
    SUCCESS --> PENDING : add/delete files, reprocess
    FAILURE --> PENDING : reprocess
    SUCCESS --> DELETED : delete (unpublished only)
    note right of RUNNING : poller waits (bounded)\nProcessingTimeoutError keeps the last snapshot
```

## Contract tests

`tests/unit/contract/nomad-2.0.1-openapi-data.json` is a trimmed record of NOMAD 2.0.1's
OpenAPI document for the data routes: per route and method, the query parameters, path
parameters, body fields, and success codes. The `contract` fixture checks every request
an operation sends: the route and method must exist, and every query parameter and JSON
body field must be documented. When NOMAD changes its API, regenerate the file from the
target deployment's `/openapi.json` and review the diff.
