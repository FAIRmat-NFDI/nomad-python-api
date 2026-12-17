# Auth

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.auth`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`create_pat_endpoint`](#nomad_python_api.api.auth.create_pat_endpoint) | `POST /auth/pats` | `PATCreationResponse` | `tokens:create`, login |
| [`get_app_token`](#nomad_python_api.api.auth.get_app_token) | `GET /auth/app_token` | `AppToken` | `tokens:create`, login |
| [`get_pat_endpoint`](#nomad_python_api.api.auth.get_pat_endpoint) | `GET /auth/pats/{pat_id}` | `PATResponse` | `tokens:read`, login |
| [`get_signature_token`](#nomad_python_api.api.auth.get_signature_token) | `GET /auth/signature_token` | `SignatureToken` | `tokens:create`, login |
| [`get_token`](#nomad_python_api.api.auth.get_token) | `POST /auth/token` | `OIDCToken` | public |
| [`list_pat_endpoint`](#nomad_python_api.api.auth.list_pat_endpoint) | `GET /auth/pats` | `PATQueryResponse` | `tokens:read`, login |
| [`revoke_pat_endpoint`](#nomad_python_api.api.auth.revoke_pat_endpoint) | `DELETE /auth/pats/{pat_id}` | `None` | `tokens:delete`, login |
| [`rotate_pat_endpoint`](#nomad_python_api.api.auth.rotate_pat_endpoint) | `POST /auth/pats/{pat_id}/rotate` | `PATCreationResponse` | `tokens:create`, `tokens:delete`, login |

::: nomad_python_api.api.auth.create_pat_endpoint
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.auth.get_app_token
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.auth.get_pat_endpoint
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.auth.get_signature_token
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.auth.get_token
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.auth.list_pat_endpoint
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.auth.revoke_pat_endpoint
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.auth.rotate_pat_endpoint
    options:
      members: [sync, sync_detailed]
