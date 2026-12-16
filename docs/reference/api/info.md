# Info

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.info`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`get_info`](#nomad_python_api.api.info.get_info) | `GET /info` | `InfoModel` | `info:read` |

::: nomad_python_api.api.info.get_info
    options:
      members: [sync, sync_detailed]
