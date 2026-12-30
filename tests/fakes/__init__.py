# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Fakes for offline tests: a stand-in NOMAD deployment and reply builders."""

from .nomad import FakeNomad, nomad_info, not_found

__all__ = ['FakeNomad', 'nomad_info', 'not_found']
