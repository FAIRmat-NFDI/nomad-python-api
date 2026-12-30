# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Sample NOMAD data and route handlers for the guides' examples: small, but valid for NOMAD's models."""

from __future__ import annotations

import json
from typing import Any

import httpx

CENTRAL = 'https://nomad-lab.eu/prod/v1/api/v1'
OASIS = 'https://oasis.example.org/nomad-oasis/api/v1'

ENTRIES: list[dict[str, Any]] = [
    {
        'entry_id': 'zQJMKax7xk384h_rx7VW_-6bRIgi',
        'mainfile': 'SiO2/quartz/vasprun.xml',
        'upload_id': 'YXUIZpw5RJyV3LAsFI2MmQ',
        'results': {'material': {'chemical_formula_reduced': 'O2Si'}},
    },
    {
        'entry_id': '8Nh3vYxRaW5mgW4cXQ1HqsEP5ePa',
        'mainfile': 'SiO2/cristobalite/vasprun.xml',
        'upload_id': 'YXUIZpw5RJyV3LAsFI2MmQ',
        'results': {'material': {'chemical_formula_reduced': 'O2Si'}},
    },
]

DATASET: dict[str, Any] = {
    'dataset_id': 'mF1mJhTJQhyyc2xg7KoAFw',
    'dataset_name': 'SiO2 polymorphs',
    'dataset_type': 'owned',
}


def search(request: httpx.Request) -> dict[str, Any]:
    """``POST /entries/query`` over ``ENTRIES``, a page at a time with ``page_after_value`` as the cursor."""
    query = json.loads(request.content)
    pagination = query.get('pagination') or {}
    size, after = pagination.get('page_size', 10), pagination.get('page_after_value')
    first = [entry['entry_id'] for entry in ENTRIES].index(after) + 1 if after else 0
    page = ENTRIES[first : first + size]
    more = first + size < len(ENTRIES)
    return {
        'owner': query.get('owner', 'visible'),
        'query': query.get('query', {}),
        'pagination': {
            'page_size': size,
            'total': len(ENTRIES),
            'next_page_after_value': page[-1]['entry_id'] if more else None,
        },
        'data': page,
    }


def rawdir(request: httpx.Request, entry_id: str) -> dict[str, Any]:
    """``GET /entries/{entry_id}/rawdir``: the files of one entry."""
    return {
        'entry_id': entry_id,
        'data': {
            'entry_id': entry_id,
            'mainfile': 'SiO2/quartz/vasprun.xml',
            'files': [
                {'path': 'SiO2/quartz/vasprun.xml', 'size': 40},
                {'path': 'SiO2/quartz/OUTCAR', 'size': 12},
            ],
        },
    }


def archive(request: httpx.Request, entry_id: str) -> dict[str, Any]:
    """``POST /entries/{entry_id}/archive/query``: the parts of the archive that were asked for."""
    return {
        'entry_id': entry_id,
        'data': {
            'entry_id': entry_id,
            'archive': {
                'results': {
                    'properties': {'electronic': {'band_gap': [{'value': 8.9e-19}]}}
                }
            },
        },
    }


def raw_file(request: httpx.Request, entry_id: str, path: str) -> httpx.Response:
    """``GET /entries/{entry_id}/raw/{path}``: the file's bytes, or a part of them."""
    data = b'<?xml version="1.0"?>\n<modeling></modeling>\n'
    offset, length = (
        int(request.url.params.get('offset', 0)),
        int(request.url.params.get('length', -1)),
    )
    return httpx.Response(
        200, content=data[offset:] if length < 0 else data[offset : offset + length]
    )


def dataset(
    request: httpx.Request, dataset_id: str = DATASET['dataset_id']
) -> dict[str, Any]:
    return {'dataset_id': dataset_id, 'data': DATASET}
