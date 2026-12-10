"""``client.info``: NOMAD's ``GET /info``. Records are NOMAD's own models, inherited."""

from __future__ import annotations

from typing import Any

from pydantic import field_validator

from .rest import call, operation, parsed, record

_INFO = "nomad.app.v1.routers.info"
_GET = operation("info.get_info", "info.get", "Get information about the deployment: version, parsers, plugins.")
_MAX_BYTES = 16 * 1024 * 1024        # Central's reply is about 270 KB; plugin-rich Oases are larger


class CodeInfo(record(f"{_INFO}:CodeInfoModel")):                         # type: ignore[misc]
    """A simulation code or input format the deployment's parsers support (NOMAD's ``CodeInfoModel``)."""


class PluginPackageInfo(record("nomad.config.models.plugins:PluginPackage")):  # type: ignore[misc]
    """An installed plugin package, as read from its ``pyproject.toml`` (NOMAD's ``PluginPackage``)."""


class DeploymentInfo(record(f"{_INFO}:InfoModel")):                       # type: ignore[misc]
    """NOMAD's ``InfoModel``: what a deployment runs and has installed."""

    codes: tuple[CodeInfo, ...] = ()
    plugin_entry_points: tuple[dict[str, Any], ...] = ()      # NOMAD: ``list[dict] | None``
    plugin_packages: tuple[PluginPackageInfo, ...] = ()       # NOMAD: ``list[PluginPackage] | None``

    @field_validator("plugin_entry_points", "plugin_packages", mode="before")
    @classmethod
    def _none_is_empty(cls, value: Any) -> Any:
        return () if value is None else value


class InfoOperations:
    """Typed calls that mirror NOMAD's ``/info`` REST operation."""

    def __init__(self, pipeline: Any) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> Any:
        if name != "get":
            raise KeyError(name)
        return _GET.info

    def get(self) -> DeploymentInfo:
        """``GET /info``: version, parsers, plugin packages and entry points, codes, and statistics."""
        return parsed(DeploymentInfo, call(self._pipeline, _GET, max_response_bytes=_MAX_BYTES), _GET)


__all__ = ["CodeInfo", "DeploymentInfo", "InfoOperations", "PluginPackageInfo"]
