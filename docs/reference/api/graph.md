# Graph

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.graph`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`basic_query`](#nomad_python_api.api.graph.basic_query) | `POST /graph/query` | `Any` | `graph:read` |

::: nomad_python_api.api.graph.basic_query
    options:
      members: [sync, sync_detailed]
