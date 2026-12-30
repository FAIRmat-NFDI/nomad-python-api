# Work with datasets

A *dataset* groups entries, for example the calculations behind one paper, and can get a DOI.
Creating and changing datasets needs a [token](connect.md#sign-in-with-a-token) with the
`datasets:write` scope.

## Create a dataset from a search

Give the dataset a name and a query; every entry of yours that matches is added. Instead of a
query you can pass `entries=[...]`, a list of entry IDs.

```python
--8<-- "test_how_to_datasets.py:create"
```

## Find your datasets

```python
--8<-- "test_how_to_datasets.py:list"
```

To get a DOI for a dataset, see `assign_doi` in the [reference](../reference/api/datasets.md).
NOMAD does not let you change or delete a dataset once it has a DOI.
