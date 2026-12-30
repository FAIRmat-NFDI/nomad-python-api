# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""NOMAD's permission scopes, used to check an operation before it is sent.

``Scope`` is NOMAD's own enum (``nomad.auth.scopes``), re-exported rather than copied, so the package
always knows exactly the scopes that the installed NOMAD release declares::

    >>> Scope.UPLOADS_READ.value, Scope.UPLOADS_READ.resource, Scope.UPLOADS_READ.action
    ('uploads:read', 'uploads', 'read')
    >>> scope_names({Scope.UPLOADS_WRITE, Scope.ENTRIES_READ})
    'entries:read, uploads:write'
    >>> as_scopes(["uploads:read"]) == {Scope.UPLOADS_READ}
    True
"""

from __future__ import annotations

from collections.abc import Iterable

from nomad.auth.scopes import Scope

__all__ = ['Scope', 'as_scopes', 'scope_names']


def scope_names(scopes: Iterable[Scope]) -> str:
    """Scopes as a sorted, comma-separated list for messages, e.g. ``"uploads:read, uploads:write"``."""
    return ', '.join(sorted(scope.value for scope in scopes))


_BY_VALUE: dict[str, Scope] = {scope.value: scope for scope in Scope}


def as_scopes(values: Iterable[str]) -> frozenset[Scope]:
    """Scope members for ``resource:action`` strings, e.g. from a route record (``KeyError`` if unknown)."""
    return frozenset(_BY_VALUE[value] for value in values)
