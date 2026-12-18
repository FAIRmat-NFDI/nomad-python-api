"""Python package for the NOMAD REST API.

The package is built up feature by feature; see ``README.md`` in this folder for its map.
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("nomad-python-api")
except PackageNotFoundError:  # running from a source tree without an install
    __version__ = "0+unknown"

__all__ = ["__version__"]
