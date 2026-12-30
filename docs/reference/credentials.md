# Credentials

A client's `credential` says who its requests are sent as. Pass a token string, `None`, or one of
these; the client asks the credential for its token before every request
([how-to](../how-to/connect.md#keep-the-token-somewhere-else)).

| `credential=` | Requests are sent |
| --- | --- |
| `None` (the default) or `AnonymousCredential()` | without `Authorization`: public data only |
| `"..."` or `TokenCredential("...")` | with `Authorization: Bearer ...` |
| any object with `access_token()` | with the token it returns, or without one for `None` |

::: nomad_python_api.auth.TokenCredential
    options:
      members: [access_token]

::: nomad_python_api.auth.AnonymousCredential
    options:
      members: [access_token]

::: nomad_python_api.auth.Credential
    options:
      members: [access_token]
