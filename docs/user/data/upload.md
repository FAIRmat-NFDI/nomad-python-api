# Upload and process data

Uploading puts your files into NOMAD as a **project** (called an *upload* in the
REST API): the container for your files, its members, and its publication state.
After a project receives files, NOMAD processes them: parsers find the files they
recognise and create entries.

You can work with projects as objects (`Project(…, client=client)`, see
[How data objects work](objects.md)) or through `client.uploads`, which mirrors
NOMAD's `/uploads` REST operations one to one. Most examples show both as tabs; the
**Operation** tabs offer every REST option.

The examples use NOMAD Central by default. For an Oasis, set the
[endpoint on your credential](../identity/sign-in.md#connect-to-an-oasis).

| Action | Required scope |
| --- | --- |
| Create an upload, edit its metadata, delete it | `uploads:write` |
| List uploads, look one up, list its entries, wait for processing | `uploads:read` |
| Reprocess or stop processing | `uploads:process` |
| Publish, or lift an embargo | `uploads:publish` |
| Export an upload as a bundle | `uploads:export` |
| Import a bundle (administrators) | `uploads:import` |

## Before you start { #setup }

Short IDs in the examples are CI fixtures; NOMAD generates real resource IDs. See
[Identifiers, names, and paths](identifiers.md).

Every example on this page runs after these lines. Set `NOMAD_PAT` to a token from
your deployment.

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_setup"
```

Close the client with `client.close()` when you are done, or use
`with NomadClient(...) as client:`.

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
entry. `INCAR`, `POSCAR`, and `KPOINTS` are kept as raw files next to it. The
project that already exists in the examples is `UP1` with entry `E_relax`; new
projects get `UP2`.

## Name an upload { #upload-forms }

Every `client.uploads` method takes the upload as `upload=`. All forms below name
the same upload, so pass whatever you already have:

=== "ID"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_form_id"
    ```

    The upload ID from the web interface, a URL, or a listing.

=== "Reference"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_form_reference"
    ```

    A [reference](objects.md#references) string, for example from `project.reference`.

=== "Upload record"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_form_record"
    ```

    Any `Upload` returned by another operation.

=== "Project object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_form_project"
    ```

    A `Project` object.

=== "Mapping"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_form_dict"
    ```

    A REST-shaped dictionary with `upload_id`, for example from JSON you stored.

An entry reference (`nomad:/uploads/UP1/archive/E_relax`) is refused here, because it
names an entry, not an upload.

## Create an upload from files { #create }

Replace the example paths with your own files. Files are streamed to NOMAD, so large
files do not fill memory. Zip and tar files are extracted by NOMAD; the SDK first
checks them for unsafe member paths.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_create_object"
    ```

    Prints `UP2 Si PBE relaxation SUCCESS`. `create_project()` waits until NOMAD has
    processed the files.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_create"
    ```

    Prints `UP2 Si PBE relaxation PENDING`. The request returns before processing
    starts; [wait](#wait-for-processing) afterwards.

=== "With an embargo"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_create_embargo"
    ```

    Prints `UP2 PENDING`. `embargo_length` (0 to 36 months) applies once the upload
    is published.

## Wait for processing { #wait-for-processing }

`wait()` returns a poller. `result(timeout=...)` checks the upload with growing
intervals, from 2 s up to 15 s, until processing ends.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_wait_object"
    ```

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_wait"
    ```

=== "When time runs out"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_wait_timeout"
    ```

    Prints `still PENDING - check again later`. Processing continues on NOMAD;
    `error.last` holds the last snapshot.

The first two print `SUCCESS True`. A failed run ends with
`process_status == "FAILURE"`, and the upload's `errors` list explains why.

## List your uploads { #list }

=== "Objects"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_list_object"
    ```

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_list"
    ```

    Filters use NOMAD's REST names, such as `is_published`, `roles`, `upload_name`,
    and `process_status`.

=== "Page by page"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_list_pages"
    ```

    Prints `total: 3 | on this page: 3`. `pages()` gives the raw pages with their
    `pagination` information.

The first two print `UP1 Si PBE relaxation 1 entries`. Listings are lazy: requests
happen while you iterate.

## Look up one upload { #get }

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_get_object"
    ```

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_get"
    ```

    `upload=` takes any of the [forms above](#upload-forms).

Both print `Si PBE relaxation | published: False | license: CC BY 4.0`. See the
[`Upload` fields](api.md#upload-model) for everything an upload reports.

## List an upload's entries { #entries }

Each entry comes from one mainfile. The listing reports each entry's processing
state, so you can find files that failed to parse.

=== "Objects"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_entries_object"
    ```

    Prints `E_relax relax/vasprun.xml`; each item is an `Entry` object.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_entries"
    ```

    Prints `E_relax relax/vasprun.xml parsers/vasp SUCCESS`.

=== "One entry"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_entry_one"
    ```

    Prints `relax/vasprun.xml SUCCESS`. `entry_id=` also takes an `Entry` or an entry
    reference.

Use [Entries and metadata](entries.md) to search entries across uploads.

## Edit metadata and members { #edit-metadata-and-members }

`metadata` uses NOMAD's edit format. Use [Accounts and users](../identity/users.md) to
find user IDs.

=== "Rename (object)"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_rename_object"
    ```

    Prints `Si PBE relaxation (520 eV)`. `project.rename()` changes the name only.


=== "REST JSON: set a field"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_edit_set_rest_json"
    ```

    Prints `Si PBE relaxation (520 eV)`. A plain value replaces the field.

=== "REST JSON: add to a list"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_edit_add_rest_json"
    ```

    Prints `('bob-user-id',)`. `{"add": [...]}` extends lists such as `coauthors`,
    `reviewers`, or `references`.

=== "REST JSON: remove from a list"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_edit_remove_rest_json"
    ```

    Prints `()`.

=== "Check only"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_edit_verify"
    ```

    Prints `Si PBE relaxation`: NOMAD validated the change but stored nothing.
    Useful before large or shared changes.

## Reprocess an upload { #reprocess }

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_reprocess_object"
    ```

    Prints `finished: SUCCESS`.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_reprocess"
    ```

    Prints `started: PENDING` and `finished: SUCCESS`.

NOMAD only reprocesses a published upload for administrators.

## Stop processing { #stop }

=== "Upload ID"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_stop"
    ```

    Prints `FAILURE - Process stopped by the user`.

=== "Project object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_stop_project"
    ```

    Prints `FAILURE`.

## Publish { #publish }

!!! warning "Publishing cannot be undone"
    After publishing, the upload's files are read-only. Only the embargo and DOI
    actions remain. An embargo of 1 to 36 months keeps the data visible only to the
    upload's members until it ends.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_publish_object"
    ```

    Prints `<Project 'Si PBE relaxation' UP1 · 1 entries · SUCCESS · published>`. `confirm=True`
    is required, because publishing cannot be undone; the call waits until NOMAD has published.

=== "Object without `confirm`"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_publish_confirm"
    ```

    Prints `Publishing UP1 cannot be undone: its files become read-only. Pass confirm=True.`

=== "Publish now"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_publish"
    ```

    Prints `published: True | embargo: False`.

=== "With an embargo"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_publish_embargo"
    ```

    Prints `published: True | embargo: 6 months`.

=== "Publish when processed"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_publish_directly_ok"
    ```

    Prints `UP2 PENDING`. NOMAD publishes automatically once processing succeeds.

NOMAD's route for `publish_directly` checks only `uploads:write`, so the SDK also
requires `uploads:publish` before it sends the request:

```python
--8<-- "tests/snippets/data/test_upload_data.py:upload_publish_directly"
```

The client refuses without sending a request:
`uploads.create_published requires scopes outside this client's policy: uploads:publish.`

## Lift an embargo { #lift-embargo }

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_lift_embargo_object"
    ```

    `confirm=True` is required: the data becomes public at once.

=== "Upload ID"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_lift_embargo"
    ```

=== "Project object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_lift_embargo_project"
    ```

All print `embargo: False`. The upload's entries become public.

## Delete an upload { #delete }

NOMAD deletes only uploads that are unpublished and not processing. Otherwise it
answers `400`, raised as `UploadRequestError`.

=== "Object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_delete_object"
    ```

    Prints `UP2 DELETED`. `confirm=True` is required.

=== "Upload ID"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_delete"
    ```

=== "Upload record"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_delete_record"
    ```

=== "Project object"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_delete_project"
    ```

All print `UP2 DELETED`.

## Export an upload as a bundle { #bundle-export }

A bundle is a zip of an upload for moving it to another NOMAD deployment, for example
from an Oasis to NOMAD Central. It contains the raw files, the archive files, dataset
references, and optionally the schemas.

=== "Deployment defaults"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_bundle_export"
    ```

=== "Choose the content"

    ```python
    --8<-- "tests/snippets/data/test_upload_data.py:upload_bundle_export_choose"
    ```

    Each `include_*` option left out uses the deployment's setting.

Both print the first files of the bundle:
`['bundle_info.json', 'raw/relax/INCAR', 'raw/relax/KPOINTS']`.

## Import a bundle (administrators) { #bundle-import }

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
