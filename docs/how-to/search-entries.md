# Search entries

Searches are sent with `post_entries_metadata_query`, with a NOMAD `Metadata` request as the body.

## Write a query and choose the fields

```python
--8<-- "test_how_to_search.py:query"
```

- **`query`** keys are NOMAD's search quantities, as in the search page of NOMAD's web
  interface. `:all` needs every value, `:any` one of them; plain values must match exactly. See
  NOMAD's [query documentation](https://nomad-lab.eu/prod/v1/docs/howto/manage/program/api.html)
  for ranges (`:gt`, `:lt`) and combinations (`and`, `or`, `not`).
- **`owner`** chooses whose entries: `public`, `visible` (public and yours, the default),
  `user` (only yours, needs a token), `shared`.
- **`required`** lists the fields to return. Leave it out to get every field, which makes replies
  much larger.
- **`pagination`** sets the page size and the order.

The reply is NOMAD's `MetadataResponse`: `pagination.total` counts all matches, `data` holds this
page as dictionaries.

## Page through all results

NOMAD returns results a page at a time. Pass each page's `next_page_after_value` to get the next
one, until it is `None`:

```python
--8<-- "test_how_to_search.py:paginate"
```

!!! tip "Large result sets"
    Use large pages and `required`, so that each request fetches many entries but only the
    fields you need. To download the files of many entries at once, see
    `post_entries_raw_query` in the [reference](../reference/api/entries.md).
