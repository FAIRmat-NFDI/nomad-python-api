# Administer projects and datasets

This page covers what a project's owner and members do around the data: who may
edit or read a project, who owns it, when it becomes public, how entries are collected
into citable datasets, and how a project moves to another deployment. Everything works
through the data objects (`Project`, `Dataset`, …); the **Operation** tabs and links show the
REST-aligned calls underneath.

| Action | Required scope |
| --- | --- |
| Read members | `uploads:read` |
| Add or remove members, set the embargo, transfer ownership | `uploads:write` |
| Publish, lift an embargo | `uploads:publish` |
| Create datasets, add entries | `datasets:write`, `entries:write` |
| Assign a DOI, delete a dataset | `datasets:assign_doi`, `datasets:delete` |
| Export a bundle; import one (administrators) | `uploads:export`; `uploads:import` |

## Before you start { #setup }

Short IDs in the examples are CI fixtures; NOMAD generates real resource IDs. See
[Identifiers, names, and paths](identifiers.md).

```python
--8<-- "tests/snippets/data/test_admin.py:admin_setup"
```

## Members and roles { #members }

| Role | Can | Set with |
| --- | --- | --- |
| Main author | Owns the project; edits it, manages members, and can hand it over | Creating the project; [transfer ownership](#ownership) |
| Coauthor (user or group) | Edit files and metadata | `add_member(..., role="coauthor")` |
| Reviewer (user or group) | Read the unpublished project | `add_member(..., role="reviewer")` |

=== "See the members"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_members"
    ```

    Prints `alice-id () ()` and `main_author`. Members are user and group IDs.

=== "Add users"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_add_user"
    ```

    Prints `('bob-id',) ('carol-id',)`. A `User` or `Account` from
    [client.identity](../identity/users.md), a user ID, or `{"user_id": …}` all work.

=== "Add a group"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_add_group"
    ```

    Prints `('si-lab',) reviewer`. Pass a `Group` or `{"group_id": …}`.

=== "With names"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_member_users"
    ```

    Prints each role with the members' names, from one directory lookup per user.

=== "Remove"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_remove"
    ```

    Prints `('bob-id',) ()` and `None`: without `role=`, the member leaves every role.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_members_operation_rest_json"
    ```

    The same change as an [upload edit](upload.md#edit-metadata-and-members).

Several members in one call are sent as one edit. Mistakes are caught before sending:

```python
--8<-- "tests/snippets/data/test_admin.py:admin_member_errors"
```

## Ownership { #ownership }

The main author can offer the project to another user; the project moves when that
user accepts.

```python
--8<-- "tests/snippets/data/test_admin.py:admin_transfer"
```

The example prints `T1 UP1 bob-id`. The transfer is an
[ownership transfer](../identity/ownership-transfers.md): the target accepts or refuses
it, and you can cancel it; `project.ownership_transfers.get()` lists the project's
transfers.

## Embargo and publication { #publication }

=== "Set the embargo"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_embargo"
    ```

    Prints `12`: the project will be visible only to its members for 12 months after
    publishing.

=== "Publish and lift"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_publish"
    ```

    Prints `True True`, `False`, and why the embargo cannot be changed any more.
    Publishing and lifting cannot be undone, so both need `confirm=True`.

Deleting a project, `project.delete_project(confirm=True)`, is covered in
[Upload and process data](upload.md#delete).

## Datasets { #datasets }

A dataset collects entries, from any projects, under a name and can receive a DOI.

=== "Create"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_dataset_create"
    ```

    Prints `<Dataset 'Si PBE benchmark' DS1> DS1` and `Si band gaps ['E_dos']`. Pass
    entries (objects, IDs, references) or a [query](search.md).

=== "Entries"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_dataset_entries"
    ```

    `dataset.entries` is a query, so it filters, counts, and builds tables. The example
    prints the entries, a table, the entries after removing one, and the datasets of
    `E_relax`.

=== "Yours"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_dataset_list"
    ```

    Prints `DS1 Si PBE benchmark None` and `['DS1']`. `find()` takes NOMAD's dataset
    filters, such as `prefix`, `dataset_name`, or `doi`.

=== "Projects and datasets"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_project_datasets"
    ```

    Prints `['Si PBE benchmark']` and `[<Project UP1>, <Project UPW>]`: the datasets that
    contain entries of a project, and the projects a dataset's entries come from. One
    request each.

=== "DOI and delete"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_dataset_doi"
    ```

    Prints the DOI and `400`: NOMAD keeps datasets with a DOI.

=== "Confirm"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_dataset_confirm"
    ```

    A DOI is permanent and public, so `assign_doi()` needs `confirm=True`, as does
    `delete()`.

The operations behind these objects are on [Datasets](datasets.md).

## Move a project to another deployment { #bundles }

=== "Export"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_bundle_export"
    ```

    Prints the first files of the bundle. The `include_*` options choose raw files,
    archives, datasets, and schemas.

=== "Import (administrators)"

    ```python
    --8<-- "tests/snippets/data/test_admin.py:admin_bundle_import"
    ```

    Prints the imported project. Only administrators of the target deployment can
    import bundles.

## Related

- [Python API: administration](api.md#administration)
- [Ownership transfers](../identity/ownership-transfers.md) and [Groups](../identity/groups.md)
