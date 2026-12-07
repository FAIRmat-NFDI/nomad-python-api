"""Data whose model is not available here: readable by key and path, and clear about the fix.

When the class an archive section names is not installed (a plugin), not readable (a schema
file in a project you cannot see, or one written by another NOMAD version), or a plugin's own
top-level section is unknown here, the SDK keeps the stored values. ``UntypedSection`` is a
``dict``: keys and ``entry.at("#/…")`` paths work. Attribute access raises
``ModelNotInstalledError`` naming the model and how to get it; ``section.raw`` gives an explicit
dot-access view of the raw values (SI units, no unit objects).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ._data import Data

__all__ = ["RawView", "UntypedSection", "untyped"]


class UntypedSection(dict):  # type: ignore[type-arg]
    """A section kept as stored because its model is not available here; see the module docstring."""

    __slots__ = ("_where", "_model", "_data")

    def __init__(self, values: dict[str, Any], *, where: str, model: str | None, data: Data | None) -> None:
        super().__init__(values)
        self._where, self._model, self._data = where, model, data

    def __getitem__(self, key: Any) -> Any:
        return _wrap(super().__getitem__(key), f"{self._where}/{key}", self._model, self._data)

    def get(self, key: Any, default: Any = None) -> Any:
        return self[key] if key in self else default

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        from ..exceptions import ModelNotInstalledError

        raise ModelNotInstalledError(self._where, self._model, name, _fix(self._data, self._model, self._where))

    @property
    def raw(self) -> RawView:
        """Dot access to the stored values, labelled raw: ``entry.data.raw.peaks[0].position``."""
        return RawView(self, self._where)

    @property
    def model(self) -> str | None:
        """The class (``m_def``) the stored data names, if any."""
        return self._model

    def __repr__(self) -> str:
        what = self._model or "unknown model"
        return f"<UntypedSection {self._where} ({what} not available): {dict.__repr__(self)}>"


class RawView:
    """Raw stored values with dot access; values are as stored (SI, no units, no checks)."""

    __slots__ = ("_values", "_where")

    def __init__(self, values: dict[str, Any], where: str) -> None:
        self._values, self._where = values, where

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        if name not in self._values:
            raise AttributeError(f"{self._where} has no stored value {name!r}; it has: "
                                 f"{', '.join(sorted(self._values)) or 'nothing'}.")
        return _raw(dict.__getitem__(self._values, name), f"{self._where}/{name}")

    def __getitem__(self, key: Any) -> Any:
        return _raw(dict.__getitem__(self._values, key), f"{self._where}/{key}")

    def __dir__(self) -> list[str]:
        return sorted(self._values)

    def __repr__(self) -> str:
        return f"<raw {self._where}: {', '.join(sorted(self._values))}>"


def _raw(value: Any, where: str) -> Any:
    if isinstance(value, dict):
        return RawView(value, where)
    if isinstance(value, list):
        return [_raw(item, f"{where}/{index}") for index, item in enumerate(value)]
    return value


def _wrap(value: Any, where: str, model: str | None, data: Data | None) -> Any:
    if isinstance(value, UntypedSection):
        return value
    if isinstance(value, dict):
        child_model = value.get("m_def") if isinstance(value.get("m_def"), str) else model
        return UntypedSection(value, where=where, model=child_model, data=data)
    if isinstance(value, list):
        return [_wrap(item, f"{where}/{index}", model, data) for index, item in enumerate(value)]
    return value


def untyped(value: Any, where: str, data: Data | None) -> Any:
    """Wrap stored values of a section whose model is not available (used by the archive loader)."""
    model = value.get("m_def") if isinstance(value, dict) and isinstance(value.get("m_def"), str) else None
    return _wrap(value, where, model, data)


def _fix(data: Data | None, model: str | None, where: str) -> list[str]:
    """How to get the model, prefilled from the client (and /info only if already read)."""
    from ._compat import _plugin_for
    from ._schemas import CUSTOM_REF

    endpoint = getattr(data, "endpoint", None) or "<deployment API URL>"
    slot = where.strip("/").split("/", 1)[0].split("#")[-1] or where
    if model is None:
        return [f"The archive section {slot!r} comes from a plugin that is not installed here.",
                f"Install the deployment's plugins: nomad-api plugins sync --url {endpoint}"]
    match = CUSTOM_REF.match(model)
    if match:
        project = match["upload"] or "this entry's project"
        failure = None
        if data is not None:
            failure = next((why for (upload, path), why in data._schemas.failures.items()
                            if path == match["path"] and (match["upload"] is None or upload == match["upload"])), None)
        if failure:
            return [f"The schema file {match['path']} could not be read by the installed nomad-lab ({failure}); "
                    f"it was probably written by another NOMAD version."]
        return [f"The schema file {match['path']} in project {project} is not readable with your credentials: "
                f"ask the project's owner for access, or use a published copy."]
    if "@" in model:
        definition_id = model.rsplit("@", 1)[1]
        return [f"Generate the pinned schema: nomad-api schema generate --definition-id {definition_id} "
                f"--url {endpoint} --output schema_module.py, then import it."]
    plugin = _plugin_for(data, model) if data is not None else None
    if plugin is not None:
        package, version = plugin
        pin = f"=={version}" if version else ""
        return [f"It comes from the deployment's plugin {package!r}. Install it: "
                f"nomad-api plugins sync --url {endpoint} --only {package}   (or pip install \"{package}{pin}\")"]
    return [f"Install the plugin that provides it: nomad-api plugins sync --url {endpoint} "
            f"(lists and installs the deployment's plugins)."]
