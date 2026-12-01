"""Typed identity bindings for native NOMAD data and archives."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from hashlib import sha256
from typing import TYPE_CHECKING, Generic, TypeVar

from nomad.datamodel import EntryArchive
from nomad.metainfo import MSection

if TYPE_CHECKING:
    from ._objects import Entry

_DataT = TypeVar("_DataT", bound=MSection, covariant=True)
_ArchiveT = TypeVar("_ArchiveT", bound=EntryArchive, covariant=True)


@dataclass(frozen=True, slots=True)
class DataModelBinding(Generic[_DataT]):
    """An explicitly injected native model for an entry's ``archive.data``.

    Generated schema modules can create a locally distinct Metainfo class for the
    same qualified definition as a project schema processed by NOMAD. A binding
    therefore records the qualified definition as its wire identity; passing a
    class directly to ``data_as_model`` keeps the stricter ``isinstance`` gate.
    """

    model: type[_DataT]
    _fingerprint: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.model, type) or not issubclass(self.model, MSection):
            raise TypeError("model must be a native NOMAD MSection class.")
        object.__setattr__(self, "_fingerprint", _definition_fingerprint(self.model))

    def bind(self, entry: Entry) -> _DataT:
        """Validate and return the entry's unchanged native ``data`` section."""
        return entry.data_as_model(self)

    @property
    def definition_name(self) -> str:
        """The qualified Metainfo identity expected from the deployment."""
        return self.model.m_def.qualified_name()

    def matches_definition(self, model: type[MSection]) -> bool:
        """Whether another native class has the same stable Metainfo shape."""
        return (
            model.m_def.qualified_name() == self.definition_name
            and _definition_fingerprint(model) == self._fingerprint
        )


def _definition_fingerprint(model: type[MSection]) -> str:
    definition = model.m_def
    quantities = {
        name: {
            "type": str(quantity.type),
            "unit": str(quantity.unit) if quantity.unit is not None else None,
            "shape": list(quantity.shape or []),
        }
        for name, quantity in definition.all_quantities.items()
    }
    subsections = {
        name: {
            "target": subsection.sub_section.qualified_name(),
            "repeats": subsection.repeats,
        }
        for name, subsection in definition.all_sub_sections.items()
    }
    bases = [base.qualified_name() for base in definition.base_sections]
    payload = json.dumps(
        {"bases": bases, "quantities": quantities, "subsections": subsections},
        sort_keys=True,
        separators=(",", ":"),
    )
    return sha256(payload.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class ArchiveModelBinding(Generic[_ArchiveT]):
    """A typed view declaration for a complete native ``EntryArchive``.

    ``data_model`` is optional because a standard NOMAD archive may have no
    ``data`` section. When supplied, it is validated after the complete archive
    is loaded. The returned object is NOMAD's native ``EntryArchive``.
    """

    data_model: DataModelBinding[MSection] | type[MSection] | None = None

    def __post_init__(self) -> None:
        value = self.data_model
        if value is not None and not isinstance(value, DataModelBinding):
            if not isinstance(value, type) or not issubclass(value, MSection):
                raise TypeError("data_model must be a DataModelBinding or native MSection class.")

    def bind(self, entry: Entry) -> _ArchiveT:
        """Load, validate, and return the entry's complete native archive."""
        return entry.archive_as_model(self)


__all__ = ["ArchiveModelBinding", "DataModelBinding"]
