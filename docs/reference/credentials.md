# Credentials

A client's `credential` says who its requests are sent as. Pass a token string, `None`, or one of
these; the client asks the credential for its token before every request
([how-to](../how-to/connect.md#keep-the-token-somewhere-else)).

| `credential=` | Requests are sent |
| --- | --- |
| `None` (the default) or `AnonymousCredential()` | without `Authorization`: public data only |
| `"..."` or `TokenCredential("...")` | with `Authorization: Bearer ...` |
| `BrowserCredential()` | with a token from signing in in your browser, renewed before it expires |
| `PasswordCredential(username, password)` | with a token from signing in at the deployment, renewed before it expires |
| any object with `access_token()` | with the token it returns, or without one for `None` |

::: nomad_python_api.auth.TokenCredential
    options:
      members: [access_token]

::: nomad_python_api.auth.BrowserCredential
    options:
      members: [authenticate, sign_out, requested_scopes, granted_scopes]

::: nomad_python_api.auth.PasswordCredential
    options:
      members: [from_env, sign_out, requested_scopes, granted_scopes]

::: nomad_python_api.auth.AnonymousCredential
    options:
      members: [access_token]

::: nomad_python_api.auth.Credential
    options:
      members: [access_token]

## Personal access tokens

`client.pats` manages the signed-in account's tokens
([how-to](../how-to/pats.md)).

::: nomad_python_api.auth.PatOperations
    options:
      members: [create, list, get, rotate, revoke]

::: nomad_python_api.auth.IssuedPat
    options:
      members: [credential, raw_token]
