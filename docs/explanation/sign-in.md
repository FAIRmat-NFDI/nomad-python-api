# How sign-in works

A client proves who it is with a *bearer token* in every request's `Authorization` header. Where
that token comes from depends on the credential you give the client.

## The client asks for the token on every request

The client does not keep a token of its own. Before each request it asks its credential for one,
and checks that the value is a single token before putting it in the header:

```mermaid
flowchart LR
    Request["a request"] --> Ask["credential.access_token()"]
    Ask -->|"a token"| Header["Authorization: Bearer ..."]
    Ask -->|"None"| Anonymous["no header: public data only"]
    Header --> NOMAD["NOMAD"]
    Anonymous --> NOMAD
```

A [personal access token](../how-to/pats.md) is the simple case: the same token for every request,
until it expires or you revoke it. Because the client asks each time, a credential can also hand
out a *new* token when the old one runs out, without the client or your script noticing.

## Signing in gives a token set

Signing in with an account, rather than with a personal access token, asks an *identity service*
(NOMAD Central uses Keycloak) for a **token set**:

| Token | What it is for | Typical lifetime |
| --- | --- | --- |
| Access token | Sent to NOMAD with each request | minutes |
| Refresh token | Exchanged with the identity service for a new access token | hours |

Access tokens are short-lived on purpose: one that leaks stops working soon. So a credential that
signs in renews the access token for you:

```mermaid
flowchart TD
    Need["a request needs a token"] --> Valid{"access token valid<br/>for more than the margin?"}
    Valid -->|yes| Use["use it"]
    Valid -->|no| Refresh{"refresh token<br/>still valid?"}
    Refresh -->|yes| Renew["renew with the refresh token"]
    Renew -->|refused| Again
    Refresh -->|no| Again["sign in again"]
    Renew --> Use
    Again --> Use
```

- **Before it expires.** The access token is renewed a little before it runs out, 30 seconds by
  default (the *refresh margin*), so a request never leaves with a token that expires on the way.
  For a token that lives only a short time, the margin is at most half its lifetime.
- **Signing in again.** When the refresh token has expired too, or the identity service refuses
  it, the credential signs in again. If that needs you, as [in the browser](../how-to/sign-in-browser.md), it raises
  `ReauthenticationRequiredError` instead of waiting.
- **Password sign-in signs in again.** NOMAD's `/auth/token` offers no renewal with the refresh
  token, so [password sign-in](../how-to/sign-in-password.md) sends the username and password
  again instead, from memory.
- **Once for all threads.** When several threads need a token at the same moment, one renews it
  and the others wait for that token.

## What stays private

- **Memory only.** Tokens are kept in memory, never written to a file or a cache, and they are
  gone when your script ends.
- **Never shown.** Tokens never appear in a `repr`, in messages, or in logs, and credentials cannot
  be pickled, so a token does not travel to another process by accident.
- **Careful calls to the identity service.** These calls follow the same rules as those to NOMAD:
  HTTPS only, no redirects, short JSON replies only, and timeouts. A refused sign-in raises
  `AuthenticationError` with the status and the service's short error code, such as
  `invalid_grant`, but never the reply, the token, or a password.
