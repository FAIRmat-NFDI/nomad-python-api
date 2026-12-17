# Suggestions

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.suggestions`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`get_suggestions`](#nomad_python_api.api.suggestions.get_suggestions) | `POST /suggestions` | `dict[str, list[Suggestion]]` | `suggestions:read` |

::: nomad_python_api.api.suggestions.get_suggestions
    options:
      members: [sync, sync_detailed]
