# `_core`: the HTTP core

Private plumbing that every request goes through. Users configure it through `NomadClient`;
features build `Operation`s and hand them to the `RequestPipeline`.

```mermaid
flowchart LR
    Op["Operation<br/>method, path, scopes, retry safety"] --> Check["check()<br/>closed? enforced scopes?"]
    Check --> Send["send / stream<br/>token, headers, body, deadline"]
    Send -->|"2xx expected"| Read["bounded JSON or chunks to a sink"]
    Send -->|"retryable status or<br/>transport failure"| Retry["RetryPolicy.delay()<br/>replay-safe calls only"]
    Retry --> Send
    Send -->|"other status"| Error["HttpResponseError.for_status()"]
```

| Name | Role |
| --- | --- |
| `ConnectionLimits`, `NetworkTimeouts`, `RetryPolicy` | Frozen, validated settings |
| `normalize_endpoint` | Accepts `"prod"` or a complete `https://.../api/v1` URL |
| `NomadTransport` | A connection pool several clients can share |
| `Operation`, `OperationInfo` | One NOMAD call: method, path, success status, scopes, retry safety |
| `check_token` | Accepts a bearer token (PAT or JWT) or `None` for anonymous requests |
| `RequestPipeline` | Sends operations: `send()` returns JSON, `stream()` writes chunks to a sink; `send_detailed()` and `stream_detailed()` also return the status and headers (`Reply`) |
| `Route` (`route.py`) | One NOMAD route as the generated operations describe it; `Route.parse()` reads a reply with NOMAD's model |

## Rules the pipeline enforces

- **Nothing is sent** when the client is closed or the client's scope policy forbids the
  operation (`ScopeNotAllowedError`).
- **The token** goes in `Authorization: Bearer <token>`; without one, requests are anonymous.
- **Only replay-safe calls retry**: GETs, and POSTs marked `retryable=True`. A stream stops being
  replayable once bytes reached the sink.
- **Replies are bounded**: 256 KiB of JSON unless the operation allows more; compressed bodies are
  refused (`Accept-Encoding: identity`).
- **Errors are redacted**: typed SDK errors carry the operation and status, never NOMAD's reply
  body or the underlying httpx error.
- **A borrowed `http_client`** keeps its own pool and timeouts, but its default headers, cookies,
  auth, and params are not merged into NOMAD requests.

## Example

```python
from nomad_python_api._core.http import Operation, OperationInfo, RequestPipeline
from nomad_python_api import Scope

ME = Operation(OperationInfo("users.me", "The signed-in account.", frozenset({Scope.USERS_READ})), "GET", "/users/me")
pipeline = RequestPipeline(endpoint="prod", token=os.environ["NOMAD_PAT"])  # usually made by NomadClient
pipeline.send(ME)  # {"user_id": "...", ...}
```
