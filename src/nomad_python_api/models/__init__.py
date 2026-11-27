"""Typed classes for NOMAD's section definitions, generated from the NOMAD release.

Every section definition of NOMAD and of the bundled schema plugins has a class here.
Archive sections are instances of these classes, so you can check what a section is,
including through inheritance::

    from nomad_python_api.models import basesections, eln

    isinstance(entry.data, eln.ELNAnalysis)        # exactly this definition, or a subclass
    isinstance(entry.data, basesections.Activity)  # every activity: analyses, processes, …

Modules (each loads on first use):

==========================  ===============================================
``datamodel``               ``EntryArchive``, ``EntryMetadata``, …
``data``                    ``ArchiveSection``, ``EntryData``, ``Schema``
``results``                 ``Results``, ``Material``, ``Properties``, …
``basesections``            ``basesections.v1``: ``Entity``, ``Activity``, ``ReadableIdentifiers``, …
``basesections_v2``         ``basesections.v2``
``eln``                     ``ELNSample``, ``ELNMeasurement``, ``ELNAnalysis``, …
``workflow``                ``Workflow``, ``Task``, ``TaskReference``, ``Link``
``metainfo_common``         Other ``nomad.datamodel.metainfo`` modules (plots, measurements, …)
``simulation_legacy``       ``nomad.datamodel.metainfo.simulation`` (the earlier built-in schema)
``runschema``               ``Run``, ``System``, ``Atoms``, ``Calculation``, ``Method``, …
``simulationworkflowschema`` ``SinglePoint``, ``GeometryOptimization``, ``MolecularDynamics``, …
``nomad_simulations``       The ``nomad-simulations`` schema
``metainfo``                NOMAD's metainfo base classes
==========================  ===============================================
"""

from __future__ import annotations

import importlib
from types import ModuleType

from ._definitions import QuantityDefinition, SectionDefinition, SubSectionDefinition, section_class

MODULES = ("datamodel", "data", "results", "basesections", "basesections_v2", "eln", "workflow",
           "metainfo_common", "simulation_legacy", "runschema", "simulationworkflowschema", "nomad_simulations",
           "metainfo", "other")


def get(name: str) -> type | None:
    """The class for a definition name as written in ``m_def``, or ``None`` if unknown.

    Accepts qualified names (``nomad.datamodel.metainfo.eln.ELNSample``), Python
    paths, and the short plugin form (``simulationworkflowschema.GeometryOptimization``).
    """
    return section_class(name)


def nomad_version() -> str:
    """The NOMAD release the classes were generated from."""
    from ._generated._index import NOMAD_VERSION

    return NOMAD_VERSION


def __getattr__(name: str) -> ModuleType:
    if name in MODULES:
        try:
            return importlib.import_module(f"{__name__}._generated.{name}")
        except ModuleNotFoundError:
            raise AttributeError(f"The generated module {name!r} is not available.") from None
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted([*MODULES, "get", "nomad_version", "QuantityDefinition", "SectionDefinition",
                   "SubSectionDefinition"])


__all__ = ["QuantityDefinition", "SectionDefinition", "SubSectionDefinition", "get", "nomad_version"]
