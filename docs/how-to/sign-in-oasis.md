# Sign in on an Oasis

A NOMAD Oasis decides how its users sign in. Pass the Oasis's API address to `NomadClient` as
usual ([Connect to a NOMAD Oasis](connect.md#connect-to-a-nomad-oasis)), and a credential that
matches its sign-in. A [personal access token](pats.md) created on the Oasis works on every Oasis;
the sections below are for signing in with your account.

## Find out how the Oasis signs you in

Ask the Oasis's administrators, or look at its web interface's sign-in page. They configure it in
the Oasis's `nomad.yaml`, under `keycloak`:

| In `nomad.yaml` | For the credential |
| --- | --- |
| `server_url` and `realm_name` | `issuer`: `<server_url>/realms/<realm_name>` |
| `client_id` | `client_id` |

Without a `keycloak` section, the Oasis uses NOMAD Central's sign-in.

## The Oasis uses NOMAD Central's sign-in

Sign in as on NOMAD Central, with your NOMAD account:

```python
--8<-- "test_how_to_oasis_sign_in.py:central"
```

## The Oasis has its own Keycloak

Pass its issuer and client ID:

```python
--8<-- "test_how_to_oasis_sign_in.py:keycloak"
```

## Its Keycloak uses other addresses

If the sign-in pages are not at Keycloak's usual addresses under the issuer, pass both endpoints.
They must be on the issuer's host and port, over HTTPS:

```python
--8<-- "test_how_to_oasis_sign_in.py:endpoints"
```

## You sign in through your institution, via Keycloak

When the Oasis's Keycloak offers several ways to sign in, such as your university's, pass the one
you use as `identity_provider`. The browser then goes straight to it. The administrators can tell
you its name (Keycloak calls it the alias):

```python
--8<-- "test_how_to_oasis_sign_in.py:provider"
```

## The Oasis uses a sign-in service other than Keycloak

For another OpenID Connect provider, pass its issuer and `discover=True`. The credential then
reads the provider's addresses from its discovery document (`/.well-known/openid-configuration`),
and checks that the document belongs to the issuer:

```python
--8<-- "test_how_to_oasis_sign_in.py:discover"
```

## Sign in with a password

If the Oasis allows password sign-in, `PasswordCredential` signs in at the Oasis itself, so it
needs no further address:

```python
--8<-- "test_how_to_oasis_sign_in.py:password"
```

See [Sign in with a username and password](sign-in-password.md).

## The Oasis uses your institution's certificates

Pass the certificate file once, to the client. It is trusted for the Oasis and for its sign-in:

```python
--8<-- "test_how_to_oasis_sign_in.py:ca"
```

If the sign-in service uses other certificates than the Oasis, pass its file to the credential
too: `BrowserCredential(..., ca_bundle="keycloak-ca.pem")`.

## If something goes wrong

| Message | What to do |
| --- | --- |
| `issuer must be an HTTPS URL` | Use the issuer's full `https://` address, without a query |
| `The endpoints must be on the issuer's host and port` | The endpoints belong to another server: check the addresses with the administrators |
| `The discovery document belongs to another issuer` | The `issuer` differs from the provider's: copy it exactly, including a trailing `/` if it has one |
| `does not offer PKCE with S256` | The provider does not support the secure flow the package uses: use a personal access token |
| An error page in the browser about the redirect address | The provider allows only a fixed address for returning to Python: ask the administrators which, and pass `redirect_port=` and `redirect_path=` |
| `CERTIFICATE_VERIFY_FAILED` in a `TransportError` | Pass the institution's certificate file as `ca_bundle` |

[Sign in with your browser](sign-in-browser.md#if-something-goes-wrong) lists the messages every
browser sign-in can give.
