"""schemas.py: the custom schema sections the lab's scripts work with.

Three sections of one schema: a sample, an XRD scan of it, and the scan's fitted
peaks. A scan references its sample and contains its peaks; normalize() fills the
values a scan can compute from its own data before the SDK uploads it.
"""

import math
from datetime import datetime
from typing import Annotated, Literal

from nomad_python_api import units as u
from nomad_python_api.schema import CustomSection, Ref, unit
from nomad_python_api.units import Quantity
from nomad.datamodel import data
from runschema.system import System

CU_K_ALPHA = 1.5406 * u.angstrom               # the lab diffractometer's X-ray wavelength


class LabSample(CustomSection, data.EntryData):
    """A wafer sample prepared in the lab."""

    sample_id: str
    mass: Annotated[Quantity, unit("mg")]
    anneal_T: Annotated[Quantity, unit("kelvin")]
    simulation: Ref[System]                    # a structure computed in another project


class Peak(CustomSection):
    """One fitted diffraction peak."""

    position: Annotated[Quantity, unit("degree")]
    intensity: float
    d_spacing: Annotated[Quantity, unit("angstrom")]

    def normalize(self) -> None:
        """Runs first, for every peak: reject data the fit cannot have produced."""
        if self.intensity is not None and self.intensity < 0:
            raise ValueError(f"Peak at {self.position}: intensity cannot be negative.")


class XRDScan(CustomSection, data.EntryData):
    """An X-ray diffraction scan of a sample."""

    sample: Ref[LabSample]
    method: Literal["XRD", "GIXRD"]
    measured_at: datetime
    wavelength: Annotated[Quantity, unit("angstrom")]
    n_peaks: int
    peaks: list[Peak]

    def normalize(self) -> None:
        """Runs after the peaks: the wavelength, Bragg's law for each peak, and the number of peaks."""
        if self.wavelength is None:
            self.wavelength = CU_K_ALPHA
        for peak in self.peaks:
            theta = math.radians(peak.position.magnitude) / 2
            peak.d_spacing = self.wavelength / (2 * math.sin(theta))
        self.n_peaks = len(self.peaks)
