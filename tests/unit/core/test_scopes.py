# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""NOMAD's scopes as this package uses them."""

import nomad.auth.scopes

from nomad_python_api import Scope
from nomad_python_api._scopes import as_scopes, scope_names


def test_scope_is_nomads_own_enum() -> None:
    assert Scope is nomad.auth.scopes.Scope
    assert Scope.UPLOADS_READ.value == 'uploads:read' and isinstance(
        Scope.UPLOADS_READ, str
    )
    assert (Scope.UPLOADS_READ.resource, Scope.UPLOADS_READ.action) == (
        'uploads',
        'read',
    )


def test_scope_names_are_sorted_for_messages() -> None:
    assert (
        scope_names({Scope.UPLOADS_WRITE, Scope.ENTRIES_READ})
        == 'entries:read, uploads:write'
    )


def test_as_scopes_maps_route_strings_to_members() -> None:
    assert as_scopes(['uploads:read', 'entries:read']) == {
        Scope.UPLOADS_READ,
        Scope.ENTRIES_READ,
    }
    assert as_scopes([]) == frozenset()
