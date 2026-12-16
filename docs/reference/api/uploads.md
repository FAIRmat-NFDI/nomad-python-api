# Uploads

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.uploads`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`assign_doi`](#nomad_python_api.api.uploads.assign_doi) | `POST /uploads/{upload_id}/action/assign-doi` | `UploadProcDataResponse` | `uploads:assign_doi`, login |
| [`delete_upload`](#nomad_python_api.api.uploads.delete_upload) | `DELETE /uploads/{upload_id}` | `UploadProcDataResponse` | `uploads:write`, login |
| [`delete_upload_raw_path`](#nomad_python_api.api.uploads.delete_upload_raw_path) | `DELETE /uploads/{upload_id}/raw/{path}` | `UploadProcDataResponse` | `uploads:write`, login |
| [`get_command_examples`](#nomad_python_api.api.uploads.get_command_examples) | `GET /uploads/command-examples` | `UploadCommandExamplesResponse` | `tokens:create`, login |
| [`get_upload`](#nomad_python_api.api.uploads.get_upload) | `GET /uploads/{upload_id}` | `UploadProcDataResponse` | `uploads:read` |
| [`get_upload_bundle`](#nomad_python_api.api.uploads.get_upload_bundle) | `GET /uploads/{upload_id}/bundle` | `int` | `uploads:export` |
| [`get_upload_bundle_export`](#nomad_python_api.api.uploads.get_upload_bundle_export) | `GET /uploads/{upload_id}/export` | `int` | `uploads:export` |
| [`get_upload_entries`](#nomad_python_api.api.uploads.get_upload_entries) | `GET /uploads/{upload_id}/entries` | `EntryProcDataQueryResponse` | `uploads:read` |
| [`get_upload_entry`](#nomad_python_api.api.uploads.get_upload_entry) | `GET /uploads/{upload_id}/entries/{entry_id}` | `EntryProcDataResponse` | `uploads:read`, login |
| [`get_upload_entry_archive`](#nomad_python_api.api.uploads.get_upload_entry_archive) | `GET /uploads/{upload_id}/archive/{entry_id}` | `EntryArchiveResponse` | `uploads:read` |
| [`get_upload_entry_archive_mainfile`](#nomad_python_api.api.uploads.get_upload_entry_archive_mainfile) | `GET /uploads/{upload_id}/archive/mainfile/{mainfile}` | `EntryArchiveResponse` | `uploads:read` |
| [`get_upload_raw`](#nomad_python_api.api.uploads.get_upload_raw) | `GET /uploads/{upload_id}/raw` | `int` | `uploads:read` |
| [`get_upload_raw_path`](#nomad_python_api.api.uploads.get_upload_raw_path) | `GET /uploads/{upload_id}/raw/{path}` | `int` | `uploads:read` |
| [`get_upload_rawdir_path`](#nomad_python_api.api.uploads.get_upload_rawdir_path) | `GET /uploads/{upload_id}/rawdir/{path}` | `RawDirResponse` | `uploads:read` |
| [`get_uploads`](#nomad_python_api.api.uploads.get_uploads) | `GET /uploads` | `UploadProcDataQueryResponse` | `uploads:read`, login |
| [`post_upload`](#nomad_python_api.api.uploads.post_upload) | `POST /uploads` | `UploadProcDataResponse` | `uploads:write`, login |
| [`post_upload_action_delete_entry_files`](#nomad_python_api.api.uploads.post_upload_action_delete_entry_files) | `POST /uploads/{upload_id}/action/delete-entry-files` | `UploadProcDataResponse` | `uploads:write`, login |
| [`post_upload_action_lift_embargo`](#nomad_python_api.api.uploads.post_upload_action_lift_embargo) | `POST /uploads/{upload_id}/action/lift-embargo` | `UploadProcDataResponse` | `uploads:publish`, login |
| [`post_upload_action_process`](#nomad_python_api.api.uploads.post_upload_action_process) | `POST /uploads/{upload_id}/action/process` | `UploadProcDataResponse` | `uploads:process`, login |
| [`post_upload_action_publish`](#nomad_python_api.api.uploads.post_upload_action_publish) | `POST /uploads/{upload_id}/action/publish` | `UploadProcDataResponse` | `uploads:publish`, login |
| [`post_upload_bundle`](#nomad_python_api.api.uploads.post_upload_bundle) | `POST /uploads/bundle` | `UploadProcDataResponse` | `uploads:import`, login |
| [`post_upload_bundle_import`](#nomad_python_api.api.uploads.post_upload_bundle_import) | `POST /uploads/import` | `UploadProcDataResponse` | `uploads:import`, login |
| [`post_upload_edit`](#nomad_python_api.api.uploads.post_upload_edit) | `POST /uploads/{upload_id}/edit` | `UploadProcDataResponse` | `uploads:write`, login |
| [`post_upload_included_entries`](#nomad_python_api.api.uploads.post_upload_included_entries) | `POST /uploads/{upload_id}/included-entries` | `IncludedEntriesEditResponse` | `uploads:write`, login |
| [`post_upload_included_entries_validate`](#nomad_python_api.api.uploads.post_upload_included_entries_validate) | `POST /uploads/{upload_id}/included-entries/validate` | `ExtraEntriesValidateResponse` | `uploads:write`, login |
| [`post_upload_raw_create_dir_path`](#nomad_python_api.api.uploads.post_upload_raw_create_dir_path) | `POST /uploads/{upload_id}/raw-create-dir/{path}` | `UploadProcDataResponse` | `uploads:write`, login |
| [`put_upload_raw_path`](#nomad_python_api.api.uploads.put_upload_raw_path) | `PUT /uploads/{upload_id}/raw/{path}` | `PutRawFileResponse` | `uploads:write`, login |
| [`stop_upload_processing`](#nomad_python_api.api.uploads.stop_upload_processing) | `POST /uploads/{upload_id}/action/stop-processing` | `UploadProcDataResponse` | `uploads:process`, login |
| [`transfer_upload`](#nomad_python_api.api.uploads.transfer_upload) | `POST /uploads/{upload_id}/action/transfer` | `UploadProcDataResponse` | `uploads:export`, login |

::: nomad_python_api.api.uploads.assign_doi
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.delete_upload
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.delete_upload_raw_path
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_command_examples
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_bundle
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_bundle_export
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_entries
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_entry
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_entry_archive
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_entry_archive_mainfile
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_raw
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_raw_path
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_upload_rawdir_path
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.get_uploads
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_action_delete_entry_files
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_action_lift_embargo
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_action_process
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_action_publish
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_bundle
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_bundle_import
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_edit
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_included_entries
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_included_entries_validate
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.post_upload_raw_create_dir_path
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.put_upload_raw_path
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.stop_upload_processing
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.uploads.transfer_upload
    options:
      members: [sync, sync_detailed]
