# Upload and process data

Use `client.uploads` to put files into NOMAD and manage the resulting upload. An
upload is the container for your files, its members, and its publication state;
the NOMAD web interface calls it a *project*. After an upload receives files,
NOMAD processes them: parsers find the files they recognise and create entries.

Each example opens its own client. Set `NOMAD_PAT` to a token from your
deployment. The examples use NOMAD Central by default. For an Oasis, set the
[endpoint on your credential](../identity/sign-in.md#connect-to-an-oasis).

| Action | Required scope |
| --- | --- |
| Create an upload, edit its metadata, delete it | `uploads:write` |
| List uploads, look one up, list its entries, wait for processing | `uploads:read` |
| Reprocess or stop processing | `uploads:process` |
| Publish, or lift an embargo | `uploads:publish` |
| Export an upload as a bundle | `uploads:export` |
| Import a bundle (administrators) | `uploads:import` |

## Example data

The examples upload a small VASP geometry optimisation of silicon. The files are
short stand-ins in the real formats:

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

NOMAD's VASP parser recognises `vasprun.xml` as a *mainfile*, so it becomes one
entry. `INCAR`, `POSCAR`, and `KPOINTS` are kept as raw files next to it.

## Create an upload from files

Replace the example paths with your own files. `create()` streams each file to
NOMAD, so large files do not fill memory. Zip and tar files are extracted by NOMAD;
the SDK first checks them for unsafe member paths.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_create"
```

The example prints `UP2 Si PBE relaxation PENDING`. Processing starts after the
request returns, so a new upload is usually `PENDING`.

## Wait for processing

`wait()` returns a poller. `result(timeout=...)` checks the upload with growing
intervals, from 2 s up to 15 s, until processing ends.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_wait"
```

The example prints `SUCCESS True`. If the time runs out, `result()` raises
`ProcessingTimeoutError`; processing continues on NOMAD, and `error.last` holds the
last snapshot. A failed run ends with `process_status == "FAILURE"`, and the upload's
`errors` list explains why.

## List your uploads

Filters use NOMAD's REST names, such as `is_published`, `roles`, `upload_name`, and
`process_status`. The listing is lazy: requests happen while you iterate.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_list"
```

The example prints `UP1 Si PBE relaxation 1 entries`.

## Look up one upload

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_get"
```

The example prints `Si PBE relaxation | published: False | license: CC BY 4.0`. See
the [`Upload` fields](api.md#upload-model) for everything an upload reports.

## List an upload's entries

Each entry comes from one mainfile. The listing reports each entry's processing
state, so you can find files that failed to parse.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_entries"
```

The example prints `E_relax relax/vasprun.xml parsers/vasp SUCCESS`. Use
[Entries and metadata](entries.md) to search entries across uploads.

## Edit metadata and members

`metadata` uses NOMAD's edit format: a plain value sets a field, and
`{"add": [...]}` or `{"remove": [...]}` changes a list such as `coauthors`. Pass
`verify_only=True` first to let NOMAD check the change without applying it.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_edit"
```

The example prints `Si PBE relaxation (520 eV) ('bob-user-id',)`. Use
[Accounts and users](../identity/users.md) to find user IDs.

## Reprocess an upload

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_reprocess"
```

The example prints `started: PENDING` and `finished: SUCCESS`. NOMAD only
reprocesses a published upload for administrators.

## Stop processing

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_stop"
```

The example prints `FAILURE - Process stopped by the user`.

## Publish

!!! warning "Publishing cannot be undone"
    After publishing, the upload's files are read-only. Only the embargo and DOI
    actions remain. An embargo of 1 to 36 months keeps the data visible only to the
    upload's members until it ends.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_publish"
```

The example prints `published: True | embargo: 6 months`.

`create(publish_directly=True)` asks NOMAD to publish automatically after
processing. NOMAD's route checks only `uploads:write`, so the SDK also requires
`uploads:publish` before it sends the request:

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_publish_directly"
```

The client refuses without sending a request:
`uploads.create_published requires scopes outside this client's policy: uploads:publish.`

## Lift an embargo

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_lift_embargo"
```

The example prints `embargo: False`. The upload's entries become public.

## Delete an upload

NOMAD deletes only uploads that are unpublished and not processing. Otherwise it
answers `400`, raised as `UploadRequestError`.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_delete"
```

The example prints `UP2 DELETED`.

## Export an upload as a bundle

A bundle is a zip of an upload for moving it to another NOMAD deployment, for example
from an Oasis to NOMAD Central. It contains the raw files, the archive files, dataset
references, and optionally the schemas. The include options default to the
deployment's settings.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_bundle_export"
```

The example prints the first files of the bundle:
`['bundle_info.json', 'raw/relax/INCAR', 'raw/relax/KPOINTS']`.

## Import a bundle (administrators)

NOMAD restricts bundle import to administrators and Oasis administrators. Only
`embargo_length` may be changed by other users, so the SDK sends nothing else.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_bundle_import"
```

The example prints `UP2 Si PBE relaxation (imported) SUCCESS`.

!!! note "Uncertain writes"
    If the connection fails after a write was sent, the SDK raises
    `DataWriteOutcomeUnknownError` and does not retry. Look the upload up with
    `get()` before writing again.

See the [upload operations reference](api.md#upload-operations) and the
[REST mapping](rest.md#uploads-rest).
