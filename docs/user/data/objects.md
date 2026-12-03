# How data objects work

The SDK gives you NOMAD's data as connected Python objects. You create a
**project** or an **entry** by its ID, walk to its **files**, **entries**, and archive
data, and read or change its **metadata**, without handling pages or REST bodies
yourself. Each object knows how to reach the next one, so code reads like the NOMAD web
interface: project → folder → file → entry → metadata.

The operation groups (`client.uploads`, `client.raw`, `client.entries`, …) are still
there and do the work underneath. Every example below shows the matching operation in
its last tab, **Operation**; use it when you need a REST option the objects do not
offer. See also [How objects relate to the operations](#objects-and-operations).

The examples use project `UP1` ("Si PBE relaxation") with one entry, `E_relax`, from
[Upload and process data](upload.md#example-data).

| Action | Required scope |
| --- | --- |
| Open or list projects, list a project's entries | `uploads:read` |
| Create a project | `uploads:write` |
| Reprocess a project | `uploads:process` |
| Read entry metadata | `entries:read` |
| Save metadata changes | `entries:write` |

!!! info "Where each object is covered"
    This page explains how the objects work and covers projects, entries, and entry
    metadata. [Raw files](raw-files.md) covers folders and files,
    [Navigate archive data](archive-objects.md) the archive sections, and the
    [overview](index.md#crud) lists create, read, update, and delete for every object.

## Before you start { #setup }

Short IDs in the examples are readable CI fixtures. NOMAD generates real project and
entry IDs; see [Identifiers, names, and paths](identifiers.md).

Every example on this page runs after these lines. Set `NOMAD_PAT` to a token from
your deployment.

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_setup"
```

Close the client with `client.close()` when you are done, or use
`with NomadClient(...) as client:`. Tabs in the examples are **equivalent ways** to
do the same thing.

## Two ways to reach the same object { #two-ways }

Create objects from their class, with the client as a keyword, or reach them by
chaining from the client. Both give **the same object**:

=== "Constructors"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_two_ways_constructor"
    ```

    The style this guide uses. The class names what you hold, and `client=` says which
    deployment and credential it uses.

=== "Chained from the client"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_two_ways_chained"
    ```

    Everything starts at `client.data`: handy in interactive work, where tab completion
    shows what is available.

=== "Same object"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_two_ways_same"
    ```

    Prints `True` and `True`.

| Constructor | Chained | Gives |
| --- | --- | --- |
| `Data(client=client)` | `client.data` | All data objects of the client |
| `Project(project_id, client=client)` | `client.data.project(project_id)` | A project |
| `Project.create(client=client, name=…, files=…)` | `client.data.create_project(name=…, files=…)` | A new project |
| `Project.list(client=client)` | `client.data.projects()` | Your projects |
| `Entry(entry_id, client=client)` | `client.data.entry(entry_id)` | An entry |
| `Entry.get(entry_id, client=client, schema=ELNSample)` | `client.data.entry(entry_id).data_as_model(ELNSample)` | The same entry, `data` checked and typed |
| `Entry.create(project=project, data=…, file_name=…, schema=…)` | `project.create_entry(…, file_name=…, schema=…)` | A new entry from your data |
| `Entries(client=client)`, `Entries(client=client, owner="public")` | `client.data.entries`, `client.data.search(owner="public")` | A search |
| `Dataset("DS1", client=client)`, `Dataset.create(client=client, name=…)` | `client.data.datasets["DS1"]`, `client.data.datasets.create(…)` | A dataset |
| `Datasets(client=client)` | `client.data.datasets` | Your datasets |

Constructors take every [accepted form](api.md#accepted-inputs) of the ID: a string, a
`nomad:` reference, a record from an operation, or an object, which also rebinds it to
another client ([see below](#rebind)). Files and archive sections have no constructor:
they are reached from their project or entry, because a path only means something
inside one.

## How the objects connect { #object-chain }

```mermaid
flowchart LR
    data["Project(…), Entry(…), Entries(…)<br/>or client.data"] -- "by ID, create, list, search" --> project["Project<br/>(REST: upload)"]
    data -- "entry(), resolve()" --> entry
    project -- ".files, [path]" --> folder["RawDir / RawFile"]
    folder -- ".entry" --> entry
    project -- ".entries, iterate" --> entry["Entry"]
    entry -- ".project" --> project
    entry -- ".folder" --> folder
    entry -- ".metadata" --> metadata["EntryMetadata"]
    entry -- ".run, .results,<br/>.workflow2, .data" --> section["Section / SectionList"]
    section -- "reference.resolve()" --> section
```

| Object | What it represents | Get it from |
| --- | --- | --- |
| `Data` | All data objects of one client | `Data(client=client)`, `client.data` |
| `Project` | A NOMAD project, called *upload* in the REST API | `Project(project_id, client=client)`, `Project.list(client=client)`, `Project.create(client=client, ...)`, `entry.project` |
| `RawDir`, `RawFile` | A folder or file in a project | `project["relax/POSCAR"]`, `project.files`, `entry.folder`; see [Raw files](raw-files.md) |
| `Entry` | One result NOMAD parsed from a mainfile | `Entry(entry_id, client=client)`, `project.entries`, `file.entry`, `Entries(client=client)`, a reference |
| `EntryMetadata` | The entry's searchable summary; a few fields can be edited | `entry.metadata` |
| `Section`, `SectionList` | Parts of the entry's archive; see [Navigate archive data](archive-objects.md) | `entry.run`, `entry.results`, `entry.workflow2`, `entry.data`, a reference |

Three rules hold for all objects:

- **Lazy.** Creating an object sends no request. The first use of a property that needs
  data, such as `project.name` or `entry.metadata`, reads it once. `refresh()` reads it
  again. Printing an object never sends a request.
- **One object per ID.** Within one client, `Project(project_id, client=client)` always
  returns the same project object, wherever you got it from: `entry.project is project`
  and `Project(project_id, client=client) is client.data.project(project_id)` are `True`.
- **Keys, not credentials.** An object holds its IDs and belongs to the client that
  made it. To use it with another client, pass it to that client (see
  [Use an object with another client](#rebind)). Objects cannot be pickled; send their
  [reference](#references) instead.

## Projects

### Open a project { #open-project }

`Project(…)` returns the project at once. Its metadata is read when you first need it.

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_open_project"
```

The example prints:

```text
<Project UP1>
Si PBE relaxation
<Project 'Si PBE relaxation' UP1 · 1 entries · SUCCESS · unpublished>
```

Only one request was sent: the first `print` shows just the ID, because nothing has
been read yet. `project.metadata` is the full [`Upload`](api.md#upload-model) record:
members, license, embargo, processing state, and publication.

A project can be named in several ways. All give the same object:

=== "ID"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_project_by_id"
    ```

    The upload ID, as shown in the web interface and in URLs.

=== "Reference"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_project_by_reference"
    ```

    A [reference](#references) string saved earlier or received from another script.

=== "Upload record"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_project_by_record"
    ```

    An `Upload` returned by an operation; its data is reused, so no extra request.

=== "From an entry"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_project_by_entry"
    ```

    The project an entry belongs to.

### List your projects { #list-projects }

=== "Filter"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_list_projects"
    ```

    Prints `UP1 Si PBE relaxation SUCCESS`. `published=False` keeps only unpublished
    projects; `published=True` only published ones.

=== "Limit"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_list_projects_limit"
    ```

    Prints `3`: `UP1` and the two published example projects. `limit` stops after that
    many projects.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_list_projects_operation"
    ```

    `client.uploads.list()` takes every REST filter, such as `roles` or `upload_name`.

Projects are fetched page by page while you iterate. Each project already carries its
metadata from the listing, so reading it sends no further request.

### Create a project from files { #create-project }

`create_project()` sends your files, then waits until NOMAD has processed them. NOMAD
extracts `.zip` and `.tar` files on arrival. This example sends the VASP relaxation
from the example data:

=== "relax/INCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/INCAR"
    ```

=== "relax/KPOINTS"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/KPOINTS"
    ```

=== "relax/POSCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/POSCAR"
    ```

=== "Wait for processing"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_create_project"
    ```

    Prints `UP2 SUCCESS`.

=== "Return at once"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_create_project_no_wait"
    ```

    Prints `PENDING`, then `SUCCESS`. Useful when you start several projects and
    wait for them later.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_create_project_operation"
    ```

    Prints `UP2 SUCCESS`. `client.uploads.create()` also offers `publish_directly`.

| Argument | Meaning |
| --- | --- |
| `name` | The project name shown in NOMAD |
| `files` | Local files or archives to send |
| `embargo_months` | Embargo applied when the project is published, 0 to 36 months |
| `wait` | `True` (default) waits for processing; `False` returns at once |
| `timeout` | Seconds to wait before `ProcessingTimeoutError` |

If the connection fails after the files were sent, `DataWriteOutcomeUnknownError` is
raised: the project may exist, so list your projects before you try again.

### Follow processing { #processing }

| Method | What it does |
| --- | --- |
| `project.wait_until_processed(timeout=600)` | Waits until NOMAD is idle for this project |
| `project.reprocess(wait=True, timeout=600)` | Asks NOMAD to parse the files again (`uploads:process`) |
| `project.refresh()` | Reads the project's metadata again |

All three return the project, so they chain:

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_reprocess"
```

The example prints `SUCCESS`.

## Entries

### Walk from a project to its entries { #entries }

=== "`project.entries`"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entries"
    ```

    Prints `entries: 1`, `E_relax relax/vasprun.xml`, and `True`. `len()` asks
    NOMAD for the count only.

=== "Iterate the project"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entries_iterate_project"
    ```

    Prints `E_relax relax/vasprun.xml`.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entries_operation"
    ```

    Returns `UploadEntry` records with processing details for each entry.

`entry.mainfile` comes from the listing, so it costs no extra request.

### Name one entry { #entry-forms }

All forms give the same `Entry` object:

=== "ID"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entry_by_id"
    ```

=== "In a project"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entry_in_project"
    ```

    Picks one entry without listing the others.

=== "Reference"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entry_by_reference"
    ```

=== "From its mainfile"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_entry_by_mainfile"
    ```

    See [Go between files and entries](raw-files.md#files-and-entries).

### Read entry metadata { #metadata }

`entry.metadata` reads the entry's metadata once. The field names are NOMAD's
metadata names, as in [Entries and metadata](entries.md).

=== "Attributes"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_metadata"
    ```

    Prints `relax/vasprun.xml parsers/vasp`. Tab completion lists the fields NOMAD
    returned.

=== "Keys"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_metadata_key"
    ```

    Prints `Si2`. Keys work for every field, also nested dictionaries such as
    `results`.

=== "Plain dictionary"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_metadata_rest"
    ```

    Prints `['comment', 'entry_create_time', 'entry_id']`.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_metadata_operation_rest_json"
    ```

    `client.entries.get()` also takes `include` and `exclude` to limit the fields.

### Edit entry metadata { #edit-metadata }

`comment`, `references`, and `external_id` can be changed by assignment. Changes stay
local until you call `save_changes()`.

=== "Save"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_edit_metadata"
    ```

    Prints the pending change, then `Converged: forces below 0.01 eV/Å` and `{}`.

=== "Check first"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_edit_metadata_verify"
    ```

    Prints `{'comment': 'Converged'}`: NOMAD accepted the change, but nothing was
    stored, and the change is still pending.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_edit_metadata_operation_rest_json"
    ```

    Prints `Converged`. `client.entries.edit()` can also select entries with a
    `query`, to edit many at once.

- `unsaved_changes` shows what will be sent.
- `save_changes()` sends one `POST /entries/edit` for this entry, reads the metadata
  again, and returns the new metadata.
- Assigning any other field raises `AttributeError`. Project-level fields, such as the
  name or coauthors, belong to the project; see [Upload and process data](upload.md).

## References { #references }

A reference is a short string that names a project or an entry by its IDs. Store it in
a file or database, pass it to a job, or log it; any client on the same deployment can
turn it back into the object.

| Reference | Names |
| --- | --- |
| `nomad:/uploads/UP1` | Project `UP1` |
| `nomad:/uploads/UP1/archive/E_relax` | Entry `E_relax` in project `UP1` |
| `/uploads/UP1/archive/E_relax` | The same entry, in the form NOMAD uses inside archives |

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_references"
```

The example prints `nomad:/uploads/UP1/archive/E_relax`. To turn it back into an
object:

=== "`resolve()`"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_resolve"
    ```

    Prints `relax/vasprun.xml`.

=== "Entry constructor"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_resolve_call"
    ```

    `Entry(…)` accepts references to entries; `Project(…)` references to projects.

=== "NOMAD's form"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_resolve_nomad_form"
    ```

    The form found in archive data, without `nomad:`.

`Data(client=client).resolve()` returns a project, entry, or section, whatever the
reference names; the constructors check that it names their kind. References carry no token
and no deployment address: resolve them with a client for the deployment that issued
them. A reference into an archive section, such as
`nomad:/uploads/UP1/archive/E_relax#/run/0/system/1`, resolves to that section; see
[Portable references](archive-objects.md#portable-references).

## Use an object with another client { #rebind }

Pass an object to another client to get the same project or entry, bound to that
client and its credential. Only the IDs are carried over.

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_rebind"
```

The example prints `UP1 False`: same ID, a different object, because it belongs to the
other client. Rebinding to a client for a different deployment raises `ValueError`,
because IDs are only valid where they were issued.

## Long sessions { #long-sessions }

Objects keep what they read, so a notebook open for hours still shows the deployment
and schemas as they were when first read. Refresh when something may have changed on
the server, such as a plugin installed on the Oasis or a schema file published again.

=== "Everything the client read"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_refresh_all"
    ```

    Output:

    ```text
    2.0.1
    2.0.1
    ```

    `data.refresh()` sends no request itself: the deployment (`/info`), every `Schema`
    and `SchemaPackage`, and the classes read from projects' schema files are read again
    on their next use. Projects, entries and datasets keep their data, so unsaved changes
    to an entry are never lost; refresh those one by one.

=== "One object"

    ```python
    --8<-- "tests/snippets/data/test_objects_guide.py:objects_refresh_one"
    ```

    Output:

    ```text
    just now
    relax/vasprun.xml
    ```

    `Deployment`, `Project`, `Entry` and `Dataset` read again at once; `Schema`,
    `SchemaPackage` and `RawDir` forget and read again on their next use.
    `describe()` of the deployment and of a schema package shows when it was read.

## How objects relate to the operations { #objects-and-operations }

Every object method calls one documented operation.

| Object call | Operation it uses | REST route |
| --- | --- | --- |
| `Project.create(client=…, …)` | `uploads.create()`, then `uploads.wait()` | `POST /uploads`, `GET /uploads/{upload_id}` |
| `Project.list(client=…)` | `uploads.list()` | `GET /uploads` |
| `project.metadata`, `project.refresh()` | `uploads.get()` | `GET /uploads/{upload_id}` |
| `project.wait_until_processed()` | `uploads.wait()` | `GET /uploads/{upload_id}` |
| `project.reprocess()` | `uploads.begin_process()` | `POST /uploads/{upload_id}/action/process` |
| `project.entries`, `len(project.entries)` | `uploads.list_entries()` | `GET /uploads/{upload_id}/entries` |
| `project["path"]`, iterating a folder | `raw.get_rawdir()`, `raw.list_dir()` | `GET /uploads/{upload_id}/rawdir/{path}` |
| `file.read_bytes()`, `file.read_text()`, `file.download_file()` | `raw.read_bytes()`, `raw.download()` | `GET /uploads/{upload_id}/raw/{path}` |
| `folder.download_folder()` | `raw.download(compress=True)`; `raw.download_upload()` for the top folder | `GET /uploads/{upload_id}/raw/{path}`, `GET /uploads/{upload_id}/raw` |
| `folder.upload_files()` | `raw.upload_files()` | `PUT /uploads/{upload_id}/raw/{path}` |
| `folder.create_folder()` | `raw.create_dir()` | `POST /uploads/{upload_id}/raw-create-dir/{path}` |
| `file.delete_file()`, `folder.delete_folder()` | `raw.delete()` | `DELETE /uploads/{upload_id}/raw/{path}` |
| `entry.metadata`, `entry.refresh()` | `entries.get()` | `GET /entries/{entry_id}` |
| `metadata.save_changes()` | `entries.edit(entries=[entry_id])` | `POST /entries/edit` |

## Related

- [Python API: data objects](api.md#data-objects)
- [Raw files](raw-files.md) for folders and files
- [Upload and process data](upload.md) for every project option
- [Entries and metadata](entries.md) for searches across projects
