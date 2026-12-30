# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The package itself: its version, from the git tag, and a light import."""

import importlib.metadata
import subprocess
import sys

from packaging.version import Version

import nomad_python_api


def test_version_comes_from_the_installed_metadata() -> None:
    # setuptools_scm sets it from the git tag; between tags it is a dev version.
    assert nomad_python_api.__version__ == importlib.metadata.version(
        'nomad-python-api'
    )
    assert Version(nomad_python_api.__version__)


def test_import_stays_light() -> None:
    # Importing the package must not pull in NOMAD's FastAPI app; a fresh interpreter shows what one import loads.
    code = (
        'import sys; from nomad_python_api import NomadClient; '
        "print('nomad.app' in sys.modules, 'fastapi' in sys.modules)"
    )
    loaded = subprocess.run(
        [sys.executable, '-c', code], capture_output=True, text=True, check=True
    ).stdout
    assert loaded.split() == ['False', 'False']
