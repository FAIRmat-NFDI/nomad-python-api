"""zeiss_lab/schema.py: an Oasis lab's models, built on NOMAD's concepts (no extra plugin).

A sample is an Entity, annealing and XRD are Activities, and a Workflow links them.
The normalizers run on the Oasis when the plugin is installed there; locally, call
``nomad_python_api.schema.normalize(section)``.
"""

import math

from nomad.datamodel.data import EntryData
from nomad.datamodel.metainfo.basesections import CompositeSystem, Measurement, Process
from nomad.datamodel.metainfo.workflow import Workflow
from nomad.metainfo import MEnum, Quantity, Reference, SchemaPackage, SubSection

m_package = SchemaPackage()


class ZeissSample(CompositeSystem, EntryData):
    """A wafer sample of the lab (an Entity)."""

    thickness = Quantity(type=float, unit="nm")
    substrate = Quantity(type=MEnum("Si", "SiO2", "Al2O3"))


class Anneal(Process, EntryData):
    """An annealing step (an Activity that changes a sample)."""

    sample = Quantity(type=Reference(ZeissSample.m_def))
    temperature = Quantity(type=float, unit="kelvin")
    duration = Quantity(type=float, unit="minute")
    thermal_budget = Quantity(type=float, unit="kelvin*minute")

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        if self.temperature is not None and self.duration is not None:
            self.thermal_budget = self.temperature * self.duration


class Peak(Measurement):
    """One diffraction peak."""

    position = Quantity(type=float, unit="degree")
    d_spacing = Quantity(type=float, unit="angstrom")


class XRDMeasurement(Measurement, EntryData):
    """X-ray diffraction of a sample (an Activity that observes a sample)."""

    sample = Quantity(type=Reference(ZeissSample.m_def))
    wavelength = Quantity(type=float, unit="angstrom", default=1.5406)
    peaks = SubSection(sub_section=Peak, repeats=True)

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        for peak in self.peaks:                      # Bragg's law
            theta = math.radians(peak.position.magnitude) / 2
            peak.d_spacing = self.wavelength / (2 * math.sin(theta))


class AnnealAndMeasure(Workflow):
    """The lab's workflow: anneal a sample, then measure it (a core Workflow)."""


m_package.__init_metainfo__()
