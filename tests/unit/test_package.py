"""The package itself: version metadata and a light import."""

import subprocess
import sys

import nomad_python_api


def test_version_comes_from_the_installed_metadata() -> None:
    assert nomad_python_api.__version__.startswith("0.1.0")


def test_import_stays_light() -> None:
    # Importing the package must not pull in NOMAD's FastAPI app; a fresh interpreter shows what one import loads.
    code = (
        "import sys; from nomad_python_api import NomadClient; "
        "print('nomad.app' in sys.modules, 'fastapi' in sys.modules)"
    )
    loaded = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout
    assert loaded.split() == ["False", "False"]
