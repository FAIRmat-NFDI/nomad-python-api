# System architecture

`nomad-python-api` is a Python client for NOMAD Central's REST API. It can connect to a compatible Oasis using an explicit API base URL. A client instance selects one deployment and uses a credential bound to that deployment. Application code can use the same public API in a script, a Jupyter kernel, or a pyiron worker.

## Components and deployment

```mermaid
flowchart LR
    subgraph Process["Application process"]
        Caller["Python, Jupyter, or pyiron worker"] --> Client["NomadClient"]
        Secret["Job or environment secret"] --> Credential["Deployment-bound bearer credential"]
        Credential --> Client
        Settings["Connection limits and phase timeouts"] --> Client
        Client --> Group["Identity operation group"]
        Client --> DataOps["Data operation groups<br/>uploads · raw · entries · datasets · metainfo"]
        Client --> Objects["client.data objects<br/>projects · files · entries · archive · queries"]
        Objects --> DataOps
        Objects -.-> Models["Native NOMAD models<br/>(nomad-lab)"]
        DataOps --> Rest["Generated REST layer<br/>client.rest"]
        Rest --> Pipeline
        Group --> Pipeline["Shared request pipeline"]
        DataOps --> Pipeline
        Pipeline --> Pool["Client-owned HTTPS pool"]
    end

    Pool -->|"One configured API base URL"| Endpoint{"Selected deployment"}
    Endpoint --> Central["NOMAD Central REST API"]
    Endpoint --> Oasis["Compatible NOMAD Oasis REST API"]
```

The client application and the chosen deployment are separate trust boundaries. Only the transport holds HTTPX request and response objects. Public operation results and exceptions use SDK-owned types.

## Package organization

| Location | Responsibility |
| --- | --- |
| `nomad_python_api/client.py` | Public constructor; feature groups created on first use; connection-pool lifecycle. |
| `nomad_python_api/rest/` | The REST layer generated with openapi-python-client (`client.rest`): see [REST layer](#rest-layer). |
| `nomad_python_api/identity/` | `credentials.py` (bearer, PAT, anonymous, password), `browser.py` (browser sign-in), `directory.py` (users, groups, PATs, account). |
| `nomad_python_api/uploads.py`, `raw.py`, `entries.py`, `datasets.py`, `metainfo.py`, `info.py`, `ownership.py` | One module per REST area: records inheriting NOMAD's models, and operations from the generated route table with typed errors. |
| `nomad_python_api/data/` | Data objects: projects, files, entries, archive sections, queries, datasets, workflow graphs, custom schemas. |
| `nomad_python_api/data/_validate.py`, `_schemas.py`, `_compat.py` | Checks of data against injected schemas, writing schema files and entries, and deployment compatibility. |
| `nomad_python_api/schema.py`, `units.py` | Re-exports of NOMAD's metamodel and Pint objects; `normalize()`. |
| `nomad_python_api/_core/` | `http.py`: endpoint validation, transport, operations, and the request pipeline. `values.py`: IDs, typed inputs, references, paths, files, paged lists. |
| `nomad_python_api/_scopes.py` and `exceptions.py` | Shared scope names and the exception types callers use across features. |
| `tests/unit/` and `tests/snippets/` | Offline behavior and OpenAPI contract tests, and the runnable examples used in the user docs (the data examples run against a stateful fake of NOMAD's data routes). |

The public client wires feature groups to the shared pipeline. A feature declares its operation and maps a bounded response into an SDK type. The pipeline applies transport and security policy without depending on the feature's response model. An Oasis fork should change a feature's route, request fields, or mapper at that feature boundary when the difference is specific to its deployment.

## REST layer { #rest-layer }

The SDK does not re-declare NOMAD's API. [openapi-python-client](https://github.com/openapi-generators/openapi-python-client)
generates a client from the OpenAPI spec of the pinned nomad-lab release, and every generated
call goes through the SDK's request pipeline. The SDK's feature records inherit NOMAD's own
Pydantic models.

```mermaid
flowchart LR
    Lab["nomad-lab (pinned)<br/>FastAPI app"] -->|"tools/codegen/rest_generate.py<br/>spec · scopes · openapi-python-client"| Gen["rest/generated/<br/>api/ · models/ · routes.json"]
    Gen --> Rest["rest/client.py<br/>client.rest.&lt;group&gt;.&lt;route&gt;()"]
    Rest --> Transport["rest/transport.py<br/>route match · options"]
    Transport --> Pipeline["Request pipeline<br/>credential · scopes · retries · limits"]
    Overrides["rest/overrides.py<br/>retry-safe POSTs · size caps · file paths"] --> Transport
    Gen -->|"routes.json"| Features["uploads.py · entries.py · datasets.py · …<br/>operation(key, name)"]
    Features --> Pipeline
    Lab -->|"record(&quot;module:Model&quot;)"| Records["SDK records<br/>subclass NOMAD's models"]
    Records --> Features
```

| Piece | Generated or hand-written | What it holds |
| --- | --- | --- |
| `rest/generated/api/`, `models/`, `client.py` | Generated (openapi-python-client) | One module per route (`sync`, `sync_detailed`, `asyncio`, `asyncio_detailed`) and attrs models of NOMAD's schemas. |
| `rest/generated/openapi.json` | Generated | NOMAD's spec, operations named after NOMAD's route functions and tagged by router group. |
| `rest/generated/routes.json` | Generated | Per route: method, path, status, body kind, binary reply, and the scopes and login NOMAD declares in `get_current_user(...)`, which the spec does not carry. |
| `rest/generated/README.md` | Generated | Do not edit; how to regenerate. |
| `rest/overrides.py` | Hand-written | Only what NOMAD's routes don't carry: `POST` routes safe to retry, upload-relative path parameters, reply size caps. |
| `rest/routes.py` | Hand-written | The route table and `operation(key, name)`, which the feature modules use. |
| `rest/transport.py` | Hand-written | Matches each generated request to its route and sends it through the pipeline: fail-closed scopes, retries for reads only, size caps, streamed binary replies and multipart uploads. |
| `rest/client.py` | Hand-written | `RestClient` (`client.rest`, `client.rest.http_client`), and `call()` / `parsed()` for features, which map statuses to typed errors and lost writes to an unknown outcome. |
| `rest/models.py` | Hand-written | `nomad_model()`, `record()`, `empty_if_none()`, and the shared `Pagination` record. |

The generator normalises a copy of NOMAD's spec before generation, because
openapi-python-client 0.28 cannot read it as is:
- one schema per model, so Pydantic's input/output pairs don't collide;
- unique model titles;
- zip downloads read as binary;
- object-valued defaults removed (NOMAD applies them when a field is left out).

The generator fails if openapi-python-client reports any warning, so a route is never dropped
silently. It is pinned to 0.28.x because later releases generate Python 3.11-only code on httpx2.

**Rules for records.** A public record subclasses NOMAD's model through `record("module:Model")`.
The subclass reads tolerantly (unknown fields ignored, inputs hidden in errors), is
frozen, and keeps personal fields out of `repr`. Its fields are NOMAD's. A subclass
declares a field only to narrow it, and says why in a comment. Typical reasons:
- a tuple instead of a list for a frozen record;
- a default for a field NOMAD always sends;
- a plain value for an echoed query that NOMAD's query models could reject when plugins are missing locally;
- a wrong upstream declaration.

Behaviour (properties, methods, client links) is added, never replaced. NOMAD's metainfo
sections (archive data, `EntryMetadata`) are composed, not subclassed: subclassing a
section creates a new definition.

**Regenerate** after changing the nomad-lab or openapi-python-client pin:

```sh
uv sync --group codegen
python tools/codegen/rest_generate.py           # writes rest/generated/
python tools/codegen/rest_generate.py --check   # exits 1 when the files are stale
```

The drift test runs `--check` when the `codegen` group is installed, and is skipped otherwise.

A test then compares the scopes each feature asks for with NOMAD's own declarations.
Any difference must be explicit (`extra_scopes=`), as for publishing an upload directly
on creation.

## Design boundaries

| Area | Rule |
| --- | --- |
| **Local authorization** | The allowed scope set is a client-side limit checked before credentials and HTTP. The deployment authorizes actual token privileges and resource access. |
| **Network** | Bind credentials to the complete API base URL, including the deployment path. Use HTTPS and verified certificates, support explicit private CA trust, and decline redirects. |
| **Performance** | Client construction and local inspection send zero requests. Reuse one bounded HTTP pool per client, and close it when done. The current account call attempts one request. |
| **Process isolation** | Construct clients within the script, kernel, or worker that uses them. Keep bearer tokens out of serialized job inputs, saved notebook output, and source files. |
| **Extension fields** | Add explicit per-operation mappings for a supported query, JSON, or multipart location. Keep destination, authentication, and required scopes under SDK control. |

See [Identity architecture](../identity/index.md) and [Data layer architecture](../data/index.md) for class relationships, call flow, state, and data. See [Develop for NOMAD Oasis](../oasis/index.md) to onboard a fork.

## Network and transfer design

The default client owns its pool. A caller can also share a `NomadTransport` between independent NOMAD sessions or inject a trusted synchronous HTTPX client. Both modes borrow caller-owned resources. The pipeline still checks the credential's complete deployment URL and local scopes before attaching a bearer token. Close borrowing clients before closing their shared transport or HTTPX client. [Transport examples](../../user/identity/connections.md#share-or-borrow-http-connections)

```mermaid
flowchart LR
    subgraph Process["One worker process"]
        ClientA["Client A with credential A"] --> SessionA["HTTP session A"]
        ClientB["Client B with credential B"] --> SessionB["HTTP session B"]
        SessionA --> Pool["Caller-owned NomadTransport pool"]
        SessionB --> Pool
    end
    Pool --> Deployment["NOMAD deployment"]
```

Sharing `NomadTransport` keeps connection reuse below the HTTP session boundary. Each client builds its own request and retains its own cookies and per-phase timeouts. With a borrowed HTTPX client, the SDK builds the operation URL and bearer header directly. Client-wide headers, request cookies, query parameters, and authentication stay with the application's own requests. The SDK borrows the network configuration and hooks and disables redirects for its calls. Inject an application client you trust because its hooks can alter authenticated requests.

HTTPX can store cookies from a NOMAD response in the borrowed client's jar. On subsequent direct application requests, HTTPX can send those cookies when its cookie rules match. A dedicated HTTPX client isolates that jar from other application requests. `NomadTransport` shares connections across NOMAD sessions while each session owns its own jar. [Response-cookie behavior](../../user/identity/api.md#borrowed-httpx-response-cookies)

For HPC, size the process-local pool and the number of active workers together. Eight workers with four connections each can open up to 32 connections. Monitor pool timeouts, throttling responses, bytes per second, and status-call latency before increasing parallelism. One coordinator can enforce a shared connection budget and fetch common inputs once for compute workers. A connection budget controls concurrent work. Rate controls can be enforced separately by the deployment or workflow. [Worker setup and scenarios](../../user/identity/connections.md#configure-an-hpc-worker)

The client passes [connection limits and phase timeouts](../../user/identity/api.md#connection-limits) into the shared request pipeline. A pool timeout from an SDK-managed session occurs before sending the data request. When a borrowed HTTPX client's hook raises an HTTP status error for the original NOMAD response, the normal SDK status mapping applies. Other borrowed-client failures surface as `TransportError` because the server may already have received the request. Keep these outcomes distinct so a caller can make the right recovery decision.

Uploads, downloads, and archive transfers share the pipeline's authentication and scope checks. They stream with bounded buffers, a byte budget, and an overall deadline in addition to network inactivity timeouts; downloads write to a temporary file that is renamed only when complete. Writes are never retried: an uncertain outcome raises `DataWriteOutcomeUnknownError`. Download resume is not offered, because it would need verified source identity. See [Pipeline transfers](../data/index.md#pipeline-transfers).
