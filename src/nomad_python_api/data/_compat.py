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
from typing import TYPE_CHECKING, Any, Literal

from .._describe import Description, Row

if TYPE_CHECKING:
    from ._deployment import Deployment
    from ._data import Data

__all__ = ["Compatibility", "PackageCheck", "PluginSyncItem", "PluginSyncReport"]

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


# ── syncing the environment with the deployment's plugins ─────────────────────
#: Central's schema plugins: the name NOMAD reports → the distribution on the package index.
KNOWN_DISTRIBUTIONS = {
    "runschema": "nomad-schema-plugin-run",
    "simulationworkflowschema": "nomad-schema-plugin-simulation-workflow",
    "nomad_simulations": "nomad-simulations",
}


@dataclass(frozen=True)
class PluginSyncItem:
    """One plugin: what the deployment runs, what is installed, and what was (or would be) done.

    ``source`` says where the requirement comes from; ``confirmed`` is true only for an exact
    release whose distribution name is known (installed here, or a known PyPI name). A Git tag
    assumed from the version, or a name guessed from the plugin, is unconfirmed: installed only
    with ``allow_unconfirmed``. Values from the deployment that are not a valid name, version, or
    repository URL are ``refused``, never passed to pip.
    """

    name: str
    deployed: str | None
    installed: str | None
    status: Literal["matching", "planned", "installed", "failed", "skipped", "refused"]
    requirement: str | None = None      # the pip requirement, e.g. 'hu_lab==0.3.0' or 'git+https://...@v0.3.0'
    confirmed: bool = True              # False for a guessed name or an assumed (movable) Git tag
    message: str = ""
    source: str = ""                    # where the requirement comes from
    repository: str | None = None       # the repository URL the deployment reports, if any


@dataclass(frozen=True)
class PluginSyncReport:
    """What ``sync_plugins`` found and did, per plugin, for one deployment (``endpoint``)."""

    endpoint: str
    items: tuple[PluginSyncItem, ...]
    installer: tuple[str, ...] | None

    @property
    def ok(self) -> bool:
        return all(item.status in ("matching", "installed") for item in self.items)

    @property
    def requirements(self) -> list[str]:
        """The requirements that are (or would be) installed: not skipped (unconfirmed) or refused ones."""
        return [item.requirement for item in self.items
                if item.requirement and item.status in ("planned", "installed", "failed")]

    def describe(self) -> Description:
        rows = tuple(Row(item.name, item.status, f"deployment {item.deployed or '?'} · installed {item.installed or '—'}",
                         item.message or item.requirement or "") for item in self.items)
        return Description(self.endpoint, "plugin sync", groups=(("Plugins", rows),))

    def __str__(self) -> str:
        """The table, then each plugin that needs something: its requirement, where it comes from, and why."""
        lines = [str(self.describe())]
        for item in self.items:
            if item.status == "matching" or not (item.requirement or item.message):
                continue
            lines.append(f"  {item.name}: {item.requirement or '(no requirement)'}")
            if item.source:
                lines.append(f"      from {item.source}")
            if item.message:
                lines.append(f"      {item.message}")
        return "\n".join(lines)


# What pip accepts here, and nothing that pip could read as an option (a leading "-").
_NAME = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?$")                  # PEP 508 project name
_VERSION = re.compile(r"^[0-9][A-Za-z0-9.+!_-]*$")                                    # a PEP 440 version
_HTTPS_REPO = re.compile(r"^https://(?:github\.com|gitlab\.com|gitlab\.[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)"
                         r"/[A-Za-z0-9._~-]+(?:/[A-Za-z0-9._~-]+)+/?$")
_SSH_REPO = re.compile(r"^git@(?P<host>github\.com|gitlab\.com|gitlab\.[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)"
                       r":(?P<path>[A-Za-z0-9._~-]+(?:/[A-Za-z0-9._~-]+)+)$")


@dataclass(frozen=True)
class _Plan:
    requirement: str | None
    confirmed: bool
    source: str
    problem: str = ""                   # set: refuse, and why


def _requirement(check: PackageCheck, repository: str | None) -> _Plan:
    """The pip requirement for the deployment's version, where it comes from, and whether it is confirmed."""
    version = check.deployed
    if version is not None and not _VERSION.match(version):
        return _Plan(None, False, "the deployment", f"the deployment reports the version {version!r}, which is "
                                                    f"not a valid version")
    pin = f"=={version}" if version else ""
    if check.distribution:
        return _plan_name(check.distribution, pin, True, "the distribution installed here")
    if check.name in KNOWN_DISTRIBUTIONS:
        return _plan_name(KNOWN_DISTRIBUTIONS[check.name], pin, True, "a known PyPI distribution")
    if repository:
        url = _git_url(repository)
        if url is None:
            return _Plan(None, False, "the deployment's repository URL",
                         f"the repository URL {repository!r} is not accepted (only https:// or git@ addresses on "
                         f"github.com or a gitlab host, without credentials, query, or spaces)")
        if not version:
            return _Plan(f"git+{url}", False, "the deployment's repository URL (no version: the default branch)")
        return _Plan(f"git+{url}@v{version}", False, f"the deployment's repository URL; the tag v{version} is "
                                                    f"assumed and can be moved")
    return _plan_name(check.name, pin, False, "the plugin's name (the distribution name is a guess)")


def _plan_name(name: str, pin: str, confirmed: bool, source: str) -> _Plan:
    if not _NAME.match(name):
        return _Plan(None, False, source, f"{name!r} is not a valid distribution name")
    return _Plan(f"{name}{pin}", confirmed, source)


def _git_url(repository: str) -> str | None:
    """The repository as a pip Git URL, or None when it is not an accepted address."""
    text = repository.strip()
    if _HTTPS_REPO.match(text):
        return text.rstrip("/")
    ssh = _SSH_REPO.match(text)
    if ssh:
        return f"ssh://git@{ssh['host']}/{ssh['path']}"
    return None


def installer_command() -> tuple[str, ...] | None:
    """The install command for this Python environment: pip if present, else uv, else None."""
    import importlib.util
    import shutil
    import sys

    if importlib.util.find_spec("pip") is not None:
        return (sys.executable, "-m", "pip", "install")
    uv = shutil.which("uv")
    if uv:
        return (uv, "pip", "install", "--python", sys.executable)
    return None


def sync_plugins(deployment: Deployment, *, only: tuple[str, ...] | list[str] = (), dry_run: bool = False,
                 yes: bool = False, requirements: str | None = None, allow_system: bool = False,
                 allow_unconfirmed: bool = False, run: Any = None) -> PluginSyncReport:
    """Install the deployment's schema plugins, in its versions, into this Python environment.

    Without ``yes=True`` nothing is installed: the report lists the planned commands (as with
    ``dry_run``). ``only`` limits it to some plugins. ``requirements`` writes pinned lines to a file.
    Installing into a system Python outside a virtual environment needs ``allow_system=True``.
    Only confirmed requirements are installed (an exact release of a known distribution); a guessed
    name or an assumed Git tag needs ``allow_unconfirmed=True``. Invalid names, versions, or
    repository URLs reported by the deployment are refused.
    """
    import subprocess
    import sys

    result = check(deployment)
    infos = {package.name: package for package in deployment.info.plugin_packages}
    wanted = [c for c in result.plugins if not only or c.name in only]
    unknown = sorted(set(only) - {c.name for c in result.plugins})
    command = installer_command()
    execute = yes and not dry_run
    if execute and sys.prefix == getattr(sys, "base_prefix", sys.prefix) and not allow_system:
        raise RuntimeError("This Python is not a virtual environment; installing plugins here would change the "
                           "system Python. Activate a virtual environment, or pass allow_system=True.")
    if execute and command is None:
        raise RuntimeError("Neither pip nor uv is available to install plugins; install them by hand with the "
                           "requirements in the dry-run report.")
    runner = run or (lambda argv: subprocess.run(argv, capture_output=True, text=True))
    items: list[PluginSyncItem] = []
    for name in unknown:
        items.append(PluginSyncItem(name, None, None, "skipped",
                                    message="not a schema plugin of this deployment"))
    for item in wanted:
        if item.status == "ok":
            items.append(PluginSyncItem(item.name, item.deployed, item.installed, "matching"))
            continue
        info = infos.get(item.name)
        repository = getattr(info, "repository", None)
        plan = _requirement(item, repository)
        def outcome(status: Any, message: str, installed: str | None = item.installed) -> PluginSyncItem:
            return PluginSyncItem(item.name, item.deployed, installed, status, plan.requirement, plan.confirmed,
                                  message, plan.source, repository)

        if plan.problem or plan.requirement is None:
            items.append(outcome("refused", plan.problem))
            continue
        if not plan.confirmed and not allow_unconfirmed:
            items.append(outcome("skipped", "not confirmed: check it, then install by hand or pass "
                                           "allow_unconfirmed=True (--allow-unconfirmed)"))
            continue
        if not execute:
            items.append(outcome("planned", "" if plan.confirmed else "unconfirmed, allowed"))
            continue
        done = runner([*(command or ()), plan.requirement])
        if getattr(done, "returncode", 1) == 0:
            items.append(outcome("installed", "restart running notebook kernels to import it", item.deployed))
        else:
            tail = (getattr(done, "stderr", "") or "").strip().splitlines()[-1:] or ["no output"]
            items.append(outcome("failed", f"pip: {tail[0]}"))
    report = PluginSyncReport(deployment.endpoint, tuple(items), command)
    if requirements:
        from pathlib import Path

        Path(requirements).write_text("".join(f"{line}\n" for line in report.requirements), encoding="utf-8")
    return report
