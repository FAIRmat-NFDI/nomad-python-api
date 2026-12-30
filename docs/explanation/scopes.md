# Access and scopes

A *scope* names one kind of access, such as `entries:read` or `uploads:write`. NOMAD's code says
which scopes each operation needs; the reference lists them in each group's *Access* column, for
example in [Datasets](../reference/api/datasets.md).

## How a request is checked

A request passes three checks, and the first one that fails stops it:

```mermaid
flowchart LR
    Call["an operation"] --> Enforced{"client:<br/>enforced_scopes allow it?"}
    Enforced -->|no| Local["ScopeNotAllowedError<br/>nothing sent"]
    Enforced -->|yes| Token{"NOMAD:<br/>the token has the scope?"}
    Token -->|no| Forbidden["AuthorizationError (403)"]
    Token -->|yes| Owner{"NOMAD:<br/>your data, or shared with you?"}
    Owner -->|no| Refused["AuthorizationError (403)<br/>or not found"]
    Owner -->|yes| Done["the reply"]
```

1. **The client**, only if you set `enforced_scopes`, refuses an operation outside them before
   sending anything.
2. **NOMAD** checks that the token has the scopes the operation needs.
3. **NOMAD** checks that your account may use the data itself, for example that an upload is
   yours.

## Three settings, three meanings

| Setting | Where | Meaning |
| --- | --- | --- |
| `requested_scopes` | A sign-in credential (`PasswordCredential`, `BrowserCredential`) | What the sign-in asks for. The identity service decides what it grants, and may ignore the request |
| `granted_scopes` | A credential, after it is issued | What the token was granted, when known: for a token from `client.pats` |
| `enforced_scopes` | `NomadClient` | What this client allows itself, checked before sending |

Only `enforced_scopes` is checked by the package itself. The other two describe the token:

- **Requested** scopes are a wish. NOMAD 2.0.2 does not pass them on for password sign-in, so a
  password sign-in can do what your account can.
- **Granted** scopes are known only for a personal access token created with `client.pats`, which
  NOMAD returns with its scopes. For other tokens, `granted_scopes` is `None`.

When both are known and `enforced_scopes` allows more than was granted, the client warns: those
operations would reach NOMAD and be refused there.

## Which setting to use

| You want | Use |
| --- | --- |
| A script or notebook that cannot change anything by mistake | `enforced_scopes` with the read scopes ([how-to](../how-to/read-only.md)) |
| A token that cannot do more, wherever it is used | A personal access token with only the scopes it needs ([how-to](../how-to/pats.md)) |
| Both | A read-only token, and `enforced_scopes` to match |
