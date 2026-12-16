# Systems

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.systems`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`get_entry_raw_file`](#nomad_python_api.api.systems.get_entry_raw_file) | `GET /systems/{entry_id}` | `int` | `systems:read` |

::: nomad_python_api.api.systems.get_entry_raw_file
    options:
      members: [sync, sync_detailed]
