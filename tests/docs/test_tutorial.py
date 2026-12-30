# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The tutorial: find materials on NOMAD Central and download their files."""

from __future__ import annotations

import pytest
from fixtures import FakeNomad, nomad_info
from fixtures.samples import ENTRIES, raw_file, search


def test_find_materials_and_download_their_files(
    central: FakeNomad, capsys: pytest.CaptureFixture[str]
) -> None:
    central.route('GET', '/info', nomad_info(version='1.4.0'))
    central.route('POST', '/entries/query', search)
    central.route('GET', '/entries/{entry_id}/raw/{path:path}', raw_file)

    # --8<-- [start:connect]
    from nomad_python_api import NomadClient
    from nomad_python_api.api.info import get_info

    client = NomadClient()  # NOMAD Central; public data needs no account

    info = get_info.sync(client=client)
    print(f'Connected to NOMAD {info.version}')
    # --8<-- [end:connect]

    # --8<-- [start:search]
    from nomad_python_api.api.entries import post_entries_metadata_query
    from nomad_python_api.models import Metadata

    search_request = Metadata(
        owner='public',
        query={'results.material.elements:all': ['Si', 'O']},
        required={
            'include': [
                'entry_id',
                'mainfile',
                'results.material.chemical_formula_reduced',
            ]
        },
        pagination={'page_size': 10},
    )
    found = post_entries_metadata_query.sync(client=client, body=search_request)

    print(f'{found.pagination.total} entries contain Si and O')
    for entry in found.data:
        print(
            entry['entry_id'],
            entry['results']['material']['chemical_formula_reduced'],
            entry['mainfile'],
        )
    # --8<-- [end:search]

    # --8<-- [start:download]
    from pathlib import Path

    from nomad_python_api.api.entries import get_entry_raw_file

    entry = found.data[0]
    target = Path(entry['mainfile']).name  # vasprun.xml
    with open(target, 'wb') as file:
        size = get_entry_raw_file.sync(
            entry['entry_id'], entry['mainfile'], client=client, sink=file.write
        )
    print(f'Saved {target} ({size} bytes)')

    client.close()
    # --8<-- [end:download]

    assert capsys.readouterr().out.splitlines() == [  # as the tutorial shows it
        'Connected to NOMAD 1.4.0',
        '2 entries contain Si and O',
        'zQJMKax7xk384h_rx7VW_-6bRIgi O2Si SiO2/quartz/vasprun.xml',
        '8Nh3vYxRaW5mgW4cXQ1HqsEP5ePa O2Si SiO2/cristobalite/vasprun.xml',
        'Saved vasprun.xml (44 bytes)',
    ]
    assert Path('vasprun.xml').read_bytes().startswith(b'<?xml')
    assert central.requests[1].url.path == '/prod/v1/api/v1/entries/query'
    assert ENTRIES[0]['entry_id'] in str(central.last.url)
    assert 'Authorization' not in central.last.headers  # anonymous
