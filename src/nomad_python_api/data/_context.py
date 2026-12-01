"""Portable identity for context-bound native NOMAD archive values."""

from __future__ import annotations

from typing import Any

from nomad.metainfo import MProxy, MSection
from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator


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


__all__ = ["ArchiveIdentity", "SectionLocator", "locator_for"]
