# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Shared fixtures for offline tests: a stand-in NOMAD deployment, a client and a pipeline
wired to it, and reply builders."""

from .nomad import (
    BASE_URL,
    FakeNomad,
    fake_client,
    fake_pipeline,
    nomad_info,
    not_found,
)

__all__ = [
    'BASE_URL',
    'FakeNomad',
    'fake_client',
    'fake_pipeline',
    'nomad_info',
    'not_found',
]
