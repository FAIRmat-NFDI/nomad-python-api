"""Portable references to NOMAD objects.

A reference names an object by its keys only, never by credentials, so it can be
sent to another process or client and resolved there:

* ``nomad:/uploads/UP1`` — a project (REST: upload)
* ``nomad:/uploads/UP1/archive/E1`` — an entry
* ``/uploads/UP1/archive/E1`` — NOMAD's own archive reference form, also accepted
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_ID = r"[A-Za-z0-9_-]+"
_PATTERN = re.compile(rf"^(?:nomad:)?/uploads/(?P<upload>{_ID})(?:/archive/(?P<entry>{_ID}))?(?P<fragment>#.*)?$")


@dataclass(frozen=True)
class Reference:
    upload_id: str
    entry_id: str | None = None
    fragment: str | None = None

    @classmethod
    def parse(cls, value: str) -> Reference:
        match = _PATTERN.match(value) if isinstance(value, str) else None
        if match is None:
            raise ValueError(
                f"{value!r} is not a NOMAD reference. Use 'nomad:/uploads/<upload_id>' or "
                "'nomad:/uploads/<upload_id>/archive/<entry_id>'."
            )
        return cls(match["upload"], match["entry"], match["fragment"] or None)

    def __str__(self) -> str:
        text = f"nomad:/uploads/{self.upload_id}"
        if self.entry_id:
            text += f"/archive/{self.entry_id}"
        return text + (self.fragment or "")
