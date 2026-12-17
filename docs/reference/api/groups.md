# Groups

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.groups`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`create_user_group`](#nomad_python_api.api.groups.create_user_group) | `POST /groups` | `UserGroup` | `groups:write`, login |
| [`delete_user_group`](#nomad_python_api.api.groups.delete_user_group) | `DELETE /groups/{group_id}` | `None` | `groups:delete`, login |
| [`get_user_group`](#nomad_python_api.api.groups.get_user_group) | `GET /groups/{group_id}` | `UserGroup` | `groups:read` |
| [`get_user_groups`](#nomad_python_api.api.groups.get_user_groups) | `GET /groups` | `UserGroupResponse` | `groups:read` |
| [`update_user_group`](#nomad_python_api.api.groups.update_user_group) | `POST /groups/{group_id}/edit` | `UserGroup` | `groups:write`, login |

::: nomad_python_api.api.groups.create_user_group
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.groups.delete_user_group
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.groups.get_user_group
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.groups.get_user_groups
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.groups.update_user_group
    options:
      members: [sync, sync_detailed]
