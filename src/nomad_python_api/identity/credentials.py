"""Credentials: bearer tokens and PATs, anonymous access, and OAuth password sign-in."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import TYPE_CHECKING, TypeGuard

if TYPE_CHECKING:
    from .directory import PatIssuedResult
from .._core.http import normalize_endpoint
from .._scopes import Scope
from ..exceptions import CredentialEndpointMismatchError
import json
import ssl
from collections.abc import Callable
from dataclasses import dataclass
from os import PathLike
from threading import Lock
from time import monotonic
from typing import NoReturn
import httpx
from ..exceptions import NomadError
import os
from math import isfinite
from ..exceptions import PasswordAuthenticationError


_PAT_ID = re.compile(r"[0-9a-fA-F]{24}")
_MAX_REQUESTED_SCOPES = 64
_MAX_SCOPE_NAME_LENGTH = 256
_MAX_SCOPE_VALUE_LENGTH = 2048


def _is_token(value: object) -> bool:
    return (
        isinstance(value, str)
        and bool(value)
        and value.isascii()
        and value.isprintable()
        and not any(character.isspace() for character in value)
    )


def _scope_names(values: Iterable[Scope | str] | None) -> tuple[str, ...] | None:
    """Validate OAuth scope names to request from an identity service."""
    if values is None:
        return None
    if isinstance(values, str):
        raise TypeError("requested_scopes must be a collection of scope names, not one string.")

    names: list[str] = []
    for value in values:
        if len(names) == _MAX_REQUESTED_SCOPES:
            raise ValueError(f"requested_scopes cannot contain more than {_MAX_REQUESTED_SCOPES} names.")
        name = value.value if isinstance(value, Scope) else value
        if not isinstance(name, str):
            raise TypeError("requested_scopes must contain only Scope members or strings.")
        if (
            not _is_token(name)
            or '"' in name
            or "\\" in name
            or len(name) > _MAX_SCOPE_NAME_LENGTH
        ):
            raise ValueError(
                "requested_scopes must contain ASCII names of at most "
                f"{_MAX_SCOPE_NAME_LENGTH} characters without whitespace, quotes, or backslashes."
            )
        names.append(name)

    if not names:
        raise ValueError("requested_scopes must contain at least one scope name.")
    normalized = tuple(sorted(set(names)))
    if len(" ".join(normalized)) > _MAX_SCOPE_VALUE_LENGTH:
        raise ValueError(
            f"The joined requested_scopes value cannot exceed {_MAX_SCOPE_VALUE_LENGTH} characters."
        )
    return normalized


def _require_endpoint(bound_endpoint: str, requested_endpoint: str) -> None:
    if requested_endpoint != bound_endpoint:
        raise CredentialEndpointMismatchError("The credential is bound to another NOMAD deployment.")


def _is_pat_id(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and _PAT_ID.fullmatch(value) is not None


def _validate_pat_id(pat_id: object) -> str:
    if not _is_pat_id(pat_id):
        raise ValueError("Supply the 24-character hexadecimal PAT metadata ID.")
    return pat_id


class AnonymousCredential:
    """No login: requests carry no token, so NOMAD answers what it shows everyone.

    For public information such as a deployment's ``/info`` (what ``nomad-api plugins sync`` reads)
    and published data. Operations that need a login fail with NOMAD's own 401
    (``ClientAuthenticationError``).

    Args:
        endpoint: The deployment alias or complete API base URL. Defaults to Central.
    """

    def __init__(self, *, endpoint: str = "prod") -> None:
        self._endpoint = normalize_endpoint(endpoint)

    @property
    def granted_scopes(self) -> frozenset[str] | None:
        """Unknown: NOMAD decides what an anonymous request may read."""
        return None

    def _get_token(self, *, endpoint: str, scopes: frozenset[Scope]) -> str:
        """No token: the request is sent without an Authorization header."""
        _require_endpoint(self._endpoint, endpoint)
        return ""

    def __repr__(self) -> str:
        return f"AnonymousCredential(endpoint={self._endpoint!r})"


class BearerTokenCredential:
    """Supply an existing PAT or Keycloak access token for one deployment.

    Args:
        token: The original access token string without the Bearer prefix.
        endpoint: The deployment alias or complete API base URL. Defaults to Central.
        pat_id: Optional 24-character hexadecimal metadata ID for PAT management.
    """

    def __init__(self, token: str, *, endpoint: str = "prod", pat_id: str | None = None) -> None:
        if not _is_token(token):
            raise ValueError("Supply a nonempty bearer token without whitespace.")
        self._token = token
        self._endpoint = normalize_endpoint(endpoint)
        self._pat_id = _validate_pat_id(pat_id) if pat_id is not None else None
        self._granted: frozenset[str] | None = None

    @property
    def pat_id(self) -> str | None:
        """Return the optional PAT metadata ID."""
        return self._pat_id

    @property
    def granted_scopes(self) -> frozenset[str] | None:
        """Return the scopes NOMAD issued to an SDK-created PAT, or None when unknown."""
        return self._granted

    @classmethod
    def from_issued(cls, issued: "PatIssuedResult") -> "BearerTokenCredential":
        """Use a PAT returned by create or rotate on its issuing deployment."""
        from .directory import PatIssuedResult

        if not isinstance(issued, PatIssuedResult) or issued.pat._endpoint is None:
            raise ValueError("Supply a PAT result issued by the SDK.")
        credential = cls(
            issued.raw_token.get_secret_value(), endpoint=issued.pat._endpoint, pat_id=issued.pat.id
        )
        credential._granted = frozenset(issued.pat.scopes)
        return credential

    def _get_token(self, *, endpoint: str, scopes: frozenset[Scope]) -> str:
        """Supply the opaque token. NOMAD checks the requested permissions."""
        _require_endpoint(self._endpoint, endpoint)
        return self._token

    def __reduce_ex__(self, protocol: int) -> object:
        raise TypeError("Bearer credentials cannot be pickled. Construct one in the worker.")


_MAX_DOCUMENT = 64 * 1024


def _identity_tls(ca_bundle: str | PathLike[str] | None) -> bool | ssl.SSLContext:
    return True if ca_bundle is None else ssl.create_default_context(cafile=str(ca_bundle))


def _request_json(
    method: str,
    url: str,
    *,
    verify: bool | ssl.SSLContext,
    error: type[NomadError],
    form: dict[str, str] | None = None,
) -> tuple[int, dict[str, object]]:
    failure = "The identity service returned invalid JSON."
    try:
        with httpx.Client(
            verify=verify, timeout=httpx.Timeout(10, connect=5),
            follow_redirects=False, trust_env=False,
        ) as http, http.stream(method, url, data=form, headers={"Accept-Encoding": "identity"}) as response:
            if response.status_code not in (200, 400):
                return response.status_code, {}
            if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                raise error("The identity service returned an unsupported encoding.")
            body = bytearray()
            for chunk in response.iter_bytes(chunk_size=16 * 1024):
                if len(body) + len(chunk) > _MAX_DOCUMENT:
                    raise error("The identity service response exceeded the size limit.")
                body.extend(chunk)
            document = json.loads(body)
            if isinstance(document, dict):
                return response.status_code, document
    except (ValueError, RecursionError):
        pass
    except httpx.HTTPError:
        # Drop the HTTP exception because its request can contain credentials.
        failure = "Could not reach the identity service."
    raise error(failure)


@dataclass(frozen=True, repr=False)
class _Tokens:
    access: str
    refresh: str | None
    refresh_at: float


def _read_tokens(
    document: dict[str, object],
    *,
    started: float,
    margin: float,
    error: type[NomadError],
    previous_refresh: str | None = None,
    renew_with_login: bool = False,
) -> _Tokens:
    access = document.get("access_token")
    lifetime = document.get("expires_in")
    token_type = document.get("token_type")
    refresh = None if renew_with_login else document.get("refresh_token", previous_refresh)
    if (
        not isinstance(access, str) or not _is_token(access)
        or not isinstance(token_type, str) or token_type.lower() != "bearer"
        or type(lifetime) is not int or not 0 < lifetime <= 2**31 - 1
        or (refresh is not None and not _is_token(refresh))
    ):
        raise error("The identity service returned an invalid token response.")
    expires_at = started + lifetime
    if monotonic() >= expires_at:
        raise error("The identity service returned an expired access token.")
    lead = min(margin, lifetime / 2) if renew_with_login or refresh is not None else 0
    assert refresh is None or isinstance(refresh, str)
    return _Tokens(access, refresh, expires_at - lead)


class _TokenSession:
    """Serialize acquisition and renewal for one credential's token cache."""

    def __init__(
        self,
        error: type[NomadError],
        required: Callable[[], NomadError],
        *,
        block_failed_sign_in: bool = False,
    ) -> None:
        self._error = error
        self._required = required
        self._block_failed_sign_in = block_failed_sign_in
        self._tokens: _Tokens | None = None
        self._blocked = False
        self._failed_at = float("-inf")
        self._lock = Lock()

    def require_sign_in(self) -> NoReturn:
        """Clear the session during an exchange and require explicit authentication."""
        self._tokens = None
        self._blocked = True
        raise self._required()

    def _sign_in(self, sign_in: Callable[[], _Tokens]) -> _Tokens:
        try:
            return sign_in()
        except BaseException:
            if self._block_failed_sign_in and self._tokens is None:
                self._blocked = True
            raise

    def authenticate(self, sign_in: Callable[[], _Tokens]) -> None:
        with self._lock:
            self._tokens = self._sign_in(sign_in)
            self._blocked = False
            self._failed_at = float("-inf")

    def access_token(
        self,
        sign_in: Callable[[], _Tokens],
        renew: Callable[[_Tokens], _Tokens],
    ) -> str:
        requested_at = monotonic()
        with self._lock:
            if self._blocked:
                raise self._required()
            tokens = self._tokens
            if tokens is not None and monotonic() < tokens.refresh_at:
                return tokens.access
            if requested_at <= self._failed_at:
                raise self._error("NOMAD token refresh failed. Retry the operation.")
            try:
                self._tokens = self._sign_in(sign_in) if tokens is None else renew(tokens)
            except self._error:
                self._failed_at = monotonic()
                raise
            return self._tokens.access


class PasswordCredential:
    """Exchange a NOMAD username and password for a deployment-bound token.

    Supply the credentials as a pair or set NOMAD_USERNAME and NOMAD_PASSWORD.
    Construction reads the pair once. The credential retains it in memory for
    on-demand renewal through the deployment's password grant.

    ``requested_scopes`` is sent as the OAuth ``scope`` form field. Standard
    NOMAD ignores it and issues the account's full permissions. Use
    ``NomadClient(enforced_scopes=...)`` for a reliable local restriction.
    """

    def __init__(
        self,
        *,
        username: str | None = None,
        password: str | None = None,
        endpoint: str = "prod",
        ca_bundle: str | PathLike[str] | None = None,
        refresh_margin: float = 30,
        requested_scopes: Iterable[Scope | str] | None = None,
    ) -> None:
        if username is None and password is None:
            username = os.environ.get("NOMAD_USERNAME")
            password = os.environ.get("NOMAD_PASSWORD")
        if not isinstance(username, str) or not username or not isinstance(password, str) or not password:
            raise ValueError("Provide both username and password, or set both NOMAD_USERNAME and NOMAD_PASSWORD.")
        if not isfinite(refresh_margin) or refresh_margin < 0:
            raise ValueError("refresh_margin must be finite and nonnegative.")
        self._requested_scopes = _scope_names(requested_scopes)
        self._endpoint = normalize_endpoint(endpoint)
        self._username = username
        self._password = password
        self._verify = _identity_tls(ca_bundle)
        self._refresh_margin = refresh_margin
        self._session = _TokenSession(
            PasswordAuthenticationError,
            lambda: PasswordAuthenticationError(
                "NOMAD rejected password sign-in. Check the account and deployment settings, "
                "then call credential.authenticate() or create a new credential."
            ),
        )

    @property
    def requested_scopes(self) -> tuple[str, ...] | None:
        """Return the scope names sent at sign-in, or None when the field is omitted."""
        return self._requested_scopes

    @property
    def granted_scopes(self) -> None:
        """Return None because NOMAD does not report the token's grants."""
        return None

    def _sign_in(self) -> _Tokens:
        started = monotonic()
        form = {"grant_type": "password", "username": self._username, "password": self._password}
        if self._requested_scopes is not None:
            form["scope"] = " ".join(self._requested_scopes)
        status, document = _request_json(
            "POST", self._endpoint + "/auth/token",
            verify=self._verify, error=PasswordAuthenticationError, form=form,
        )
        if status in (401, 403) or (status == 400 and document.get("error") == "invalid_grant"):
            self._session.require_sign_in()
        if status != 200:
            raise PasswordAuthenticationError(f"NOMAD password sign-in failed with HTTP {status}.")
        return _read_tokens(
            document, started=started, margin=self._refresh_margin,
            error=PasswordAuthenticationError, renew_with_login=True,
        )

    def _renew(self, _tokens: _Tokens) -> _Tokens:
        return self._sign_in()

    def authenticate(self) -> None:
        """Repeat the password exchange and cache the returned access token."""
        self._session.authenticate(self._sign_in)

    def _get_token(self, *, endpoint: str, scopes: frozenset[Scope]) -> str:
        _require_endpoint(self._endpoint, endpoint)
        return self._session.access_token(self._sign_in, self._renew)

    def __reduce_ex__(self, protocol: int) -> object:
        raise TypeError("Password credentials cannot be pickled. Construct one in the worker.")
