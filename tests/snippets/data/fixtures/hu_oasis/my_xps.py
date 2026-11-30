"""my_xps.py: a section of your own project that extends the plugin's XPSMeasurement.

The plugin stays as installed on the Oasis. Your section is published into your
project as a schema file; NOMAD resolves its base from the plugin, so the plugin's
normalizer still runs for your entries.
"""

from typing import Annotated

from hu_lab_schemas import XPSMeasurement      # written by schema_packages["hu_lab"].to_python()
from nomad_python_api.schema import unit
from nomad_python_api.units import Quantity


class DepthProfileXPS(XPSMeasurement):
    """XPS after argon sputtering, one measurement per depth step."""

    sputter_time: Annotated[Quantity, unit("second")]
    sputter_energy: Annotated[Quantity, unit("electron_volt")]

    def normalize(self) -> None:
        """Runs in your script before the upload; the plugin's normalizer runs on the Oasis after it."""
        if self.method is None:
            self.method = "XPS depth profile"
