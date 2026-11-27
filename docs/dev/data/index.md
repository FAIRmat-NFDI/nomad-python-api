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
