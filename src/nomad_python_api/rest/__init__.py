"""NOMAD's REST API, one typed callable per route, generated from nomad-lab's own routes.

``client.rest.<group>.<name>(...)``; see ``rest/_generated/README.md`` for what is generated and
``rest/overrides.py`` for the hand-written route policy.
"""

from .client import RestClient, RestGroup, RestOperation, call, operation, parsed
from .models import Pagination, empty_if_none, nomad_model, record, tolerant

__all__ = ["Pagination", "RestClient", "RestGroup", "RestOperation", "call", "empty_if_none", "nomad_model", "operation", "parsed", "record",
           "tolerant"]
