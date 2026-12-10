# REST client

`client.rest` gives you every route of NOMAD's REST API as a typed Python call. The routes
are generated from the nomad-lab release the SDK pins, and replies come back as NOMAD's
own Pydantic models. Use it when the [data objects](../data/index.md) and the feature
groups (`client.uploads`, `client.entries`, `client.datasets`, …) don't cover what you
need. Every call goes through the same request pipeline: the credential, local scope
policy, timeouts, response-size caps, and retry rules all apply.

## Call a route

Routes are grouped as in NOMAD's API documentation:
`client.rest.<group>.<function name>`. Path parameters are positional, and query
parameters are keywords with NOMAD's names.

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_call"
```

| Reply kind | What the call returns |
| --- | --- |
| Model | NOMAD's model, read tolerantly: unknown fields are ignored and inputs are never echoed in errors. |
| JSON without a model | The decoded JSON. |
| Binary (downloads, zips) | The byte count. Pass `sink=` to receive the data, see [Download](#download). |

A reply that doesn't match NOMAD's model raises `InvalidResponseError`. For a write, it
raises `DataWriteOutcomeUnknownError` instead, because the change may have happened.

## Find a route

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_discover"
```

`describe()` shows the method, path, parameters (`?` marks optional ones), the scopes
NOMAD requires, and the reply kind. These come from NOMAD's own route definitions,
which also enables tab completion: `client.rest.<Tab>` lists groups, and
`client.rest.datasets.<Tab>` lists routes.

## Send a request body

JSON bodies go in `body=`, as a mapping or as NOMAD's request model. A mapping is
validated against NOMAD's model before the request is sent:

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_body"
```

Pass `validate=False` to send a body as is. That helps when a query names quantities from
a plugin that is installed on the deployment but not locally. Multipart routes (file
uploads) take `files=` as a list of `("file", (name, open_file, content_type))` parts, or
`content=` for raw bytes.

## Download

Binary routes stream to `sink`, a callable that takes each chunk of bytes:

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_download"
```

## Call options

| Keyword | Applies to | Effect |
| --- | --- | --- |
| `body` | JSON-body routes | Request body; validated unless `validate=False`. |
| `validate` | JSON-body routes | `False` sends `body` without checking it against NOMAD's model. |
| `files`, `content` | Multipart routes | File parts or raw bytes. |
| `sink` | Binary routes | Receives the reply in chunks. Required for binary routes. |
| `max_response_bytes` | All routes | Largest reply accepted. JSON defaults depend on the route (archives 32 MiB, listings 16 MiB, single records 256 KiB); binary replies are unlimited unless you set it. |
| `overall_timeout` | All routes | Deadline in seconds for the whole call, in addition to the network timeouts. |

## Scopes, retries, and writes

- **Scopes** are NOMAD's own declarations for each route. With `enforced_scopes`, a call
  outside the policy raises `ScopeNotAllowedError` before any request. A route that
  declares no scope (`auth.get_token`) is refused under enforced scopes.
- **Retries** apply to reads: every `GET`, plus the `POST` routes that only search
  (`entries.post_entries_metadata_query`, archive and raw-file queries, suggestions).
  Writes are never retried.
- **Lost writes**: a write whose reply is lost, unreadable, or a 5xx raises
  `DataWriteOutcomeUnknownError`. Check the resource's state before you send it again.

## When to use what

| Need | Use |
| --- | --- |
| Projects, entries, archive data, schemas, queries as connected objects | [`client.data`](../data/index.md) |
| A NOMAD operation with SDK conveniences (polling, safe downloads, typed errors) | The feature groups: `client.uploads`, `client.raw`, `client.entries`, `client.datasets`, `client.identity`, … |
| Any other route, exactly as NOMAD defines it | `client.rest` |

The feature groups are built on the same generated routes, and their records inherit
NOMAD's models, so a value from either side has NOMAD's field names.
