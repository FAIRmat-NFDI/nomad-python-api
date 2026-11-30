"""REST-aligned deployment information (``client.info``): ``GET /info``."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError

from .._core._operation import Operation, OperationInfo
from .._core._pipeline import RequestPipeline
from .._scopes import Scope
from ..exceptions import InvalidResponseError

__all__ = ["CodeInfo", "DeploymentInfo", "InfoOperations", "PluginPackageInfo"]

_GET = Operation(OperationInfo("info.get", "Get information about the deployment: version, parsers, plugins.",
                               frozenset({Scope.INFO_READ})), "GET", "/info")
_MAX_BYTES = 16 * 1024 * 1024        # Central's reply is about 270 KB; plugin-rich Oases are larger


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)


class CodeInfo(_Model):
    """A simulation code or input format the deployment's parsers support (``CodeInfoModel``)."""

    code_name: str
    code_homepage: str | None = None


class PluginPackageInfo(_Model):
    """An installed plugin package, as read from its ``pyproject.toml`` (``PluginPackage``)."""

    name: str
    description: str | None = None
    version: str | None = None
    homepage: str | None = None
    documentation: str | None = None
    repository: str | None = None
    entry_points: tuple[str, ...] = ()


class DeploymentInfo(_Model):
    """NOMAD's ``InfoModel``: what a deployment runs and has installed."""

    version: str | None = None
    deployment: str | None = None
    oasis: bool = False
    parsers: tuple[str, ...] = ()
    metainfo_packages: tuple[str, ...] = ()
    codes: tuple[CodeInfo, ...] = ()
    normalizers: tuple[str, ...] = ()
    plugin_entry_points: tuple[dict[str, Any], ...] = ()
    plugin_packages: tuple[PluginPackageInfo, ...] = ()
    statistics: dict[str, Any] | None = None
    collect_time: datetime | None = None
    git: dict[str, Any] | None = None


class InfoOperations:
    """Typed calls that mirror NOMAD's ``/info`` REST operation."""

    def __init__(self, pipeline: RequestPipeline) -> None:
        self._pipeline = pipeline

    def get_operation_info(self, name: str) -> OperationInfo:
        if name != "get":
            raise KeyError(name)
        return _GET.info

    def get(self) -> DeploymentInfo:
        """``GET /info``: version, parsers, plugin packages and entry points, codes, and statistics."""
        data = self._pipeline.send(_GET, max_response_bytes=_MAX_BYTES)
        try:
            return DeploymentInfo.model_validate(data)
        except ValidationError:
            raise InvalidResponseError("info.get returned an invalid response.") from None
