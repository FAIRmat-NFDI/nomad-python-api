# REST client

`client.rest` gives you every route of NOMAD's REST API as a Python call. The calls come from a
client that [openapi-python-client](https://github.com/openapi-generators/openapi-python-client)
generates from the OpenAPI spec of the nomad-lab release the SDK pins. Use it when the
[data objects](../data/index.md) and the feature groups (`client.uploads`, `client.entries`,
`client.datasets`, …) don't cover what you need. Every call goes through the same request
pipeline as the rest of the SDK: the credential, local scope policy, timeouts, response-size
caps, and retry rules all apply.

## Call a route

Routes are grouped as in NOMAD's API documentation:
`client.rest.<group>.<function name>`. Path parameters are positional, and query
parameters are keywords with NOMAD's names.

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_call"
```

| Reply kind | What the call returns |
| --- | --- |
| Model | The generated model of NOMAD's reply (an attrs class; `to_dict()` gives the JSON). |
| JSON without a model | The decoded JSON. |
| Binary (downloads, zips) | The byte count. Pass `sink=` to receive the data, see [Download](#download). |

An error status raises the SDK's typed errors (`HttpResponseError` with `status_code`,
`AuthorizationError`, …), never an error model. A reply that doesn't match NOMAD's spec raises
`InvalidResponseError`. For a write, it raises `DataWriteOutcomeUnknownError` instead,
because the change may have happened.

## Find a route

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_discover"
```

`describe()` shows the method, path, parameters (`?` marks optional ones), the scopes
NOMAD requires, and the reply kind. Tab completion works too: `client.rest.<Tab>` lists
groups, and `client.rest.datasets.<Tab>` lists routes.

## Send a request body

JSON bodies go in `body=`, as a generated request model or as a mapping. A mapping is sent
exactly as given, which also covers quantities from plugins that are installed on the
deployment but not locally. NOMAD checks the body and answers a bad one with status 422:

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_body"
```

Multipart routes (file uploads) take `files=` as a list of
`("file", (name, open_file, content_type))` parts, or `content=` for raw bytes. Both are
streamed, not read into memory.

## Download

Binary routes stream to `sink`, a callable that takes each chunk of bytes:

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_download"
```

## Static types

`client.rest` is looked up at runtime, so editors and type checkers don't know its
signatures. For static types, call the generated function and pass `client.rest.http_client`.
It sends the call through the same pipeline:

```python
--8<-- "tests/snippets/rest/test_rest_client.py:rest_typed"
```

The generated functions are in `nomad_python_api.rest.generated.api.<group>.<route>`, and the
models in `nomad_python_api.rest.generated.models`. Each module has `sync`, `sync_detailed`,
`asyncio`, and `asyncio_detailed`. Use the `sync` forms; the SDK's pipeline is synchronous. The
generated return type lists NOMAD's documented error models, but with the SDK those statuses
raise typed errors instead.

## Call options

| Keyword | Applies to | Effect |
| --- | --- | --- |
| `body` | JSON-body routes | Request body: a generated model, or a mapping sent as given. |
| `files`, `content` | Multipart routes | File parts or raw bytes, streamed. |
| `sink` | Binary routes | Receives the reply in chunks. Required for binary routes. |
| `max_response_bytes` | All routes | Largest reply accepted. JSON defaults depend on the route (archives 32 MiB, listings 16 MiB, single records 256 KiB); binary replies to a `sink` are unlimited unless you set it. |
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

The feature groups use the same route table and pipeline. Their records inherit NOMAD's own
Pydantic models, while `client.rest` returns the generated attrs models. Both use NOMAD's field
names.
