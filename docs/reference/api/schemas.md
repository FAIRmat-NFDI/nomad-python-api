# Schemas

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.schemas`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`get_schema`](#nomad_python_api.api.schemas.get_schema) | `GET /schemas/{schema_id}` | `Any` | `schemas:read` |

::: nomad_python_api.api.schemas.get_schema
    options:
      members: [sync, sync_detailed]
