"""Scientist-facing navigation over context-bound native NOMAD sections."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any, Generic, Protocol, TypeVar
from nomad.metainfo import MSection
from nomad.metainfo.util import MSubSectionList
from typing import Any
from nomad.metainfo import MProxy, MSection
from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator


if TYPE_CHECKING:
    from nomad.metainfo import Section as SectionDefinition

    from ._data import Data
    from ._entry import Entry
    from ._project import Project
    from ._query import EntryQuery

_TargetT = TypeVar("_TargetT", covariant=True)
_SectionT = TypeVar("_SectionT", bound=MSection)


class ReferenceTo(Protocol[_TargetT]):
    """Static contract for a native NOMAD reference to ``_TargetT``."""

    def m_proxy_resolve(self) -> _TargetT:
        """Resolve and return the native target."""
        ...


class SectionContext(Generic[_SectionT]):
    """Friendly context for one native section without wrapping its data behavior."""

    __slots__ = ("_data", "value")

    def __init__(self, data: Data, value: _SectionT) -> None:
        if not isinstance(value, MSection):
            raise TypeError("value must be a native NOMAD MSection.")
        # Validates that this value is connected to an SDK entry and deployment.
        locator = data.locator(value)
        if locator.identity.deployment.rstrip("/") != data.endpoint.rstrip("/"):
            raise ValueError("This section belongs to another NOMAD deployment.")
        self._data = data
        self.value = value

    @property
    def native(self) -> _SectionT:
        """The unchanged native NOMAD object."""
        return self.value

    @property
    def path(self) -> str:
        """Absolute path inside the owning archive."""
        return self.value.m_path()

    @property
    def definition(self) -> SectionDefinition:
        """The canonical native Metainfo definition."""
        return self.value.m_def

    @property
    def model_name(self) -> str:
        """Qualified schema name, such as ``runschema.system.System``."""
        return self.value.m_def.qualified_name()

    @property
    def entry(self) -> Entry:
        """The SDK entry that owns this section; no network request."""
        context = getattr(self.value.m_root(), "m_context", None)
        entry = getattr(context, "_entry", None)
        if entry is None:  # Defensive: constructor already validates this.
            raise ValueError("The section is not connected to an SDK entry.")
        return entry

    @property
    def project(self) -> Project:
        """The owning project; metadata may load when its properties are used."""
        return self.entry.project

    @property
    def archive(self) -> Any:
        """The owning entry's lazy archive façade."""
        return self.entry.archive

    @property
    def parent(self) -> SectionContext[MSection] | None:
        """Containing section, or ``None`` for the archive root."""
        parent = self.value.m_parent
        return self._data.context(parent) if isinstance(parent, MSection) else None

    @property
    def children(self) -> tuple[SectionContext[MSection], ...]:
        """Populated directly contained subsections, without resolving references."""
        return tuple(self.iter_children())

    def iter_children(self) -> Iterator[SectionContext[MSection]]:
        """Iterate populated direct children in schema order."""
        for subsection in self.value.m_def.all_sub_sections.values():
            child = getattr(self.value, subsection.name, None)
            values = child if isinstance(child, (list, tuple, MSubSectionList)) else (child,)
            for value in values:
                if isinstance(value, MSection):
                    yield self._data.context(value)

    @property
    def locator(self) -> SectionLocator:
        """Serializable deployment/upload/entry/path identity."""
        return self._data.locator(self.value)

    @property
    def reference(self) -> str:
        """Portable ``nomad:`` reference without credentials or payload data."""
        return self.locator.reference()

    def resolve(self, reference: ReferenceTo[_TargetT]) -> _TargetT:
        """Resolve a typed reference through this section's authenticated client."""
        return self._data.resolve(reference)

    def referenced_by(self, *, owner: str = "visible") -> EntryQuery:
        """Entries whose archives reference this section (one server-side search)."""
        return self._data.entries_referencing(self.value, owner=owner)

    def __repr__(self) -> str:
        return f"<SectionContext {self.model_name} {self.path}>"


def show_path(section: Any, *, resolve: bool = False) -> str:
    """Where a section sits, the class of each step, and where its references point.

    Works for any section, from nomad-lab, a plugin, or your own model: it reads only
    the section's definition (``m_def``). References are shown as stored; with
    ``resolve=True`` each is followed once and its target's class and path are shown.
    The text is returned and printed.
    """
    from nomad.metainfo import MProxy, Reference

    if not isinstance(section, MSection):
        raise TypeError("show_path() takes a section, such as entry.data or entry.run[0].calculation[-1].")
    steps: list[MSection] = []
    node: MSection | None = section
    while node is not None:
        steps.append(node)
        node = node.m_parent
    steps.reverse()
    lines: list[str] = []
    root = steps[0]
    context = getattr(root, "m_context", None)
    entry = getattr(context, "_entry", None)
    if entry is not None:
        lines.append(f"entry {entry.id}" + (f" (project {entry._upload_id})" if entry._upload_id else ""))
    for depth, step in enumerate(steps[1:], start=0):
        definition = step.m_def
        path = step.m_path()
        lines.append(f"{'  ' * depth}{path}  {definition.name}  ({definition.qualified_name()})")
    indent = "  " * max(len(steps) - 1, 0)
    for name, quantity in section.m_def.all_quantities.items():
        if not isinstance(quantity.type, Reference) or not section.m_is_set(quantity):
            continue
        raw = section.__dict__.get(name, section.m_get(quantity))     # as stored, before resolving
        value = section.m_get(quantity)
        raws = raw if isinstance(raw, list) else [raw]
        for position, item in enumerate(value if isinstance(value, list) else [value]):
            original = raws[position] if position < len(raws) else item
            if isinstance(original, MProxy):
                stored = original.m_proxy_value
            else:                                          # already followed: write it as NOMAD would
                try:
                    stored = quantity.type.serialize(original, section=section)
                except Exception:
                    stored = _reference_text(original)
            text = f"{indent}{name} -> {stored}"
            if resolve:
                target = item.m_proxy_resolve() if isinstance(item, MProxy) else item
                if isinstance(target, MSection):
                    text += f"  =  {target.m_def.name} at {target.m_path()}"
            lines.append(text)
    output = "\n".join(lines)
    print(output)
    return output


def _reference_text(value: Any) -> str:
    if isinstance(value, MSection):
        return f"{value.m_def.name} at {value.m_path()}"
    return str(value)




def _path(value: str) -> str:
    if not isinstance(value, str) or not value.startswith("/") or "#" in value:
        raise ValueError("archive path must be an absolute path without a fragment.")
    parts = [part for part in value.split("/") if part]
    if any(part in {".", ".."} for part in parts):
        raise ValueError("archive path must not contain relative components.")
    return "/" + "/".join(parts)


class ArchiveIdentity(BaseModel):
    """Safe identity of an archive; it never contains credentials or payload data."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    deployment: StrictStr
    upload_id: StrictStr
    entry_id: StrictStr


class SectionLocator(BaseModel):
    """Serializable identity of a native archive section or terminal value."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    identity: ArchiveIdentity
    path: StrictStr = Field(min_length=1)
    definition: StrictStr | None = None

    _validate_path = field_validator("path")(_path)

    @classmethod
    def from_section(cls, section: MSection) -> SectionLocator:
        if not isinstance(section, MSection):
            raise TypeError("section must be a native NOMAD MSection.")
        root = section.m_root()
        context = getattr(root, "m_context", None)
        entry = getattr(context, "_entry", None)
        if entry is None:
            raise ValueError("The section is not bound to an SDK entry context.")
        upload_id = entry._upload_id
        if not upload_id:
            raise ValueError("The owning entry has no upload ID; load entry metadata first.")
        return cls(
            identity=ArchiveIdentity(
                deployment=entry._data.endpoint,
                upload_id=upload_id,
                entry_id=entry.id,
            ),
            path=_path(section.m_path()),
            definition=section.m_def.qualified_name(),
        )

    @classmethod
    def from_proxy(cls, proxy: MProxy) -> SectionLocator:
        value = getattr(proxy, "m_proxy_value", None)
        if not isinstance(value, str) or "#" not in value:
            raise ValueError("The native proxy has no archive fragment to locate.")
        raise ValueError("Resolve a proxy through client.data.resolve() before creating a locator.")

    def reference(self) -> str:
        """Return a portable NOMAD archive reference without credentials."""
        return f"nomad:/uploads/{self.identity.upload_id}/archive/{self.identity.entry_id}#{self.path}"


def locator_for(value: Any) -> SectionLocator:
    if isinstance(value, SectionLocator):
        return value
    if isinstance(value, MSection):
        return SectionLocator.from_section(value)
    if isinstance(value, MProxy):
        return SectionLocator.from_proxy(value)
    raise TypeError("Expected a SectionLocator or context-bound native NOMAD section.")

__all__ = ["ArchiveIdentity", "ReferenceTo", "SectionContext", "SectionLocator", "locator_for", "show_path"]
