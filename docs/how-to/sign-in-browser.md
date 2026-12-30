# Sign in with your browser

Sign in the way you sign in to NOMAD's web interface: in your browser, through your institution's
sign-in, with multi-factor authentication if you use it. Your password never passes through
Python.

Browser sign-in needs a browser on the computer that runs Python, such as your laptop, or a
notebook running on it. In a remote session, on a cluster, or in a scheduled job, there is no
browser to open: use a [personal access token](connect.md#sign-in-with-a-token) there.

## Sign in

```python
--8<-- "test_how_to_browser.py:sign_in"
```

The first request opens NOMAD's sign-in page in your browser. Sign in there; the page then says
that you can close it, and the script continues. If nothing happens, check whether the browser
opened a new tab behind other windows. After 3 minutes without a sign-in, the request raises
`BrowserAuthenticationError`; pass `login_timeout=` (in seconds) to wait longer.

## Sign in before the work starts

In a notebook, sign in in its own cell, so the browser does not open in the middle of your
analysis:

```python
--8<-- "test_how_to_browser.py:authenticate"
```

## Sign in again

The sign-in is renewed by itself while you work, for as long as NOMAD's identity service allows,
typically a few hours. When it ends, requests raise `ReauthenticationRequiredError` instead of
opening the browser unexpectedly. Sign in again with `authenticate()`:

```python
--8<-- "test_how_to_browser.py:again"
```

## What happens during sign-in

1. The credential starts a one-time listener on your computer, at `http://127.0.0.1` on a free
   port. It accepts only connections from your own computer.
2. It opens the identity service's sign-in page, with a random `state` and a PKCE challenge.
3. After you sign in, your browser returns to the listener with a one-time code. The listener
   checks the `state`, answers the browser, and closes.
4. The credential exchanges the code, together with the PKCE secret that never left Python, for
   tokens. Only this credential can use the code, even if another program saw it.

The tokens stay in memory and are renewed before they expire; see
[How sign-in works](../explanation/sign-in.md).

## If something goes wrong

| Message | What to do |
| --- | --- |
| `No browser could be opened here` | You are in a remote session or on a cluster: use a personal access token |
| `not finished in time` | Run `credential.authenticate()` again, or pass a larger `login_timeout` |
| `failed (access_denied)` | The sign-in was cancelled or refused in the browser: try again |
| `ReauthenticationRequiredError` | The sign-in ended: run `credential.authenticate()` |

If your browser shows an error about the redirect address, the identity service may allow only a
specific port or path for returning to Python. Pass them with `redirect_port=` and
`redirect_path=`.
