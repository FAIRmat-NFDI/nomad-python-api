"""Does this Python environment match the deployment? ``deployment.compatibility()``.

Plugin data is typed only by classes installed locally, and nomad-lab's own classes
should come from the same release line as the deployment. This module compares the
deployment's ``/info`` (NOMAD version, plugin packages) with the installed
distributions, and issues one warning when data is read untyped or across versions.
It never sends a request of its own: warnings use ``/info`` only if it was already read.
"""

from __future__ import annotations

import re
import warnings
from dataclasses import dataclass
from importlib import metadata
from typing import TYPE_CHECKING, Literal

from .._describe import Description, Row

if TYPE_CHECKING:
    from ._deployment import Deployment
    from ._data import Data

__all__ = ["Compatibility", "PackageCheck"]

Status = Literal["ok", "different_minor", "different_major", "missing", "unknown"]

_RELEASE = re.compile(r"^\s*v?(\d+)\.(\d+)")
_QUALIFIED = re.compile(r"^[A-Za-z_]\w*(\.[A-Za-z_]\w*)+$")
NOMAD_DISTRIBUTION = "nomad-lab"


def installed_version(distribution: str) -> str | None:
    """The installed version of a distribution (names are matched like pip does), or ``None``."""
    found = installed(distribution)
    return found[1] if found else None


def _import_names() -> dict[str, list[str]]:
    """Import package → distributions, scanned once per ``check()`` (scanning takes about a second)."""
    global _scanned
    if _scanned is None:
        _scanned = metadata.packages_distributions()
    return _scanned


_scanned: dict[str, list[str]] | None = None


def installed(name: str) -> tuple[str, str] | None:
    """``(distribution, version)`` installed for ``name``, or ``None``.

    ``name`` is a distribution name (``nomad-lab``) or, as NOMAD's ``/info`` reports
    plugins, an import package name (``runschema``, installed as ``nomad-schema-plugin-run``).
    """
    try:
        return name, metadata.version(name)
    except metadata.PackageNotFoundError:
        pass
    for distribution in _import_names().get(name.replace("-", "_"), ()):
        try:
            return distribution, metadata.version(distribution)
        except metadata.PackageNotFoundError:
            continue
    return None


def _release(version: str | None) -> tuple[int, int] | None:
    match = _RELEASE.match(version or "")
    return (int(match[1]), int(match[2])) if match else None


def compare(deployed: str | None, installed: str | None) -> Status:
    """``ok`` within the same major.minor release line; otherwise how far apart they are."""
    if installed is None:
        return "missing"
    there, here = _release(deployed), _release(installed)
    if there is None or here is None:
        return "unknown"
    if there == here:
        return "ok"
    return "different_minor" if there[0] == here[0] else "different_major"


@dataclass(frozen=True)
class PackageCheck:
    """One distribution: the version the deployment runs, the one installed here, and the verdict."""

    name: str
    deployed: str | None
    installed: str | None
    status: Status
    distribution: str | None = None

    @property
    def fix(self) -> str | None:
        """A pip command that installs the deployment's version, unless nothing needs fixing.

        Uses the installed distribution's name when known; otherwise the name the
        deployment reports, which may differ from the name on PyPI.
        """
        if self.status == "ok":
            return None
        name = self.distribution or self.name
        return f'pip install "{name}=={self.deployed}"' if self.deployed else f'pip install "{name}"'

    def _row(self) -> Row:
        versions = f"deployment {self.deployed or '?'} · installed {self.installed or '—'}"
        return Row(self.name, self.status, versions, self.fix)


class Compatibility:
    """How the installed nomad-lab and schema plugins compare with a deployment.

    Only plugins that provide schema packages are checked: they define the classes
    data is typed with. Parsers, normalizers, apps and NORTH tools run on the server
    and are never needed locally. ``ok`` is true when every package is installed in the deployment's release line
    (same major.minor). ``problems`` lists the others, each with ``fix``.
    """

    def __init__(self, endpoint: str, checks: tuple[PackageCheck, ...]) -> None:
        self.endpoint = endpoint
        self.checks = checks

    @property
    def nomad(self) -> PackageCheck:
        return self.checks[0]

    @property
    def plugins(self) -> tuple[PackageCheck, ...]:
        return self.checks[1:]

    @property
    def problems(self) -> tuple[PackageCheck, ...]:
        return tuple(check for check in self.checks if check.status != "ok")

    @property
    def ok(self) -> bool:
        return not self.problems

    def __getitem__(self, name: str) -> PackageCheck:
        for check in self.checks:
            if check.name == name:
                return check
        raise KeyError(f"No package {name!r}; the deployment lists {', '.join(c.name for c in self.checks)}.")

    def describe(self) -> Description:
        verdict = "everything matches" if self.ok else f"{len(self.problems)} of {len(self.checks)} packages differ"
        return Description(self.endpoint, "compatibility", facts=(("result", verdict),),
                           groups=(("Packages", tuple(check._row() for check in self.checks)),))

    def __repr__(self) -> str:
        if self.ok:
            return f"<Compatibility ok: {len(self.checks)} packages>"
        return f"<Compatibility: {', '.join(f'{c.name} {c.status}' for c in self.problems)}>"


def check(deployment: Deployment) -> Compatibility:
    global _scanned
    _scanned = None                                  # see what is installed now, not at an earlier check
    info = deployment.info
    nomad = installed_version(NOMAD_DISTRIBUTION)
    checks = [PackageCheck(NOMAD_DISTRIBUTION, info.version, nomad, compare(info.version, nomad), NOMAD_DISTRIBUTION)]
    schema_plugins = {point.get("plugin_package") for point in info.plugin_entry_points
                      if point.get("entry_point_type") == "schema_package"}
    for package in info.plugin_packages:
        if package.name not in schema_plugins:
            continue
        found = installed(package.name)
        distribution, here = found if found else (None, None)
        checks.append(PackageCheck(package.name, package.version, here, compare(package.version, here), distribution))
    return Compatibility(deployment.endpoint, tuple(checks))


# ── warnings while reading data ───────────────────────────────────────────────
def _loaded_info(data: Data):  # noqa: ANN202 - DeploymentInfo | None
    deployment = getattr(data, "_deployment", None)
    return getattr(deployment, "_info", None)


def _plugin_for(data: Data, qualified: str) -> tuple[str, str | None] | None:
    """The plugin package (name, version) whose schema package module contains ``qualified``."""
    info = _loaded_info(data)
    if info is None:
        return None
    root = qualified.split(".", 1)[0]
    package_of = {point.get("id", "").split(":", 1)[0].split(".", 1)[0]: point.get("plugin_package")
                  for point in info.plugin_entry_points if point.get("entry_point_type") == "schema_package"}
    name = package_of.get(root)
    if not name:
        return None
    version = next((p.version for p in info.plugin_packages if p.name == name), None)
    return name, version


def warn_untyped(data: Data, name: str, *, slot: bool = False) -> None:
    """Warn once per class (or archive slot) and client that its data is read without a typed class.

    ``slot=True``: ``name`` is a top-level archive section the installed model does not define
    (a plugin adds it, e.g. ``WKlogic``); its data is kept as a mapping.
    """
    from ..exceptions import UntypedDataWarning

    if not slot and not _QUALIFIED.match(name):   # project schema files (``../upload/...``) are typed elsewhere
        return
    key = f"slot:{name}" if slot else name
    with data._lock:
        if key in data._warned:
            return
        data._warned.add(key)
    if slot:
        warnings.warn(f"The archive section {name!r} is not defined by the models installed here, so it is "
                      f"kept as a plain mapping. Install the plugin that adds it (deployment.compatibility() "
                      f"lists the deployment's plugins) and import it.", UntypedDataWarning, stacklevel=4)
        return
    plugin = _plugin_for(data, name)
    if plugin is not None:
        package, version = plugin
        pin = f"=={version}" if version else ""
        hint = (f" It comes from the deployment's plugin {package!r}; install it with "
                f'pip install "{package}{pin}" and import it.')
    else:
        hint = (" If a plugin provides it, install that plugin (deployment.compatibility() lists them); "
                "if a project's schema file defines it, get the class from project.schemas.")
    warnings.warn(f"{name} is not installed locally, so its data is read without its typed class.{hint}",
                  UntypedDataWarning, stacklevel=4)


def warn_plugin_version(data: Data, cls: type) -> None:
    """Warn once per plugin when writing a class whose installed plugin differs from the deployment's.

    Uses ``/info`` only if it was already read (no request of its own).
    """
    from ..exceptions import DeploymentVersionWarning

    name = getattr(getattr(cls, "m_def", None), "qualified_name", lambda: "")()
    plugin = _plugin_for(data, name) if name else None
    if plugin is None:
        return
    package, deployed = plugin
    key = f"plugin-version:{package}"
    with data._lock:
        if key in data._warned:
            return
        data._warned.add(key)
    found = installed(package)
    here = found[1] if found else None
    status = compare(deployed, here)
    if status in ("different_minor", "different_major"):
        warnings.warn(f"{cls.__name__} comes from the plugin {package!r}: the deployment runs {deployed}, "
                      f"{here} is installed here, so NOMAD may process this data differently. "
                      f'pip install "{(found or (package,))[0]}=={deployed}" to match.',
                      DeploymentVersionWarning, stacklevel=4)


def warn_version(data: Data) -> None:
    """Warn once per client when the deployment's NOMAD release line differs from the installed nomad-lab."""
    from ..exceptions import DeploymentVersionWarning

    info = _loaded_info(data)
    if info is None or "version" in data._warned:
        return
    with data._lock:
        if "version" in data._warned:
            return
        data._warned.add("version")
    installed = installed_version(NOMAD_DISTRIBUTION)
    status = compare(info.version, installed)
    if status in ("different_minor", "different_major"):
        warnings.warn(f"{data.endpoint} runs NOMAD {info.version}, but nomad-lab {installed} is installed; "
                      f"typed data may not match. Install the deployment's release line, e.g. "
                      f'pip install "nomad-lab=={info.version}".', DeploymentVersionWarning, stacklevel=4)
