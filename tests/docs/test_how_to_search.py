# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""How-to: search entries, choose what comes back, and page through all results."""

from __future__ import annotations

import json

import pytest
from fixtures import FakeNomad
from fixtures.samples import ENTRIES, search


def test_search_and_choose_the_fields(
    central: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    central.route('POST', '/entries/query', search)
    from nomad_python_api import NomadClient

    client = NomadClient()
    # --8<-- [start:query]
    from nomad_python_api.api.entries import post_entries_metadata_query
    from nomad_python_api.models import Metadata

    search_request = Metadata(
        owner='public',  # or "visible" (public + yours), "user" (yours), "shared"
        query={
            'results.material.elements:all': ['Si', 'O'],  # contains both
            'results.method.simulation.program_name': 'VASP',
        },
        required={
            'include': [
                'entry_id',
                'mainfile',
                'results.material.chemical_formula_reduced',
            ]
        },
        pagination={'page_size': 50, 'order_by': 'upload_create_time', 'order': 'desc'},
    )
    found = post_entries_metadata_query.sync(client=client, body=search_request)
    print(found.pagination.total, len(found.data))
    # --8<-- [end:query]
    client.close()
    sent = json.loads(central.last.content)
    assert sent['query']['results.material.elements'] == {
        'all': ['Si', 'O']
    }  # NOMAD's model, normalised
    assert sent['required']['include'][0] == 'entry_id'
    assert capsys.readouterr().out == '2 2\n'


def test_page_through_every_result(central: FakeNomad) -> None:
    central.route('POST', '/entries/query', search)
    from nomad_python_api import NomadClient
    from nomad_python_api.api.entries import post_entries_metadata_query
    from nomad_python_api.models import Metadata

    client = NomadClient()
    # --8<-- [start:paginate]
    entry_ids = []
    after = None
    while True:
        page = post_entries_metadata_query.sync(
            client=client,
            body=Metadata(
                query={'results.material.elements:all': ['Si', 'O']},
                required={'include': ['entry_id']},
                pagination={'page_size': 1000, 'page_after_value': after},
            ),
        )
        entry_ids += [entry['entry_id'] for entry in page.data]
        after = page.pagination.next_page_after_value
        if after is None:  # the last page
            break
    # --8<-- [end:paginate]
    client.close()
    assert entry_ids == [entry['entry_id'] for entry in ENTRIES]
