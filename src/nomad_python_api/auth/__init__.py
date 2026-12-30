# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Signing in to NOMAD: the credentials a ``NomadClient`` sends its requests with, and the
account's personal access tokens (``client.pats``)."""

from ._credentials import AnonymousCredential, Credential, TokenCredential
from ._password import PasswordCredential
from ._pats import IssuedPat, PatOperations

__all__ = [
    'AnonymousCredential',
    'Credential',
    'IssuedPat',
    'PasswordCredential',
    'PatOperations',
    'TokenCredential',
]
