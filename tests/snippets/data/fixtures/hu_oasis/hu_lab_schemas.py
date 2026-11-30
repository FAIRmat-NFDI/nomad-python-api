"""schemas.py for the SurfaceLabXPS schema package (hu_lab.schema_packages).

Read from https://nomad.example.org/nomad-oasis/api/v1 by the NOMAD Python SDK; edit as you need."""

from typing import Annotated, Literal

from nomad_python_api.schema import CustomSection, unit
from nomad_python_api.units import Quantity
from nomad.datamodel import data
from nomad.datamodel.metainfo.basesections import v1 as basesections


class Peak(CustomSection, data.ArchiveSection, name="hu_lab.schema_packages.xps.Peak"):
    """One fitted component of a core-level region."""

    label: str
    position: Annotated[Quantity, unit("electron_volt")]
    fwhm: Annotated[Quantity, unit("electron_volt")]
    area: float


class Region(CustomSection, data.ArchiveSection, name="hu_lab.schema_packages.xps.Region"):
    """A core-level region of an XPS measurement."""

    name: str
    pass_energy: Annotated[Quantity, unit("electron_volt")]
    binding_energy: list[Annotated[Quantity, unit("electron_volt")]]
    counts: list[float]
    peaks: list[Peak]


class XPSMeasurement(CustomSection, basesections.Measurement, data.EntryData,
                     name="hu_lab.schema_packages.xps.XPSMeasurement"):
    """An X-ray photoelectron spectroscopy measurement of a sample."""

    excitation_energy: Annotated[Quantity, unit("electron_volt")]
    analyzer: Literal["Phoibos 150", "Phoibos 100", "Scienta R4000"]
    oxide_fraction: float
    regions: list[Region]


class AngleResolvedXPS(XPSMeasurement, name="hu_lab.schema_packages.xps.AngleResolvedXPS"):
    """An XPS measurement at a tilted take-off angle."""

    take_off_angle: Annotated[Quantity, unit("degree")]
