# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The home page's example."""

from __future__ import annotations

import pytest
from fixtures import FakeNomad
from fixtures.samples import search


def test_the_home_page_example(
    central: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    central.route('POST', '/entries/query', search)
    # --8<-- [start:home]
    from nomad_python_api import NomadClient
    from nomad_python_api.api.entries import post_entries_metadata_query
    from nomad_python_api.models import Metadata

    with NomadClient() as client:  # NOMAD Central; public data needs no account
        found = post_entries_metadata_query.sync(
            client=client,
            body=Metadata(query={'results.material.elements:all': ['Si', 'O']}),
        )
    print(f'{found.pagination.total} entries contain Si and O')
    # --8<-- [end:home]
    assert capsys.readouterr().out == '2 entries contain Si and O\n'
