# Connect to NOMAD

## Read public data

Without arguments, `NomadClient` connects to NOMAD Central without an account. You can read every
public entry, upload, and dataset:

```python
--8<-- "test_how_to_connect.py:anonymous"
```

## Sign in with a token

To see your own unpublished data, or to change anything, sign in with a *personal access token*.
Create one in NOMAD's web interface, under your account's API tokens, and choose what it may do
(its scopes). Keep the token out of your code: put it in an environment variable,

```sh
export NOMAD_PAT="..."         # Windows PowerShell: $env:NOMAD_PAT = "..."
```

and read it from there:

```python
--8<-- "test_how_to_connect.py:token"
```

The token is sent with every request of this client. It never appears in the client's `repr` or
in error messages.

## Check who you are signed in as

`client.me()` returns your NOMAD account. Call it first to check that the token works, before a
script does real work:

```python
--8<-- "test_how_to_connect.py:me"
```

```text
Signed in as jdoe (Jane Doe)
```

A client without a token is not signed in as anyone, so `me()` fails without contacting NOMAD:

```python
--8<-- "test_how_to_connect.py:not_signed_in"
```

```text
users.read_users_me needs a signed-in account, and this client is anonymous. Pass credential= to NomadClient: a personal access token, or a credential from nomad_python_api.auth.
```

If NOMAD rejects the token, for example because it expired, `me()` raises
`ClientAuthenticationError`; see [Handle errors](errors.md).

## Keep the token somewhere else

`credential` also takes a *credential*: any object with an `access_token()` method. The client asks
it for the token before every request, so the token can change while the script runs, for example
in a file another program renews:

```python
--8<-- "test_how_to_connect.py:credential"
```

The ready-made credentials, `TokenCredential` and `AnonymousCredential`, are in the
[reference](../reference/credentials.md).

## Connect to a NOMAD Oasis

Pass the Oasis's API address: its web address followed by `/api/v1`. Create the token on that
Oasis, in its web interface.

```python
--8<-- "test_how_to_connect.py:oasis"
```

To switch deployments without changing code, set `NOMAD_URL`; `NomadClient()` then uses it:

```sh
export NOMAD_URL="https://oasis.example.org/nomad-oasis/api/v1"
```

If your Oasis uses a certificate from your institution's own authority, pass its certificate file:
`NomadClient(url, ca_bundle="institution-ca.pem")`. To sign in with your account instead of a token,
see [Sign in on an Oasis](sign-in-oasis.md).

## Close the connection

A client keeps connections open for speed. Close it when you are done, best with `with`:

```python
--8<-- "test_how_to_connect.py:with"
```

## Limit what a script may do

`enforced_scopes` makes the client refuse any operation outside the scopes you list, before
anything is sent. Use it for scripts that should only read, even with a token that may write:

```python
--8<-- "test_how_to_connect.py:scopes"
```

```text
datasets.post_datasets requires scopes outside this client's policy: datasets:write.
```

The operations' required scopes are listed in the [reference](../reference/api/index.md), in the
*Access* column. [Keep a notebook read-only](read-only.md) shows how to allow every read, and how to
pair it with a token that can only read.
