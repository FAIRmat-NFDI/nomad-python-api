# Manage personal access tokens

A personal access token (PAT) lets a script sign in as you. Give each place a script runs (a
cluster, a laptop, a CI job) its own token, with only the scopes it needs, so you can replace or
revoke one without touching the others.

You can manage tokens in NOMAD's web interface, or from Python with `client.pats`, as shown here.
Managing tokens needs the `tokens:*` scopes:

| To | Scope |
| --- | --- |
| list and look at tokens | `tokens:read` |
| create a token | `tokens:create` |
| revoke a token | `tokens:delete` |
| rotate a token | `tokens:create` and `tokens:delete` |

NOMAD gives these scopes only to a sign-in, never to a personal access token: a token can't
manage tokens. So `client.pats` works when the client signs in with your account, in the
[browser](sign-in-browser.md) or [with a password](sign-in-password.md), not with a token. For the
same reason, `client.pats.create` refuses `tokens:*` scopes before sending, with NOMAD's own check.

## Create a token

Sign in with your account, here [with a password](sign-in-password.md), and choose a name that
says where the token is used, its scopes, and how many days it lasts:

```python
--8<-- "test_how_to_pats.py:create"
```

```text
IssuedPat(id='pat-1', name='analysis on the cluster', token=<hidden>)
```

NOMAD shows the new token's secret only this once, and the package never prints it. Use it right
away:

```python
--8<-- "test_how_to_pats.py:use"
```

or save it where the script that needs it can read it, and nobody else:

```python
--8<-- "test_how_to_pats.py:store"
```

## List your tokens

`list()` goes through all your tokens, a page at a time. It takes NOMAD's filters, such as
`state="active"`, `search=` (part of the name), or `expires_before=`:

```python
--8<-- "test_how_to_pats.py:list"
```

The secrets are never part of the list.

## Replace a token

Rotating gives you a new token with the same name and scopes; the old one stops working. Save the
new secret, as when creating one:

```python
--8<-- "test_how_to_pats.py:rotate"
```

## Revoke a token

Revoke a token you no longer need, or one that may have leaked. It stops working at once:

```python
--8<-- "test_how_to_pats.py:revoke"
```

## If creating fails halfway

If the connection breaks while a token is being created, `create()` raises
`WriteOutcomeUnknownError`: the token may or may not exist. List your tokens before creating it
again, and revoke one you cannot use, since its secret is lost.
