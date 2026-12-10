"""Replies shaped like a real NOMAD deployment's, for tests that fake one."""

from typing import Any


def nomad_info(**fields: Any) -> dict[str, Any]:
    """A ``GET /info`` reply with every field NOMAD's ``InfoModel`` requires, plus ``fields``."""
    return {"version": "2.0.1", "deployment": "test", "oasis": False, "parsers": [], "metainfo_packages": [],
            "codes": [], "normalizers": [], **fields}
