# Actions

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.actions`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`action`](#nomad_python_api.api.actions.action) | `GET /actions/{action_instance_id}` | `ActionRecord` | `actions:read`, login |
| [`action_asset_clone`](#nomad_python_api.api.actions.action_asset_clone) | `POST /actions/assets/{filename}/clone` | `ActionAssetUploadResult` | `actions:run`, login |
| [`action_asset_upload`](#nomad_python_api.api.actions.action_asset_upload) | `POST /actions/assets/upload` | `ActionAssetUploadResult` | `actions:run`, login |
| [`action_events`](#nomad_python_api.api.actions.action_events) | `GET /actions/{action_instance_id}/events` | `int` | `actions:read`, login |
| [`action_input_schemas`](#nomad_python_api.api.actions.action_input_schemas) | `GET /actions/schemas` | `list[ActionSchemaInfo]` | `actions:read`, login |
| [`action_logs`](#nomad_python_api.api.actions.action_logs) | `GET /actions/{action_instance_id}/logs` | `int` | `actions:read`, login |
| [`action_result`](#nomad_python_api.api.actions.action_result) | `GET /actions/{action_instance_id}/result` | `Any` | `actions:read`, login |
| [`action_signal_input`](#nomad_python_api.api.actions.action_signal_input) | `POST /actions/{action_instance_id}/signal-input` | `Any` | `actions:run`, login |
| [`action_start`](#nomad_python_api.api.actions.action_start) | `POST /actions/{action_id}/start` | `Any` | `actions:run`, login |
| [`action_status`](#nomad_python_api.api.actions.action_status) | `GET /actions/{action_instance_id}/status` | `Any` | `actions:read`, login |
| [`action_stop`](#nomad_python_api.api.actions.action_stop) | `POST /actions/{action_instance_id}/stop` | `Any` | `actions:run`, login |
| [`actions`](#nomad_python_api.api.actions.actions) | `GET /actions` | `ActionRecordPage` | `actions:read`, login |

::: nomad_python_api.api.actions.action
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_asset_clone
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_asset_upload
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_events
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_input_schemas
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_logs
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_result
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_signal_input
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_start
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_status
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.action_stop
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.actions.actions
    options:
      members: [sync, sync_detailed]
