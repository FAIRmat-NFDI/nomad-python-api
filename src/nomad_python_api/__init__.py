# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Python package for the NOMAD REST API."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version('nomad-python-api')
except PackageNotFoundError:  # running from a source tree without an install
    __version__ = '0+unknown'

__all__ = ['__version__']
