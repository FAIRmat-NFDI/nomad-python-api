# Reference

Technical descriptions of the package, such as its public names, generated from the code's
docstrings.

| Page | Holds |
| --- | --- |
| [Client](client.md) | `NomadClient`, your connection to one deployment, and `NomadTransport`, a connection pool clients can share |
| [Credentials](credentials.md) | `TokenCredential`, `AnonymousCredential`, and the `Credential` protocol a client signs its requests with; `client.pats` for personal access tokens |
| [Operations](api/index.md) | One function per NOMAD route, grouped as NOMAD groups its API, and NOMAD's models they use |
| [Errors](errors.md) | Every error the package raises, all under `NomadError` |
| [Responses and types](types.md) | `Response`, what `sync_detailed` returns, and the types operations take |
| [Network settings](settings.md) | Connection pool, timeouts, and retries |
| [rest-wrap](rest-wrap.md) | The generator's commands, output, and `rest_wrap.toml` settings |
