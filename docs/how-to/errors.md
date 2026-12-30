# Handle errors and slow servers

## Catch the errors you can act on

Every error this package raises is a `NomadError`. Catch the specific ones you can act on, most
specific first:

```python
--8<-- "test_how_to_errors.py:catch"
```

| Error | Means | What to do |
| --- | --- | --- |
| `ClientAuthenticationError` (401) | The token is missing, expired, or wrong | Create a new token |
| `AuthorizationError` (403) | The token lacks a scope, or the data is not yours | Check the token's scopes |
| `RateLimitError` (429) | Too many requests | Wait, then try again |
| `HttpResponseError` | Any other error status, such as 404 | Check the IDs and parameters |
| `TransportError` | NOMAD could not be reached, or did not answer in time | Try again later, or allow more time (below) |
| `WriteOutcomeUnknownError` | A change was sent, but whether it happened is unknown | Check the data before sending it again |
| `ScopeNotAllowedError` | Your client's `enforced_scopes` forbid it; nothing was sent | Use another client |
| `PasswordAuthenticationError` (401) | The username or password is wrong, or the deployment does not allow password sign-in | Check them, or use a token ([password sign-in](sign-in-password.md)) |
| `BrowserAuthenticationError` | Browser sign-in did not finish: no browser, no sign-in in time, or refused | See [browser sign-in](sign-in-browser.md#if-something-goes-wrong) |
| `ReauthenticationRequiredError` | The sign-in has ended and needs you | Run `credential.authenticate()` |
| `NotSignedInError` | The operation needs an account, and the client has no token; nothing was sent | Pass `credential=` ([Connect](connect.md#sign-in-with-a-token)) |

The full list is in the [reference](../reference/errors.md).

## Give a slow server more time

By default a client waits up to 10 seconds for each part of a reply, and tries reads twice.
For a busy server or large replies, allow more:

```python
--8<-- "test_how_to_errors.py:timeouts"
```

Only reads are retried: searches, downloads, and anything else that changes nothing. A change is
never sent twice automatically, so a failure while changing data raises
`WriteOutcomeUnknownError` instead.
