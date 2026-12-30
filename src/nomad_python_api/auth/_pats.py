# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Personal access tokens: create, list, rotate, and revoke them (``client.pats``).

Built on the generated ``auth`` operations (``/auth/pats``). A new token's secret is returned
once, inside an ``IssuedPat``, and never shown in ``repr`` or messages.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from datetime import datetime
from typing import TYPE_CHECKING, Literal, NoReturn, SupportsIndex

from .. import models
from .._scopes import Scope
from ..api.auth import (
    create_pat_endpoint,
    get_pat_endpoint,
    list_pat_endpoint,
    revoke_pat_endpoint,
    rotate_pat_endpoint,
)
from ..types import Caller
from ._credentials import TokenCredential

if TYPE_CHECKING:
    from ..models import PATCreationResponse, PATResponse

PatOrder = Literal[
    'created_asc',
    'created_desc',
    'expires_asc',
    'expires_desc',
    'last_used_asc',
    'last_used_desc',
    'name_asc',
    'name_desc',
]

_KNOWN_SCOPES = {scope.value: scope for scope in Scope}


class IssuedPat:
    """A personal access token NOMAD has just created or rotated, with its secret.

    NOMAD shows the secret only once. Use it right away with ``credential()``, or store it with
    ``raw_token()`` in a secret store; it never appears in ``repr`` or ``str``.

    Attributes:
        pat: NOMAD's description of the token (``PATResponse``): ``id``, ``name``, ``scopes``,
            ``created_at``, ``expired_at``, ... without the secret.
    """

    __slots__ = ('_raw_token', 'pat')

    def __init__(self, reply: PATCreationResponse) -> None:
        self.pat: PATResponse = reply.pat
        self._raw_token = reply.raw_token

    def credential(self) -> TokenCredential:
        """A ``TokenCredential`` for the new token, knowing its ID and granted scopes."""
        return TokenCredential(
            self._raw_token,
            pat_id=self.pat.id,
            granted_scopes=[
                _KNOWN_SCOPES[name] for name in self.pat.scopes if name in _KNOWN_SCOPES
            ],
        )

    def raw_token(self) -> str:
        """The secret itself, to store somewhere safe. NOMAD cannot show it again."""
        return self._raw_token

    def __repr__(self) -> str:
        return f'IssuedPat(id={self.pat.id!r}, name={self.pat.name!r}, token=<hidden>)'

    def __reduce_ex__(self, protocol: SupportsIndex) -> NoReturn:
        raise TypeError('Issued tokens cannot be pickled. Store raw_token() instead.')


class PatOperations:
    """The signed-in account's personal access tokens: ``client.pats``.

    Example::

        issued = client.pats.create("CI", [Scope.ENTRIES_READ], expires_in_days=30)
        ci = NomadClient(credential=issued.credential())
        for pat in client.pats.list(state="active"):
            print(pat.name, pat.expired_at)
        client.pats.revoke(issued.pat.id)

    Each method needs a ``tokens:*`` scope: ``tokens:create`` to create, ``tokens:read`` to list
    and get, ``tokens:delete`` to revoke, and both ``tokens:create`` and ``tokens:delete`` to
    rotate. NOMAD gives these scopes to a sign-in (browser or password), never to a personal
    access token, so a client signed in with a token can't manage tokens. A client with
    ``enforced_scopes`` refuses the others before sending.
    """

    __slots__ = ('_client',)

    def __init__(self, client: Caller) -> None:
        self._client = client

    def create(
        self,
        name: str,
        scopes: Iterable[Scope | str],
        *,
        description: str | None = None,
        expires_in_days: int | None = 30,
    ) -> IssuedPat:
        """Create a token for the signed-in account.

        Args:
            name: A name to recognise the token by, for example where it is used.
            scopes: What the token may do, such as ``Scope.ENTRIES_READ`` or ``"entries:read"``.
            description: An optional longer note.
            expires_in_days: Days until the token expires (NOMAD's default: 30); ``None`` for a
                token that never expires, where the deployment allows it.

        Returns:
            The new token and its secret, shown only this once.

        Raises:
            ValueError: NOMAD's own rules for a new token refuse it, checked before sending
                with nomad-lab's ``validate_creation``: no scopes, an unknown scope, a
                ``tokens:*`` scope (a token can't manage tokens), or a lifetime of zero days
                or less. The deployment's longest lifetime is checked by NOMAD itself.
        """
        names = [scope.value if isinstance(scope, Scope) else scope for scope in scopes]
        if isinstance(scopes, str) or not all(isinstance(n, str) for n in names):
            raise TypeError('scopes must be a list of Scope members or scope names.')
        # NOMAD's own check, so the rules stay NOMAD's. Loading it costs nothing extra here: the
        # request model below comes from NOMAD's auth router, which loads the same module.
        from nomad.auth.pat import validate_creation  # noqa: PLC0415

        validate_creation(
            scopes=names,
            expires_in_days=expires_in_days,
            valid_scopes=[scope.value for scope in Scope],
            max_lifetime_days=None,  # the deployment's setting: NOMAD checks it
        )
        body = models.PATCreateRequest.model_validate(
            {
                'metadata': {
                    'name': name,
                    'scopes': names,
                    'description': description,
                },
                'expires_in_days': expires_in_days,
            }
        )
        return IssuedPat(create_pat_endpoint.sync(client=self._client, body=body))

    def list(  # noqa: PLR0913 (NOMAD's filters, one keyword each)
        self,
        *,
        search: str | None = None,
        state: Literal['active', 'inactive'] | None = None,
        revoked: bool | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
        last_used_after: datetime | None = None,
        last_used_before: datetime | None = None,
        expires_after: datetime | None = None,
        expires_before: datetime | None = None,
        order_by: PatOrder | None = None,
        page_size: int = 100,
    ) -> Iterator[PATResponse]:
        """The signed-in account's tokens that match the filters, newest first by default.

        Pages are fetched as you iterate, ``page_size`` tokens at a time. The secrets are never
        part of the reply.

        Args:
            search: Part of the token's name, ignoring case.
            state: ``"active"`` or ``"inactive"`` (expired or revoked).
            revoked: Only revoked (``True``) or not revoked (``False``) tokens.
            created_after, created_before, last_used_after, last_used_before, expires_after,
                expires_before: Time limits.
            order_by: The order, for example ``"expires_asc"``.
            page_size: Tokens per request.
        """
        if page_size < 1:
            raise ValueError('page_size must be at least 1.')
        seen, page = 0, 1
        while True:
            reply = list_pat_endpoint.sync(
                client=self._client,
                search=search,
                state=state,
                revoked=revoked,
                created_after=created_after,
                created_before=created_before,
                last_used_after=last_used_after,
                last_used_before=last_used_before,
                expires_after=expires_after,
                expires_before=expires_before,
                order_by=order_by,
                page_size=page_size,
                page=page,
            )
            yield from reply.data
            seen += len(reply.data)
            if not reply.data or seen >= reply.pagination.total:
                return
            page += 1

    def get(self, pat_id: str) -> PATResponse:
        """One token's description, without its secret."""
        return get_pat_endpoint.sync(pat_id, client=self._client)

    def rotate(self, pat_id: str) -> IssuedPat:
        """Replace a token with a new one of the same name and scopes; the old one stops working.

        Returns:
            The new token and its secret, shown only this once.
        """
        return IssuedPat(rotate_pat_endpoint.sync(pat_id, client=self._client))

    def revoke(self, pat_id: str) -> None:
        """Revoke a token: it stops working at once."""
        revoke_pat_endpoint.sync(pat_id, client=self._client)

    def __repr__(self) -> str:
        return 'PatOperations()'
