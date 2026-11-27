# Upload operations (advanced)

`client.uploads` mirrors NOMAD's `/uploads` REST operations **one to one**: the same
routes, the same parameter names, the same response fields. Use it when you know the
REST API, build tools, or need an exact REST option. Most data work will use the data
objects built on top of these operations.

!!! note "Upload, project: same thing"
    NOMAD's REST API calls the container an **upload**; the NOMAD web interface calls it a
    **project**. This page uses the REST name, because the operations mirror REST.

## Example data

The examples use a small VASP geometry optimisation of silicon. The files are short
stand-ins in the real formats:

=== "vasprun.xml"

    ```xml
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/vasprun.xml"
    ```

=== "INCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/INCAR"
    ```

=== "POSCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/POSCAR"
    ```

=== "KPOINTS"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/KPOINTS"
    ```

NOMAD's VASP parser recognises `vasprun.xml` as a *mainfile*, so it becomes one entry.
`INCAR`, `POSCAR`, and `KPOINTS` are stored as raw files next to it.

## Create an upload and wait for processing

**Prerequisites:** `NOMAD_PAT` set to a PAT with `uploads:read` and `uploads:write`.

```python
--8<-- "tests/snippets/data/test_upload_operations.py:ops_create_and_wait"
```

**Expected output:**

```text
UP1 PENDING
SUCCESS 1 entries
vasprun.xml parsers/vasp SUCCESS
```

- `create(files=[...])` streams each file as multipart data. Memory use does not grow with
  file size.
- Processing runs on NOMAD after the request returns, so the first snapshot is usually
  `PENDING`.
- `wait(upload)` returns a poller. `result(timeout=...)` polls with growing intervals
  (2 s up to 15 s) until processing ends.

## Edit metadata, then publish

**Prerequisites:** the upload from above, and a PAT that also has `uploads:publish`.

```python
--8<-- "tests/snippets/data/test_upload_operations.py:ops_edit_and_publish"
```

**Expected output:**

```text
coauthors: ('bob-user-id',)
published: True embargo: 6 months
```

- `edit(..., verify_only=True)` asks NOMAD to validate the change without applying it. Use
  it before every real edit in scripts.
- The `metadata` mapping uses NOMAD's own edit format: `{"coauthors": {"add": [...]}}` adds
  coauthors, `{"upload_name": "..."}` sets a value.
- **Publishing cannot be undone.** After publishing, NOMAD keeps the files read-only. Only
  the embargo and DOI actions remain.

## Delete an unpublished upload

```python
--8<-- "tests/snippets/data/test_upload_operations.py:ops_delete"
```

**Expected output:** `deleted: UP2 DELETED`

NOMAD deletes only uploads that are unpublished and not processing. Otherwise it answers
`400`, which the SDK raises as `UploadRequestError`.

## Direct publishing needs the publish scope

`create(publish_directly=True)` asks NOMAD to publish automatically after processing.
NOMAD's route only checks `uploads:write`. The SDK also requires **`uploads:publish`**, so
a write-only token cannot publish by this route.

```python
--8<-- "tests/snippets/data/test_upload_operations.py:ops_publish_directly_guard"
```

The client refuses before sending any request:
`uploads.create_published requires scopes outside this client's policy: uploads:publish.`

## Operations reference

| SDK method | REST route | Scopes | Returns |
| --- | --- | --- | --- |
| `list(*, limit=None, extra_query=None, **filters)` | `GET /uploads` | `uploads:read` | Lazy `PagedList[Upload]` |
| `get(upload)` | `GET /uploads/{upload_id}` | `uploads:read` | `Upload` |
| `create(*, files=(), upload_name=None, embargo_length=None, publish_directly=False, overall_timeout=None, extra_query=None)` | `POST /uploads` | `uploads:write` (+ `uploads:publish` with `publish_directly`) | `Upload` |
| `edit(upload, *, metadata=None, verify_only=False, query=None, owner=None, entries=None, entries_key=None, extra_json=None)` | `POST /uploads/{upload_id}/edit` | `uploads:write` | `Upload` |
| `begin_process(upload)` | `POST /uploads/{upload_id}/action/process` | `uploads:process` | `UploadPoller` |
| `stop_processing(upload)` | `POST /uploads/{upload_id}/action/stop-processing` | `uploads:process` | `Upload` |
| `begin_publish(upload, *, embargo_length=None)` | `POST /uploads/{upload_id}/action/publish` | `uploads:publish` | `UploadPoller` |
| `lift_embargo(upload)` | `POST /uploads/{upload_id}/action/lift-embargo` | `uploads:publish` | `Upload` |
| `delete(upload)` | `DELETE /uploads/{upload_id}` | `uploads:write` | `Upload` |
| `wait(upload)` | `GET /uploads/{upload_id}` (polling) | `uploads:read` | `UploadPoller` |
| `list_entries(upload, *, limit=None, **paging)` | `GET /uploads/{upload_id}/entries` | `uploads:read` | Lazy `PagedList[UploadEntry]` |
| `get_entry(upload, entry_id)` | `GET /uploads/{upload_id}/entries/{entry_id}` | `uploads:read` | `UploadEntry` |

**Accepted inputs for `upload`:** an `Upload` object or an upload ID string.

**`list` filters** use the REST names: `roles`, `include_all`, `upload_id`, `doi`,
`upload_name`, `is_processing`, `is_published`, `process_status`, `is_owned`, plus paging
(`page_size`, `order_by`, `order`, `page_after_value`, `page`, `page_offset`). Any other
name raises `ValueError`. Oasis-specific query fields go in `extra_query`.

**Upload fields** (`Upload`) follow NOMAD's `UploadProcData`: `upload_id`, `upload_name`,
`main_author`, `coauthors`, `reviewers`, `writers`, `viewers` (each with `_groups`),
`published`, `publish_time`, `with_embargo`, `embargo_length`, `license`, `doi`, `entries`,
and the processing fields `process_status`, `process_running`, `current_process`,
`errors`, `warnings`, `complete_time`. Properties: `is_processing`, `succeeded`,
`failed`. Server file-system paths are never exposed.

### Options the SDK leaves out on purpose

| REST option | Why |
| --- | --- |
| `local_path` | Reads a file from the **server's** file system; administrators only |
| `Upload-Token` header | Legacy authentication; use a PAT |
| `to_central_nomad` (publish) | Deprecated by NOMAD; use upload transfers |
| `wait_for_processing` | Blocks the request on the server; the SDK's poller has bounded, explicit waits instead |

### Errors

| Error | When | What to do |
| --- | --- | --- |
| `UploadNotFoundError` (404) | The upload does not exist or is not visible to you | Check the ID and account |
| `UploadRequestError` (400/409/422) | NOMAD rejected the request for the upload's state, e.g. deleting a published upload | Check `process_status` and `published` |
| `DataWriteOutcomeUnknownError` | A write may have taken effect: connection lost after sending, server error, or an unreadable reply | Call `get(upload)` and check before writing again. Writes are never retried automatically |
| `ProcessingTimeoutError` | `result(timeout=...)` ran out of time | Processing continues on NOMAD. `error.last` holds the last snapshot; wait again later |
| `ScopeNotAllowedError` | The client's `enforced_scopes` lacks a required scope | Nothing was sent; adjust the client or use another one |
