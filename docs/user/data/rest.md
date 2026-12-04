# Data REST reference

This reference maps each data method to the NOMAD REST route it calls. The contract
was checked against the [NOMAD Central API v1 schema](https://nomad-lab.eu/prod/v1/api/v1/openapi.json)
for NOMAD 2.0.1; the SDK's tests compare every request with a recorded copy of that
schema. Scopes come from NOMAD's route declarations. Check your Oasis's own OpenAPI
document for deployment-specific differences.

All routes are relative to the API base URL, by default
`https://nomad-lab.eu/prod/v1/api/v1`, and use `Authorization: Bearer <token>`.

The data objects (`Project`, `Entry`, `Entries`, …) call the methods below; the
[data objects page](objects.md#objects-and-operations) lists which method each
object call uses. Queries built with `Entries(client=…)` send `POST /entries/query`
(`iter_query`, counts and `count_by` with `page_size: 0` and a terms aggregation) and,
for `prefetch`, `POST /entries/archive/query`; `of_type` filters on
`section_defs.definition_qualified_name`.

## Uploads { #uploads-rest }

| SDK method | REST route and scope | Inputs | Success |
| --- | --- | --- | --- |
| `uploads.list()` | `GET /uploads`, `uploads:read` | Query: `roles`, `include_all`, `upload_id`, `doi`, `upload_name`, `is_processing`, `is_published`, `process_status`, `is_owned`, paging | `200` with `pagination` and `data` (`UploadProcData`) |
| `uploads.get()` | `GET /uploads/{upload_id}`, `uploads:read` | Path ID | `200` with `upload_id` and `data` |
| `uploads.create()` | `POST /uploads`, `uploads:write` | Query: `upload_name`, `embargo_length`, `publish_directly`. Body: multipart field `file`, once per file | `200` with the new upload |
| `uploads.edit()` | `POST /uploads/{upload_id}/edit`, `uploads:write` | JSON `MetadataEditRequest`: `metadata`, `verify_only`, `query`, `owner`, `entries`, `entries_key` | `200` with the upload |
| `uploads.begin_process()` | `POST /uploads/{upload_id}/action/process`, `uploads:process` | None | `200` with the upload |
| `uploads.stop_processing()` | `POST /uploads/{upload_id}/action/stop-processing`, `uploads:process` | None | `200` with the upload |
| `uploads.begin_publish()` | `POST /uploads/{upload_id}/action/publish`, `uploads:publish` | Query: `embargo_length` | `200` with the upload |
| `uploads.lift_embargo()` | `POST /uploads/{upload_id}/action/lift-embargo`, `uploads:publish` | None | `200` with the upload |
| `uploads.delete()` | `DELETE /uploads/{upload_id}`, `uploads:write` | None | `200` with the upload |
| `uploads.list_entries()` | `GET /uploads/{upload_id}/entries`, `uploads:read` | Paging | `200` with `pagination`, `processing_successful`, `processing_failed`, `data` |
| `uploads.get_entry()` | `GET /uploads/{upload_id}/entries/{entry_id}`, `uploads:read` | Path IDs | `200` with `data` (`EntryProcData`) |

| `uploads.download_bundle()` | `GET /uploads/{upload_id}/bundle`, `uploads:export` | Query: `include_raw_files`, `include_archive_files`, `include_datasets`, `include_schemas` | `200` with the bundle zip |
| `uploads.import_bundle()` | `POST /uploads/bundle`, `uploads:import` | Query: `embargo_length`. Body: multipart field `file` | `200` with the new upload |

`POST /uploads/bundle` is restricted to administrators and Oasis administrators. Its
other settings need an administrator, so the SDK sends only `embargo_length`. The twin
routes `GET /uploads/{upload_id}/export` and `POST /uploads/import`, and the upload
transfer action (which sends an `auth_token` to another deployment), are not used.

**Not sent by the SDK:** `local_path` (reads the server's file system; administrators
only), `example_upload_id`, the legacy `Upload-Token` header, `to_central_nomad`
(deprecated by NOMAD), and `wait_for_processing` (blocks the request on the server;
the SDK's poller waits instead). NOMAD's `POST /uploads` checks only `uploads:write`
for `publish_directly`; the SDK additionally requires `uploads:publish`.

## Raw files { #raw-rest }

| SDK method | REST route and scope | Inputs | Success |
| --- | --- | --- | --- |
| `raw.get_rawdir()`, `raw.list_dir()` | `GET /uploads/{upload_id}/rawdir/{path}`, `uploads:read` | Query: `include_entry_info`, paging | `200` with `path`, `access`, and `file_metadata` or `directory_metadata` |
| `raw.read_bytes()`, `raw.download()` | `GET /uploads/{upload_id}/raw/{path}`, `uploads:read` | Query: `offset`, `length`, `decompress`, `compress`, `glob_pattern`, `re_pattern`, `include_files` | `200` with the file bytes, or a zip for a folder |
| `raw.download_upload()` | `GET /uploads/{upload_id}/raw`, `uploads:read` | None | `200` with the published upload's zip |
| `raw.upload_files()` | `PUT /uploads/{upload_id}/raw/{path}`, `uploads:write` | Query: `overwrite_if_exists`, `auto_decompress`, `trigger_processing`. Body: multipart field `file` | `200` with `upload_id`, `data`, `processing` |
| `raw.delete()` | `DELETE /uploads/{upload_id}/raw/{path}`, `uploads:write` | Query: `trigger_processing` | `200` with the upload |
| `raw.create_dir()` | `POST /uploads/{upload_id}/raw-create-dir/{path}`, `uploads:write` | None | `200` with the upload |

`{path}` is sent with literal `/` between encoded names, as NOMAD's path routes
expect. **Not sent:** `local_path`, `wait_for_processing`, `include_archive`,
`Upload-Token`. Moving or copying files (`copy_or_move`) is not offered yet.

## Entries and metadata { #entries-rest }

| SDK method | REST route and scope | Inputs | Success |
| --- | --- | --- | --- |
| `entries.query()`, `entries.iter_query()` | `POST /entries/query`, `entries:read` | JSON: `owner`, `query`, `pagination`, `required`, `aggregations` | `200` with `pagination`, `data`, `aggregations` |
| `entries.get()` | `GET /entries/{entry_id}`, `entries:read` | Query: `include`, `exclude` | `200` with `entry_id` and `data` |
| `entries.edit()` | `POST /entries/edit`, `entries:write` | JSON `MetadataEditRequest`: `metadata`, `owner`, `query`, `entries`, `entries_key`, `verify_only` | `200` with the accepted request |
| `entries.get_raw_files()` | `GET /entries/{entry_id}/rawdir`, `entries:read` | None | `200` with `data` (`EntryRawDir`) |
| `entries.iter_raw_files()` | `POST /entries/rawdir/query`, `entries:read` | JSON: `owner`, `query`, `pagination` | `200` with `pagination` and `data` |
| `entries.download_raw()` | `GET /entries/{entry_id}/raw`, `entries:read` | Query: `compress`, `glob_pattern`, `re_pattern`, `include_files` | `200` with a zip |
| `entries.download_raw_file()` | `GET /entries/{entry_id}/raw/{path}`, `entries:read` | Query: `offset`, `length`, `decompress` | `200` with the file bytes |
| `entries.download_raw_query()` | `POST /entries/raw/query`, `entries:read` | JSON: `owner`, `query`, `files` | `200` with a zip |

`owner` defaults to `public` on the server when omitted. Pagination of POST searches
travels in the JSON body: the SDK sends the previous page's `next_page_after_value`
as `pagination.page_after_value`.

## Archives { #archives-rest }

| SDK method | REST route and scope | Inputs | Success |
| --- | --- | --- | --- |
| `entries.get_archive()` | `POST /entries/{entry_id}/archive/query`, `entries:read` | JSON: `required` | `200` with `entry_id` and `data` (`entry_id`, `upload_id`, `parser_name`, `archive`) |
| `entries.query_archives()`, `entries.iter_archives()` | `POST /entries/archive/query`, `entries:read` | JSON: `owner`, `query`, `pagination`, `required` | `200` with `pagination` and `data` |
| `entries.download_archive()` | `GET /entries/{entry_id}/archive/download`, `entries:read` | None | `200` with the archive JSON |
| `entries.download_archives()` | `POST /entries/archive/download/query`, `entries:read` | JSON: `owner`, `query`, `required`, `files` | `200` with a zip (not paged) |

NOMAD's default for `required` is the whole archive (`"*"`). The SDK makes `required`
a required argument for archive reads.

**Not used:** the GET twins of the searches (`GET /entries`, `/entries/archive`,
`/entries/rawdir`, `/entries/raw`, `/entries/archive/download`), the legacy
`POST /entries/edit_v0`, the experimental `GET /entries/export`, and
`POST /entries/{entry_id}/edit`.

## Datasets { #datasets-rest }

| SDK method | REST route and scope | Inputs | Success |
| --- | --- | --- | --- |
| `datasets.list()` | `GET /datasets`, `datasets:read` | Query: `dataset_id`, `dataset_name`, `user_id`, `dataset_type`, `doi`, `prefix`, paging | `200` with `pagination` and `data` |
| `datasets.get()` | `GET /datasets/{dataset_id}`, `datasets:read` | Path ID | `200` with `dataset_id` and `data` |
| `datasets.create()` | `POST /datasets`, `datasets:write` | JSON `DatasetCreate`: `dataset_name`, `dataset_type`, `entries`, `query` | `200` with the new dataset |
| `datasets.delete()` | `DELETE /datasets/{dataset_id}`, `datasets:delete` | Path ID | `200` with the deleted dataset |
| `datasets.assign_doi()` | `POST /datasets/{dataset_id}/action/doi`, `datasets:assign_doi` | Path ID | `200` with the dataset and its DOI |

Entries join a dataset through their `datasets` metadata:
`POST /entries/edit` with `{"metadata": {"datasets": {"add": [dataset_id]}}}`.

## Structures, suggestions, search quantities { #discovery-rest }

| SDK method | REST route and scope | Inputs | Success |
| --- | --- | --- | --- |
| `entries.get_system()`, `download_system()` | `GET /systems/{entry_id}`, `systems:read` | Query: `path`, `format` (`cif`, `xyz`, `pdb`), `wrap_mode` (`original`, `wrap`, `unwrap`) | `200` with the file |
| `entries.get_suggestions()` | `POST /suggestions`, `suggestions:read` | Body: `quantities` (`name`, `size`), `input` | `200` with `{name: [{value, weight}]}` |
| `entries.search_quantities()` | `POST /apps/search-quantities`, `apps:read` | Body: `app_path`, `query` (`input`, `dtype`, `aggregatable`), `pagination` | `200` with a list of `SearchQuantity` |

## Deployment information { #info-rest }

| SDK method | REST route and scope | Inputs | Success |
| --- | --- | --- | --- |
| `info.get()` | `GET /info`, `info:read` | — | `200` with `version`, `deployment`, `oasis`, `parsers`, `metainfo_packages`, `codes`, `normalizers`, `plugin_entry_points`, `plugin_packages`, `statistics` |

## Schemas { #metainfo-rest }

| SDK method | REST route and scope | Inputs | Success |
| --- | --- | --- | --- |
| `metainfo.get_schema()` | `GET /schemas/{schema_id}`, `schemas:read` | Path: a full class name (optionally `@<definition_id>`); query: `format`, `unit_value`, `section_subtypes`, `property_subtypes` | `200` with the JSON Schema; `404` raises `SchemaNotFoundError` |
| `metainfo.get_package()` | `GET /metainfo/{definition_id}`, `metainfo:read` | Path: a 40-character section definition ID | `200` with `entry_id`, `upload_id`, `snapshot_package_id`, `snapshot_section_id`, `snapshot_section_ids`, `data` |

Writing schemas and entries uses the raw-file routes: the SDK writes an archive file and
uploads it, then reads the entry NOMAD made from it.

| SDK object call | REST requests | Scope |
| --- | --- | --- |
| `project.schemas.create(...)`, `project.schemas.upload(path)` | `PUT /uploads/{upload_id}/raw/{folder}` (file `*.archive.json`/`*.archive.yaml` with `definitions`), wait via `GET /uploads/{upload_id}`, then `GET /entries/{entry_id}` for `process_status` and `processing_errors` | `uploads:write`, `uploads:read`, `entries:read` |
| `Entry.create(...)`, `project.create_entry(...)` | The same, with a file holding `data` (and `definitions` for `schema="embed"`) | as above |
| `entry.save_changes()` | `GET /uploads/{upload_id}/raw/{mainfile}`, then the same upload and checks | as above |
| `package.status()` | `GET /entries/{entry_id}` of the schema file's entry | `entries:read` |

## Statuses

| Status | SDK handling |
| --- | --- |
| `200` | The typed result, or `InvalidResponseError` if the reply cannot be read |
| `400`, `409`, `422` | `UploadRequestError` (uploads and raw writes), `EntryRequestError` (entries), or `DatasetRequestError` (datasets) |
| `401` | `ClientAuthenticationError` |
| `403` | `AuthorizationError` |
| `404` | `UploadNotFoundError`, `RawFileNotFoundError`, `EntryNotFoundError`, `DatasetNotFoundError`, or `DefinitionNotFoundError` |
| `429` | `RateLimitError` |
| `5xx` after a write | `DataWriteOutcomeUnknownError`; never retried |
