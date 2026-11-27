# Work with data objects

`client.data` gives you NOMAD's data as connected Python objects. You start from a
**project**, walk to its **entries**, and read or change their **metadata**, without
handling IDs, pages, or REST bodies yourself. Each object knows how to reach the next
one, so code reads like the NOMAD web interface: project → entries → entry → metadata.

The operation groups (`client.uploads`, `client.entries`, …) are still there and do the
work underneath. Use them when you need a REST option the objects do not offer; see
[How objects relate to the operations](#objects-and-operations).

Each example opens its own client. Set `NOMAD_PAT` to a token from your deployment. The
examples use project `UP1` ("Si PBE relaxation") with one entry, `E_relax`, from
[Upload and process data](upload.md#example-data).

| Action | Required scope |
| --- | --- |
| Open or list projects, list a project's entries | `uploads:read` |
| Create a project | `uploads:write` |
| Reprocess a project | `uploads:process` |
| Read entry metadata | `entries:read` |
| Save metadata changes | `entries:write` |

!!! info "Growing with each release"
    This page covers projects, entries, and entry metadata. Raw-file trees, archive
    sections, queries, typed models, and administration follow on the same objects.

## How the objects connect { #object-chain }

```mermaid
flowchart LR
    data["client.data"] -- "project(), projects(),<br/>create_project()" --> project["Project<br/>(REST: upload)"]
    data -- "entry(), resolve()" --> entry
    project -- ".entries, iterate" --> entry["Entry"]
    entry -- ".project" --> project
    entry -- ".metadata" --> metadata["EntryMetadata"]
```

| Object | What it represents | Get it from |
| --- | --- | --- |
| `NomadData` | All data objects of one client | `client.data` |
| `Project` | A NOMAD project, called *upload* in the REST API | `client.data.project("UP1")`, `client.data.projects()`, `client.data.create_project(...)` |
| `Entry` | One result NOMAD parsed from a mainfile | `project.entries`, `client.data.entry("E_relax")`, a reference |
| `EntryMetadata` | The entry's searchable summary; a few fields can be edited | `entry.metadata` |

Three rules hold for all objects:

- **Lazy.** Creating an object sends no request. The first use of a property that needs
  data, such as `project.name` or `entry.metadata`, reads it once. `refresh()` reads it
  again. Printing an object never sends a request.
- **One object per ID.** Within one client, `client.data.project("UP1")` always returns
  the same object, wherever you got it from. `entry.project is project` is `True`.
- **Keys, not credentials.** An object holds its IDs and belongs to the client that
  made it. To use it with another client, pass it to that client (see
  [Use an object with another client](#rebind)). Objects cannot be pickled; send their
  [reference](#references) instead.

## Projects

### Open a project

`project(id)` returns the project at once. Its metadata is read when you first need it.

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

### List your projects

`projects()` iterates your projects, page by page. `published=False` keeps only
unpublished ones; `limit` stops after that many.

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_list_projects"
```

The example prints `UP1 Si PBE relaxation SUCCESS`. Each project already carries its
metadata from the listing, so reading it sends no further request.

### Create a project from files

`create_project()` sends your files, then waits until NOMAD has processed them. NOMAD
extracts `.zip` and `.tar` files on arrival. This example uses the VASP relaxation from
the example data:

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

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_create_project"
```

The example prints `UP2 SUCCESS`.

| Argument | Meaning |
| --- | --- |
| `name` | The project name shown in NOMAD |
| `files` | Local files or archives to send |
| `embargo_months` | Embargo applied when the project is published, 0 to 36 months |
| `wait` | `True` (default) waits for processing; `False` returns at once |
| `timeout` | Seconds to wait before `ProcessingTimeoutError` |

With `wait=False`, call `project.wait_until_processed(timeout=600)` later. If the
connection fails after the files were sent, `DataWriteOutcomeUnknownError` is raised:
the project may exist, so list your projects before you try again.

### Follow processing

| Method | What it does |
| --- | --- |
| `project.wait_until_processed(timeout=600)` | Waits until NOMAD is idle for this project |
| `project.reprocess(wait=True, timeout=600)` | Asks NOMAD to parse the files again (`uploads:process`) |
| `project.refresh()` | Reads the project's metadata again |

All three return the project, so they can be chained:
`client.data.project("UP1").reprocess().metadata.process_status`.

## Entries

### Walk from a project to its entries

`project.entries` lists the entries; iterating the project itself does the same.
`len(project.entries)` asks NOMAD for the count only.

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_entries"
```

The example prints:

```text
entries: 1
E_relax relax/vasprun.xml
True
```

`entry.mainfile` comes from the listing, so it costs no extra request.
`project.entries["E_relax"]` picks one entry by ID without listing the others.

### Read entry metadata

`entry.metadata` reads the entry's metadata once. Read fields by attribute or by key;
the names are NOMAD's metadata names, as in [Entries and metadata](entries.md).

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_metadata"
```

The example prints `relax/vasprun.xml parsers/vasp` and `Si2`. Tab completion lists the
fields NOMAD returned. `metadata.to_rest()` returns them as a plain dictionary.

### Edit entry metadata

`comment`, `references`, and `external_id` can be changed by assignment. Changes stay
local until you call `save_changes()`.

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_edit_metadata"
```

The example prints the pending change, then
`Converged: forces below 0.01 eV/Å` and `{}`.

- `unsaved_changes` shows what will be sent.
- `save_changes(verify_only=True)` lets NOMAD check the change without applying it.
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

The example prints the reference, `relax/vasprun.xml`, and `True`.

`client.data.resolve(reference)` and `client.data(reference)` do the same. A bare ID
such as `"UP1"` is rejected by `client.data(...)`, because it could name a project or an
entry; use `project()` or `entry()` for IDs. References carry no token and no
deployment address: resolve them with a client for the deployment that issued them.
References into archive sections (`…#/run/0/...`) are not supported yet.

## Use an object with another client { #rebind }

Pass an object to another client to get the same project or entry, bound to that
client and its credential. Only the IDs are carried over.

```python
--8<-- "tests/snippets/data/test_objects_guide.py:objects_rebind"
```

The example prints `UP1 False`: same ID, a different object, because it belongs to the
other client. Rebinding to a client for a different deployment raises `ValueError`,
because IDs are only valid where they were issued.

## How objects relate to the operations { #objects-and-operations }

Every object method calls one documented operation. Use the operation directly for
options the objects do not expose.

| Object call | Operation it uses | REST route |
| --- | --- | --- |
| `client.data.create_project(...)` | `uploads.create()`, then `uploads.wait()` | `POST /uploads`, `GET /uploads/{upload_id}` |
| `client.data.projects(...)` | `uploads.list()` | `GET /uploads` |
| `project.metadata`, `project.refresh()` | `uploads.get()` | `GET /uploads/{upload_id}` |
| `project.wait_until_processed()` | `uploads.wait()` | `GET /uploads/{upload_id}` |
| `project.reprocess()` | `uploads.begin_process()` | `POST /uploads/{upload_id}/action/process` |
| `project.entries`, `len(project.entries)` | `uploads.list_entries()` | `GET /uploads/{upload_id}/entries` |
| `entry.metadata`, `entry.refresh()` | `entries.get()` | `GET /entries/{entry_id}` |
| `metadata.save_changes()` | `entries.edit(entries=[entry_id])` | `POST /entries/edit` |

## Related

- [Python API: data objects](api.md#data-objects)
- [Upload and process data](upload.md) for every project option
- [Entries and metadata](entries.md) for searches across projects
