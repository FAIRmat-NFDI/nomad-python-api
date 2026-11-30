"""Native NOMAD Metainfo tools for defining local schema classes.

Schema classes use the same API as NOMAD plugins. This module only re-exports
the canonical Metainfo building blocks; it does not maintain an SDK-specific
schema language or registry.
"""

from __future__ import annotations

from typing import Any

from nomad.metainfo import MSection, Quantity, Reference, Section, SubSection

from .units import unit

CustomSection = MSection
Ref = Reference


def normalize(section: MSection, archive: MSection | None = None, logger: Any = None) -> None:
    """Run a section's native normalizer explicitly.

    Normalization is not run automatically before uploads because plugin
    normalizers may depend on server files, configuration, or services.
    """
    method = getattr(section, "normalize", None)
    if callable(method):
        method(archive or section.m_root(), logger)


__all__ = [
    "CustomSection",
    "MSection",
    "Quantity",
    "Ref",
    "Reference",
    "Section",
    "SubSection",
    "normalize",
    "unit",
]
