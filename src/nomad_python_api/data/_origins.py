"""Where a generated schema class came from, so ``schema=LabZeiss`` needs no IDs.

Modules written by ``SchemaPackage.to_module()`` / ``nomad-api schema generate`` call
``register_schema_origin`` for each class. Only those generated classes are recorded; classes
from nomad-lab or plugins are never modified or registered.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from weakref import WeakKeyDictionary

__all__ = ["SchemaOrigin", "origin_for", "origin_of", "register_schema_origin"]


@dataclass(frozen=True)
class SchemaOrigin:
    """The schema file a generated class was made from, on one deployment."""

    name: str                           # the section's name in the file
    upload_id: str                      # the project holding the schema file
    path: str                           # the schema file in that project
    schema_entry_id: str | None = None  # NOMAD indexes the class as "entry_id:<this>.<name>"
    definition_id: str | None = None    # NOMAD's ID of the definition, when known (pins the version)
    endpoint: str | None = None         # the deployment's API URL

    @property
    def qualified_name(self) -> str | None:
        """The name NOMAD's search index uses for this class (``section_defs.definition_qualified_name``)."""
        return f"entry_id:{self.schema_entry_id}.{self.name}" if self.schema_entry_id else None


_ORIGINS: WeakKeyDictionary[type, SchemaOrigin] = WeakKeyDictionary()


def register_schema_origin(cls: type, **origin: Any) -> None:
    """Record where a generated class came from (called by generated modules)."""
    _ORIGINS[cls] = SchemaOrigin(**origin)


def origin_for(data: Any, cls: Any) -> SchemaOrigin | None:
    """The origin that applies on ``data``'s deployment.

    Classes stored with ``project.schemas.create`` are recorded per client; a generated
    module's origin applies only on the deployment it was generated from.
    """
    if data is not None:
        try:
            found = data._origins.get(cls)
        except (AttributeError, TypeError):
            found = None
        if found is not None:
            return found
    origin = origin_of(cls)
    if origin is None or data is None or not origin.endpoint:
        return origin
    return origin if origin.endpoint.rstrip("/") == data.endpoint.rstrip("/") else None


def origin_of(cls: Any) -> SchemaOrigin | None:
    """The recorded origin of a generated class, or None."""
    try:
        return _ORIGINS.get(cls)
    except TypeError:
        return None
