# Metainfo

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.metainfo`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`get_package_definition`](#nomad_python_api.api.metainfo.get_package_definition) | `GET /metainfo/{definition_id}` | `PackageDefinitionResponse` | `metainfo:read` |

::: nomad_python_api.api.metainfo.get_package_definition
    options:
      members: [sync, sync_detailed]
