# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Signing in to NOMAD: the credentials a ``NomadClient`` sends its requests with."""

from ._credentials import AnonymousCredential, Credential, TokenCredential

__all__ = ['AnonymousCredential', 'Credential', 'TokenCredential']
