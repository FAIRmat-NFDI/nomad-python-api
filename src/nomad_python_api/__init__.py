"""Python package for the NOMAD REST API.

The package is built up feature by feature; see ``README.md`` in this folder for its map.
"""

from importlib.metadata import PackageNotFoundError, version

from ._core.http import ConnectionLimits, NetworkTimeouts, NomadTransport, RetryPolicy
from ._scopes import Scope
from .client import NomadClient

try:
    __version__ = version("nomad-python-api")
except PackageNotFoundError:  # running from a source tree without an install
    __version__ = "0+unknown"

__all__ = [
    "ConnectionLimits",
    "NetworkTimeouts",
    "NomadClient",
    "NomadTransport",
    "RetryPolicy",
    "Scope",
    "__version__",
]
