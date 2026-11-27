# Datasets

Use `client.datasets` to group entries into a named, citable collection. A dataset can
combine entries from several uploads, including uploads of other users, and can receive
a DOI so the collection can be cited in a paper.

Each example opens its own client. Set `NOMAD_PAT` to a token from your
deployment. The examples use entry `E_relax` from
[Upload and process data](upload.md#example-data).

| Action | Required scope |
| --- | --- |
| List datasets, look one up | `datasets:read` |
| Create a dataset | `datasets:write` |
| Add entries to a dataset | `entries:write` |
| Assign a DOI | `datasets:assign_doi` |
| Delete a dataset | `datasets:delete` |

## Create a dataset

Pass the entries to include as entry IDs. Choose a name that is unique among your
datasets.

```python
--8<-- "tests/snippets/data/test_datasets.py:datasets_create"
```

The example prints `DS1 Si PBE benchmark ('E_relax',)`.

## List and look up datasets

Filters use NOMAD's REST names: `dataset_id`, `dataset_name`, `user_id`,
`dataset_type`, `doi`, and `prefix` for names that start with a text.

```python
--8<-- "tests/snippets/data/test_datasets.py:datasets_list"
```

The example prints `DS1 Si PBE benchmark None` and the creation date `2026-11-27`.

## Add entries to a dataset

Dataset membership is part of each entry's metadata. Add entries by editing their
`datasets` field with [`client.entries.edit()`](entries.md#edit-entry-metadata);
`{"remove": [...]}` takes them out again.

```python
--8<-- "tests/snippets/data/test_datasets.py:datasets_add_entries"
```

The example prints `('E_relax',)`.

## Assign a DOI

!!! warning "A DOI is permanent and public"
    NOMAD registers the DOI at DataCite. Afterwards the dataset cannot be deleted.
    NOMAD requires DataCite to be enabled on the deployment, at least one entry in
    the dataset, and that you own the dataset.

```python
--8<-- "tests/snippets/data/test_datasets.py:datasets_doi"
```

The example prints `DOI: 10.17172/NOMAD/2026.11.27-1`.

## Delete a dataset

Deleting a dataset removes the collection, not its entries. NOMAD refuses to delete a
dataset that has a DOI and answers `400`, raised as `DatasetRequestError`.

```python
--8<-- "tests/snippets/data/test_datasets.py:datasets_delete"
```

The example prints `deleted: DS2`, then the refusal for the dataset with a DOI.

See the [dataset operations reference](api.md#dataset-operations) and the
[REST mapping](rest.md#datasets-rest).
