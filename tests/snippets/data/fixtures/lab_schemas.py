"""schemas.py: the custom schema sections the lab's scripts work with."""

from datetime import datetime
from typing import Annotated, Literal

from nomad_python_api.models import data, runschema
from nomad_python_api.schema import CustomSection, Ref, unit
from nomad_python_api.units import Quantity


class LabSample(CustomSection, data.EntryData):
    """A wafer sample prepared in the lab."""

    sample_id: str
    mass: Annotated[Quantity, unit("mg")]
    anneal_T: Annotated[Quantity, unit("kelvin")]
    simulation: Ref[runschema.System]


class Peak(CustomSection):
    """One fitted diffraction peak."""

    position: Annotated[Quantity, unit("degree")]
    intensity: float


class XRDScan(CustomSection, data.EntryData):
    """An X-ray diffraction scan of a sample."""

    sample: Ref[LabSample]
    method: Literal["XRD", "GIXRD"]
    measured_at: datetime
    peaks: list[Peak]
