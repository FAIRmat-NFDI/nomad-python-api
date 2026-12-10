"""NOMAD's REST API, one typed callable per route, generated from nomad-lab's own routes.

``client.rest.<group>.<name>(...)``; see ``rest/_generated/README.md`` for what is generated and
``rest/overrides.py`` for the hand-written route policy.
"""

from .client import RestClient, RestGroup, RestOperation
from .models import nomad_model, tolerant

__all__ = ["RestClient", "RestGroup", "RestOperation", "nomad_model", "tolerant"]
