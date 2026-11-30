"""my_lab.py: one group's sections, built on the lab's shared schemas.py.

Subclasses inherit every quantity, subsection, and normalize() of their base and add
their own. They become sections of their own in NOMAD that extend the base sections.
"""

from typing import Annotated, Literal

from nomad_python_api.units import Quantity
from nomad_python_api.schema import unit
from schemas import LabSample, XRDScan          # the shared schemas.py


class AnnealedSample(LabSample):
    """A sample after a furnace anneal."""

    anneal_time: Annotated[Quantity, unit("minute")]
    atmosphere: Literal["N2", "Ar", "O2", "vacuum"]


class GrazingXRDScan(XRDScan):
    """XRD at grazing incidence, for thin films."""

    incidence_angle: Annotated[Quantity, unit("degree")]

    def normalize(self) -> None:
        super().normalize()                      # wavelength, d-spacings, number of peaks
        if self.method is None:
            self.method = "GIXRD"
