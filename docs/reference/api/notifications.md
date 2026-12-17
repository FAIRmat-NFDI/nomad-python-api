# Notifications

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.notifications`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`stream_notifications`](#nomad_python_api.api.notifications.stream_notifications) | `GET /notifications` | `int` | `uploads:read`, login |

::: nomad_python_api.api.notifications.stream_notifications
    options:
      members: [sync, sync_detailed]
