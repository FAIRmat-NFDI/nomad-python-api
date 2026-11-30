# Datasets

This page shows the REST-aligned `client.datasets` operations. To work with datasets as
objects (`Dataset.create(client=…)`, `dataset.entries`, `dataset.add_entries()`), see
[Administer projects and datasets](admin.md#datasets).

Use `client.datasets` to group entries into a named, citable collection. A dataset can
combine entries from several projects, including projects of other users, and can
receive a DOI so the collection can be cited in a paper.

The examples use entry `E_relax` of project `UP1` from
[Upload and process data](upload.md#example-data).

| Action | Required scope |
| --- | --- |
| List datasets, look one up | `datasets:read` |
| Create a dataset | `datasets:write` |
| Add or remove entries | `entries:write` |
| Assign a DOI | `datasets:assign_doi` |
| Delete a dataset | `datasets:delete` |

## Before you start { #setup }

Short IDs in the examples are CI fixtures; NOMAD generates real resource IDs. See
[Identifiers, names, and paths](identifiers.md).

Every example on this page runs after these lines. Set `NOMAD_PAT` to a token from
your deployment.

```python
--8<-- "tests/snippets/data/test_datasets.py:datasets_setup"
```

`dataset=` takes a dataset ID, a `Dataset` record, or a mapping with `dataset_id`.
`entries=` takes any [entry form](entries.md#entry-forms).

## Create a dataset { #create }

Choose a name that is unique among your datasets.

=== "Entry IDs"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_create"
    ```

    Prints `DS1 Si PBE benchmark ('E_relax',)`.

=== "Entry objects"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_create_objects"
    ```

    Prints `DS1 ('E_relax',)`.

=== "By query"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_create_query"
    ```

    Prints `DS1 ('E_relax',)`. NOMAD adds the entries the query matches when the
    dataset is created.

=== "Empty"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_create_empty"
    ```

    Prints `DS1 ()`. [Add entries](#add-entries) afterwards.

## List and look up datasets { #list }

Filters use NOMAD's REST names: `dataset_id`, `dataset_name`, `user_id`,
`dataset_type`, `doi`, and `prefix` for names that start with a text.

=== "Filter"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_list"
    ```

    Prints `DS1 Si PBE benchmark None`; `None` is the DOI, not yet assigned.

=== "By name"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_list_by_name"
    ```

    Prints `['DS1']`.

=== "By ID"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_get"
    ```

    Prints `Si PBE benchmark 2026-11-27`.

=== "By record"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_get_record"
    ```

    Prints `DS2 Si PBE convergence`.

## Add and remove entries { #add-entries }

Dataset membership is part of each entry's metadata. Change it by editing the
entries' `datasets` field. With objects, use `dataset.add_entries()` and
`dataset.remove_entries()` ([Datasets as objects](admin.md#datasets)); the tabs below show
the REST-aligned edit in NOMAD's own format.

=== "REST JSON: add by entry ID"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_add_entries_rest_json"
    ```

=== "REST JSON: add by query"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_add_entries_query_rest_json"
    ```

    Adds every entry the query matches, here all entries of `UP1`.

=== "REST JSON: remove"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_remove_entries_rest_json"
    ```

    Prints `()`. The entries stay in NOMAD; only the membership ends.

The first two print `('E_relax',)`.

## Assign a DOI { #doi }

!!! warning "A DOI is permanent and public"
    NOMAD registers the DOI at DataCite. Afterwards the dataset cannot be deleted.
    NOMAD requires DataCite to be enabled on the deployment, at least one entry in
    the dataset, and that you own the dataset.

=== "Dataset ID"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_doi"
    ```

=== "Dataset record"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_doi_record"
    ```

Both print `DOI: 10.17172/NOMAD/2026.11.27-1`.

## Delete a dataset { #delete }

Deleting a dataset removes the collection, not its entries.

=== "Dataset record"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_delete"
    ```

=== "Dataset ID"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_delete_id"
    ```

=== "With a DOI"

    ```python
    --8<-- "tests/snippets/data/test_datasets.py:datasets_delete_doi"
    ```

    NOMAD refuses and answers `400`, raised as `DatasetRequestError`.

The first two print `deleted: DS1`.

See the [dataset operations reference](api.md#dataset-operations) and the
[REST mapping](rest.md#datasets-rest).
