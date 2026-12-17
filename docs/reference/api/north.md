# North

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.north`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`get_tool`](#nomad_python_api.api.north.get_tool) | `GET /north/{name}` | `ToolResponseModel` | `north:read`, login |
| [`get_tools`](#nomad_python_api.api.north.get_tools) | `GET /north` | `ToolsResponseModel` | `north:read` |
| [`start_tool`](#nomad_python_api.api.north.start_tool) | `POST /north/{name}` | `ToolResponseModel` | `north:run`, login |
| [`stop_tool`](#nomad_python_api.api.north.stop_tool) | `DELETE /north/{name}` | `ToolResponseModel` | `north:run`, login |

::: nomad_python_api.api.north.get_tool
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.north.get_tools
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.north.start_tool
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.north.stop_tool
    options:
      members: [sync, sync_detailed]
