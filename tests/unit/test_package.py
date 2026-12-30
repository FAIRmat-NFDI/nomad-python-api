# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The package itself: its version, which follows nomad-lab, and a light import."""

import importlib.metadata
import re
import subprocess
import sys
from pathlib import Path

from packaging.version import Version

import nomad_python_api
from nomad_python_api import api

PYPROJECT = Path(__file__).resolve().parents[2] / 'pyproject.toml'


def test_the_version_is_the_nomad_lab_release_it_targets() -> None:
    # The package's version is nomad-lab's (2.0.1), or a post-release of it for package-only fixes (2.0.1.post1).
    pin = re.search(
        r'"nomad-lab(?:\[[^\]]*\])?==([^"]+)"', PYPROJECT.read_text(encoding='utf-8')
    )
    assert pin, 'pyproject.toml must pin nomad-lab with =='
    target = pin.group(1)
    assert (
        importlib.metadata.version('nomad-lab') == target == api.NOMAD_VERSION
    )  # installed, pinned, generated
    ours = Version(nomad_python_api.__version__)
    assert (
        ours.release == Version(target).release
        and ours.pre is None
        and ours.dev is None
        and ours.local is None
    )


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
