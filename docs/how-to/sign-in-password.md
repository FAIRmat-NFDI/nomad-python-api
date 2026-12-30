# Sign in with a username and password

You can sign in with your NOMAD username and password instead of a
[personal access token](connect.md#sign-in-with-a-token). The client then signs in when it sends its
first request, and again shortly before NOMAD's sign-in expires, so a long script keeps working.

Prefer a personal access token for scripts that run unattended: it can be limited to what the
script needs, and revoked on its own. A password gives the script everything your account can do.

## Sign in from environment variables

Keep the password out of your code. Put the username and password in environment variables,

```sh
export NOMAD_USERNAME="..."   # Windows PowerShell: $env:NOMAD_USERNAME = "..."
export NOMAD_PASSWORD="..."
```

and sign in with them:

```python
--8<-- "test_how_to_password.py:env"
```

## Type the password when the script starts

In an interactive session or a notebook, ask for the password instead. `getpass` does not show it
while you type:

```python
--8<-- "test_how_to_password.py:prompt"
```

## What happens to the password

- The credential sends the username and password only to the deployment the client talks to
  (`POST /auth/token`), over HTTPS. A credential cannot be shared with a client of another
  deployment.
- It keeps the password in memory, to sign in again when the sign-in expires, and never writes it
  anywhere. The password never appears in `repr`, messages, or logs.
- [How sign-in works](../explanation/sign-in.md) explains the renewal.

## If the password is refused

```python
--8<-- "test_how_to_password.py:refused"
```

```text
auth.get_token failed with HTTP 401. Check the username and password. If they are right, this deployment may not allow password sign-in: use a personal access token instead.
```

NOMAD gives the same answer for a wrong password and for a deployment where password sign-in is
switched off. If you sign in to NOMAD's web interface through your institution, you may have no
NOMAD password at all: create a [personal access token](pats.md) there instead.
