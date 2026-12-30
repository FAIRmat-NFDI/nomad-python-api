# How a call is sent

Every operation, from a search to an upload, goes the same way: the operation describes the call,
the client sends it through one *request pipeline*, and the reply is read with NOMAD's own model.

```mermaid
flowchart LR
    Op["get_dataset.sync(...)<br/>the route and your parameters"] --> Client["the client"]
    Client --> Check{"allowed?<br/>client open, scopes"}
    Check -->|no| Refused["ScopeNotAllowedError<br/>nothing sent"]
    Check -->|yes| Send["send: token, timeouts"]
    Send -->|"success"| Read["read the reply<br/>size-limited, NOMAD's model"]
    Send -->|"failed, and safe to repeat"| Wait["wait, then retry"] --> Send
    Send -->|"error status"| Error["typed error"]
```

## Permissions are checked before sending

NOMAD's code says which *scopes* each route needs (for example `datasets:write`). Each operation
records them. A client created with `enforced_scopes` refuses operations outside that list before
anything is sent, so a script meant to read cannot write by mistake, whatever its token allows.
Routes that declare no scope are refused too: when unsure, the client does not send.

## Only calls that are safe to repeat are retried

A request can fail without an answer: the connection drops, or the server is briefly overloaded.
Repeating a *read* is harmless, so reads (GETs, and the searches that NOMAD runs as POSTs) are
retried, by default once, after a short wait that grows with each attempt and respects the
server's `Retry-After`.

A *change* (creating, editing, deleting) is never repeated automatically: NOMAD may already have
done it. When such a call fails before a clear answer, the client raises
`WriteOutcomeUnknownError`, so you can check the data before trying again.

## Replies have limits

A reply is read with a size limit (256 KiB for small replies, more for routes known to return
lists, archives, or schemas), so one unexpected reply cannot exhaust your memory. Files are never
held in memory: they are streamed in 64 KiB chunks to the sink you pass.

Each part of a request has a timeout (connect 5 s, read and write 10 s by default); see
[Network settings](../reference/settings.md).

## Errors do not leak data

Errors carry the operation and the HTTP status, but never the reply body or your token, so they are
safe to log or show in a notebook.

## Connections are reused

A client keeps a small pool of connections open, which makes many calls in a row faster. Several
clients can share one pool through a `NomadTransport`. Close clients when done, ideally with
`with NomadClient() as client:`.
