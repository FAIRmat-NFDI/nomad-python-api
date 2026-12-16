# Users

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.users`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`get_user`](#nomad_python_api.api.users.get_user) | `GET /users/{user_id}` | `PublicUserInfo` | `users:read` |
| [`get_users`](#nomad_python_api.api.users.get_users) | `GET /users` | `Users` | `users:read` |
| [`invite_user`](#nomad_python_api.api.users.invite_user) | `PUT /users/invite` | `Any` | `users:invite`, login |
| [`read_users_me`](#nomad_python_api.api.users.read_users_me) | `GET /users/me` | `Any` | `users:read`, login |

::: nomad_python_api.api.users.get_user
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.users.get_users
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.users.invite_user
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.users.read_users_me
    options:
      members: [sync, sync_detailed]
