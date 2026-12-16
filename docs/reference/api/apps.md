# Apps

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.apps`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`get_entry_point`](#nomad_python_api.api.apps.get_entry_point) | `GET /apps/entry-points/{app_path}` | `dict[str, Any]` | `apps:read` |
| [`get_entry_point_search_quantities`](#nomad_python_api.api.apps.get_entry_point_search_quantities) | `POST /apps/search-quantities` | `list[SearchQuantity]` | `apps:read` |
| [`get_entry_points`](#nomad_python_api.api.apps.get_entry_points) | `GET /apps/entry-points` | `dict[str, Any]` | `apps:read` |
| [`validate`](#nomad_python_api.api.apps.validate) | `POST /apps/validate` | `dict[str, Any]` | `apps:read` |

::: nomad_python_api.api.apps.get_entry_point
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.apps.get_entry_point_search_quantities
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.apps.get_entry_points
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.apps.validate
    options:
      members: [sync, sync_detailed]
