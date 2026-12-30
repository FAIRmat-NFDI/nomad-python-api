# Keep a notebook read-only

A notebook that only reads data should not be able to change it, even by mistake: a wrong cell,
an example copied from somewhere else, or a token that can do more than you thought. Two settings
together make sure of it.

## Refuse writes in the client

`enforced_scopes` lists what the client may do. Allow only the scopes that read:

```python
--8<-- "test_how_to_read_only.py:client"
```

The client then refuses everything else, before anything is sent to NOMAD:

```python
--8<-- "test_how_to_read_only.py:refused"
```

```text
datasets.post_datasets requires scopes outside this client's policy: datasets:write.
```

`enforced_scopes` is a limit you set for yourself. It never lets the client do more than its token
may do.

## Use a token that can only read

A token created with only the read scopes cannot change data, whatever client uses it. Create one
for the notebook, with a short lifetime, from a client signed in with your account, here
[with a password](sign-in-password.md): NOMAD gives a sign-in the `tokens:*` scopes it never gives
a token, so the new token gets every read scope but `tokens:read`:

```python
--8<-- "test_how_to_read_only.py:token"
```

Save it for later sessions with `issued.raw_token()`, as described in
[Manage personal access tokens](pats.md#create-a-token).

## When the two do not match

A token from `client.pats` knows which scopes it was granted. If `enforced_scopes` allows more,
the client warns you, since NOMAD will refuse those operations anyway:

```python
--8<-- "test_how_to_read_only.py:warning"
```

```text
enforced_scopes allows datasets:write, which the token was not granted; NOMAD will refuse operations that need them.
```

For other tokens and sign-ins the package does not know the granted scopes, and does not warn.
[Access and scopes](../explanation/scopes.md) explains the difference between the settings.
