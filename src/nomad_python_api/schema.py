"""Native NOMAD Metainfo tools for defining local schema classes.

Schema classes use the same API as NOMAD plugins. This module only re-exports
the canonical Metainfo building blocks; it does not maintain an SDK-specific
schema language or registry.
"""

from __future__ import annotations

from typing import Any

from nomad.metainfo import MSection, Quantity, Reference, Section, SubSection

from .units import unit


class _LocalLogger:
    """NOMAD normalizers log ``logger.warning("text", key=value)``; forward that to Python logging."""

    def __init__(self) -> None:
        import logging

        self._logger = logging.getLogger("nomad_python_api.normalize")

    def _log(self, level: str, message: Any, *args: Any, **fields: Any) -> None:
        fields.pop("exc_info", None)
        extra = " ".join(f"{key}={value!r}" for key, value in fields.items())
        getattr(self._logger, level)(f"{message} {extra}".strip(), *args)

    def __getattr__(self, level: str) -> Any:
        if level in ("debug", "info", "warning", "warn", "error", "exception", "critical"):
            return lambda message, *args, **fields: self._log("warning" if level == "warn" else level,
                                                             message, *args, **fields)
        raise AttributeError(level)


def normalize(section: MSection, archive: MSection | None = None, logger: Any = None) -> None:
    """Run a section's native normalizer locally, as NOMAD would on the server.

    Normalization is not run automatically before uploads because plugin
    normalizers may depend on server files, configuration, or services. NOMAD's own
    normalizers (base sections, ELN) expect an archive with ``metadata``: the section's
    archive is used when it has one, otherwise a temporary one (the section is not moved).
    Log messages go to the ``nomad_python_api.normalize`` logger.
    """
    method = getattr(section, "normalize", None)
    if not callable(method):
        return
    if archive is None:
        from nomad.datamodel import EntryArchive, EntryMetadata

        root = section.m_root()
        if isinstance(root, EntryArchive):
            if root.metadata is None:
                root.metadata = EntryMetadata()
            archive = root
        else:
            archive = EntryArchive(metadata=EntryMetadata())
    method(archive, logger if logger is not None else _LocalLogger())


__all__ = [
    "MSection",
    "Quantity",
    "Reference",
    "Section",
    "SubSection",
    "normalize",
    "unit",
]
