"""``plugins`` and ``custom_schemas``: the models installed or cached here, by short name.

``plugins.zeiss_lab`` is an installed plugin (``schema=plugins.zeiss_lab`` means "data from this
plugin"); ``plugins.zeiss_lab.ZeissSample`` is the plugin's own class. ``custom_schemas.LabS`` is a
class from a module generated with ``nomad-api schema generate --cache``; when a short name is
not unique, ``custom_schemas.<module>.LabS`` or ``custom_schemas["entry_id:<schema entry>.LabS"]``
names it exactly. With a client (``client.data.custom_schemas``) only schemas of that deployment
are listed. Attributes are ``Any`` to type checkers; import a module directly for static types.
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
import threading
import warnings
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ._data import Data
    from ._schema_arg import SchemaOrigin

__all__ = ["CachedSchema", "CustomSchemas", "PluginScope", "Plugins", "custom_schemas", "plugins"]


# ── plugins ────────────────────────────────────────────────────────────────
def _section_classes(module_name: str) -> list[type]:
    """Section classes defined in the loaded modules of a package (importing its submodules once)."""
    from nomad.metainfo import MSection

    found: dict[str, type] = {}
    for name, module in list(sys.modules.items()):
        if module is None or not (name == module_name or name.startswith(module_name + ".")):
            continue
        for value in list(vars(module).values()):
            if (isinstance(value, type) and issubclass(value, MSection) and value.__module__ == name
                    and getattr(value, "m_def", None) is not None):
                found[f"{value.__module__}.{value.__name__}"] = value
    return list(found.values())


def _import_all(package: ModuleType) -> None:
    import pkgutil

    for info in pkgutil.walk_packages(getattr(package, "__path__", []), package.__name__ + ".",
                                      onerror=lambda _name: None):
        try:
            importlib.import_module(info.name)
        except Exception:                       # a broken optional submodule must not hide the rest
            continue


class PluginScope:
    """One installed plugin: ``schema=plugins.zeiss_lab`` scopes to its classes; attributes are its classes."""

    __slots__ = ("name", "_module", "_imported")

    def __init__(self, name: str, module: ModuleType) -> None:
        self.name, self._module, self._imported = name, module, False

    def classes(self) -> list[type]:
        """Every section class of the plugin (its submodules are imported once)."""
        if not self._imported:
            _import_all(self._module)
            self._imported = True
        return _section_classes(self.name)

    def contains(self, cls: type) -> bool:
        """Whether ``cls`` (or one of its bases) is a class of this plugin."""
        return any(getattr(base, "__module__", "").split(".", 1)[0] == self.name for base in cls.__mro__)

    def __getattr__(self, attribute: str) -> Any:
        if attribute.startswith("_"):
            raise AttributeError(attribute)
        matches = [cls for cls in _section_classes(self.name) if cls.__name__ == attribute]
        if not matches:
            matches = [cls for cls in self.classes() if cls.__name__ == attribute]
        if len(matches) == 1:
            return matches[0]
        if matches:
            names = ", ".join(f"{cls.__module__}.{cls.__name__}" for cls in matches)
            raise LookupError(f"The plugin {self.name} has several classes named {attribute}: {names}. "
                              f"Import the one you mean from its module.")
        raise AttributeError(f"The plugin {self.name} has no section class {attribute!r}; "
                             f"plugins.{self.name}.classes() lists them.")

    def __dir__(self) -> list[str]:
        return sorted({*object.__dir__(self), *(cls.__name__ for cls in self.classes())})

    def __repr__(self) -> str:
        return f"plugins.{self.name}"


class Plugins:
    """The plugins installed in this Python environment, by module name: ``plugins.zeiss_lab``."""

    __slots__ = ("_data",)

    def __init__(self, data: Data | None = None) -> None:
        self._data = data

    def __getattr__(self, name: str) -> PluginScope:
        if name.startswith("_"):
            raise AttributeError(name)
        return self[name]

    def __getitem__(self, name: str) -> PluginScope:
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError as error:
            if error.name != name:
                raise
            from ..exceptions import PluginNotInstalledError
            from ._schema_arg import plugin_fixes

            raise PluginNotInstalledError(name, plugin_fixes(self._data, name)) from None
        return PluginScope(name, module)

    def list(self) -> list[str]:
        """Module names of the NOMAD plugins installed here (from their ``nomad.plugin`` entry points)."""
        from importlib.metadata import entry_points

        roots = {point.value.split(":", 1)[0].split(".", 1)[0] for point in entry_points(group="nomad.plugin")}
        return sorted(roots)

    def __dir__(self) -> list[str]:
        return sorted({*object.__dir__(self), *self.list()})

    def __repr__(self) -> str:
        return f"<plugins: {', '.join(self.list()) or 'none installed'}>"


# ── custom schemas from the per-user cache ─────────────────────────────────
@dataclass(frozen=True)
class CachedSchema:
    """One class of a cached schema module and where it came from."""

    cls: type
    module: str
    origin: SchemaOrigin

    @property
    def key(self) -> str:
        """The unique key on its deployment: ``entry_id:<schema entry>.<Name>`` (or the module path)."""
        return self.origin.qualified_name or f"{self.module}.{self.cls.__name__}"


_LOCK = threading.Lock()


def _cache_folder() -> Path:
    from ..schema_tools import schema_cache_dir

    return schema_cache_dir() / "nomad_schemas"


def _load(path: Path) -> ModuleType | None:
    """``nomad_schemas.<stem>`` from the cache, imported once per file (re-imported when the file changed)."""
    import os

    name = f"nomad_schemas.{path.stem}"
    loaded = sys.modules.get(name)
    file = getattr(loaded, "__file__", None) if loaded is not None else None
    if (file and os.path.exists(file) and os.path.samefile(file, path)
            and getattr(loaded, "_nomad_mtime", path.stat().st_mtime) == path.stat().st_mtime):
        return loaded                           # imported already (also by a plain import): the same classes
    package = sys.modules.get("nomad_schemas")
    if package is None or Path(next(iter(getattr(package, "__path__", [])), "")) != path.parent:
        spec = importlib.util.spec_from_file_location("nomad_schemas", path.parent / "__init__.py",
                                                      submodule_search_locations=[str(path.parent)])
        if spec is None or spec.loader is None:
            return None
        package = importlib.util.module_from_spec(spec)
        sys.modules["nomad_schemas"] = package
        if (path.parent / "__init__.py").exists():
            spec.loader.exec_module(package)
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as error:
        del sys.modules[name]
        warnings.warn(f"The cached schema module {path} could not be imported ({type(error).__name__}: {error}); "
                      f"generate it again with nomad-api schema generate ... --cache --force.", UserWarning,
                      stacklevel=3)
        return None
    module._nomad_mtime = path.stat().st_mtime   # type: ignore[attr-defined]
    return module


def cached_schemas(endpoint: str | None = None) -> list[CachedSchema]:
    """Every class of the cached schema modules (of one deployment, when ``endpoint`` is given)."""
    from ._schema_arg import origin_of

    folder = _cache_folder()
    if not folder.is_dir():
        return []
    found: list[CachedSchema] = []
    with _LOCK:
        for path in sorted(folder.glob("*.py")):
            if path.name == "__init__.py":
                continue
            module = _load(path)
            if module is None:
                continue
            seen: set[int] = set()
            for value in vars(module).values():
                origin = origin_of(value) if isinstance(value, type) else None
                if origin is None or id(value) in seen:
                    continue
                seen.add(id(value))
                if endpoint is not None and origin.endpoint and origin.endpoint.rstrip("/") != endpoint.rstrip("/"):
                    continue
                found.append(CachedSchema(value, path.stem, origin))
    return found


def has_local_classes(data: Data) -> bool:
    """Whether any local class could stand for a stored schema: one stored on this client, or a cache folder."""
    return bool(len(data._origins)) or _cache_folder().is_dir()


def local_class_for(data: Data, reference: str, upload_id: str | None, prefer: tuple[type, ...] = ()) -> type | None:
    """Your local class for a stored schema reference, so data read with it is an instance of that class.

    A candidate must be bound to this deployment (its recorded endpoint), come from the same project,
    schema file, schema entry, and section, and have the same definition fingerprint as the stored
    section (``_identity``: types, enum values, units, shapes, defaults, base sections, subsections,
    reference targets). Classes of cached modules without a recorded deployment are never picked
    automatically; pass them as ``schema=``. One such candidate is used. With several (your class and
    a module generated from the same file), the one passed as ``schema=`` (``prefer``) is used;
    otherwise NOMAD's class from the stored file stays, so a read never guesses.
    """
    from ._identity import definition_fingerprint
    from ._schemas import CUSTOM_REF

    match = CUSTOM_REF.match(reference)
    upload = (match["upload"] or upload_id) if match else None
    if match is None or upload is None:
        return None
    endpoint = data.endpoint.rstrip("/")

    def bound_here(cls: type, origin: SchemaOrigin) -> bool:
        here = origin.endpoint.rstrip("/") == endpoint if origin.endpoint else cls in prefer   # no endpoint: schema= only
        return here and origin.upload_id == upload and origin.path == match["path"]

    candidates: dict[type, SchemaOrigin] = {}
    with data._lock:
        candidates.update((cls, origin) for cls, origin in list(data._origins.items()) if bound_here(cls, origin))
    for cls, origin in _cached_index(data).get((upload, match["path"]), ()):
        if bound_here(cls, origin):
            candidates.setdefault(cls, origin)
    if not candidates:
        return None
    stored = data._schemas.lookup(reference, upload_id=upload)
    if stored is None:
        return None
    package = data._schemas.package(upload, match["path"])
    schema_entry = package.entry_id if package is not None else None
    fingerprint = definition_fingerprint(stored)
    found = [cls for cls, origin in candidates.items()
             if origin.name == stored.m_def.name
             and (origin.schema_entry_id is None or schema_entry is None or origin.schema_entry_id == schema_entry)
             and definition_fingerprint(cls) == fingerprint]
    if len(found) > 1:
        chosen = [cls for cls in reversed(prefer) if cls in found]    # the latest schema= wins
        return chosen[0] if chosen else None
    return found[0] if found else None


_CACHE_GENERATION = [0]        # bumped when this process writes a cached module
_RESCAN_SECONDS = 2.0          # how often another process's changes to the cache folder are looked for


def cache_changed() -> None:
    """Tell every client's index that the cache folder changed (called after writing a module)."""
    _CACHE_GENERATION[0] += 1


def _folder_state() -> tuple[tuple[str, int, int], ...]:
    folder = _cache_folder()
    if not folder.is_dir():
        return ()
    found = []
    for path in folder.glob("*.py"):
        try:
            stat = path.stat()
        except OSError:
            continue
        found.append((path.name, stat.st_mtime_ns, stat.st_size))
    return tuple(sorted(found))


def _cached_index(data: Data) -> dict[tuple[str, str], list[tuple[type, SchemaOrigin]]]:
    """This deployment's cached classes by ``(project, schema file)``, kept per client.

    Rebuilt when this process wrote a module, or when the folder's files changed (looked at most
    every ``_RESCAN_SECONDS``); so reading many entries does not scan the folder for each one.
    """
    import time

    now = time.monotonic()
    with data._lock:
        index = getattr(data, "_local_index", None)
        if index is not None and index["generation"] == _CACHE_GENERATION[0] and now - index["checked"] < _RESCAN_SECONDS:
            return index["classes"]  # type: ignore[no-any-return]
        state = _folder_state()
        if index is not None and index["generation"] == _CACHE_GENERATION[0] and index["state"] == state:
            index["checked"] = now
            return index["classes"]  # type: ignore[no-any-return]
    classes: dict[tuple[str, str], list[tuple[type, SchemaOrigin]]] = {}
    for item in cached_schemas(data.endpoint):
        classes.setdefault((item.origin.upload_id, item.origin.path), []).append((item.cls, item.origin))
    with data._lock:
        data._local_index = {"generation": _CACHE_GENERATION[0], "state": state, "checked": now,
                             "classes": classes}
    return classes


def _ambiguous(name: str, matches: list[CachedSchema]) -> LookupError:
    keys = "\n".join(f"  custom_schemas[{m.key!r}]   # {m.origin.path} in project {m.origin.upload_id}, "
                     f"module {m.module}" for m in matches)
    return LookupError(f"{len(matches)} cached schemas define {name!r}; name one exactly:\n{keys}")


class _Scope:
    """Lookup over a set of cached classes: unique short names, else ``LookupError`` with the exact keys."""

    __slots__ = ("_data", "_module")

    def __init__(self, data: Data | None = None, module: str | None = None) -> None:
        self._data, self._module = data, module

    def _all(self) -> list[CachedSchema]:
        found = cached_schemas(self._data.endpoint if self._data is not None else None)
        return [item for item in found if self._module is None or item.module == self._module]

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        items = self._all()
        if self._module is None and any(item.module == name for item in items):
            return _Scope(self._data, name)
        matches = [item for item in items if item.cls.__name__ == name]
        if len(matches) == 1:
            return matches[0].cls
        if matches:
            raise _ambiguous(name, matches)
        where = f"nomad_schemas.{self._module}" if self._module else "the schema cache"
        raise AttributeError(f"{where} has no class {name!r}. Generate it: nomad-api schema generate "
                             f"(--entry ID | --definition-id ID | --project ID --path FILE) --cache; "
                             f"custom_schemas.list() shows what is cached.")

    def __getitem__(self, key: str) -> Any:
        items = self._all()
        exact = [item for item in items if item.key == key or item.origin.definition_id == key]
        if len(exact) == 1:
            return exact[0].cls
        if len(exact) > 1:
            raise _ambiguous(key, exact)
        return self.__getattr__(key)

    def find(self, *, name: str | None = None, definition_id: str | None = None,
             project: str | None = None) -> list[type]:
        """Cached classes that match every given filter (none given: all)."""
        return [item.cls for item in self._all()
                if (name is None or item.cls.__name__ == name)
                and (definition_id is None or item.origin.definition_id == definition_id)
                and (project is None or item.origin.upload_id == project)]

    def list(self) -> list[CachedSchema]:
        """Each cached class with its module and origin (project, file, qualified name, definition ID)."""
        return self._all()

    def describe(self) -> Any:
        from .._describe import Description, Row

        rows = tuple(Row(item.cls.__name__, item.module, item.key,
                         f"{item.origin.path} in project {item.origin.upload_id}") for item in self._all())
        facts = (("cache", str(_cache_folder())),) + ((("deployment", self._data.endpoint),) if self._data else ())
        return Description("custom schemas", "schema cache", facts=facts, groups=(("Classes", rows),))

    def __dir__(self) -> list[str]:
        items = self._all()
        return sorted({*object.__dir__(self), *(i.cls.__name__ for i in items),
                       *((i.module for i in items) if self._module is None else ())})

    def __repr__(self) -> str:
        names = ", ".join(sorted({item.cls.__name__ for item in self._all()}))
        label = f"nomad_schemas.{self._module}" if self._module else "custom_schemas"
        return f"<{label}: {names or 'none cached'}>"


class CustomSchemas(_Scope):
    """Classes generated into the per-user schema cache (``nomad-api schema generate --cache``)."""

    __slots__ = ()


plugins = Plugins()
custom_schemas = CustomSchemas()


# ── stale cached modules ───────────────────────────────────────────────────
def warn_if_stale(data: Data, value: Any) -> None:
    """Once per class: warn when a cached module's class differs from the schema the data was written with.

    Runs only when the cache folder exists. Such a module is never used to read the data: it stays
    NOMAD's class from the stored file, or your own class when its fields equal the stored ones.
    """
    from nomad.metainfo import MSection

    if not isinstance(value, MSection) or not _cache_folder().is_dir():
        return
    from ._schema_arg import stored_qualified

    qualified = stored_qualified(data, value)
    if qualified is None:
        return
    with data._lock:
        if f"stale:{qualified}" in data._warned:
            return
        data._warned.add(f"stale:{qualified}")
    from ._schemas import _field_differences

    for item in cached_schemas(data.endpoint):
        if item.origin.qualified_name == qualified and item.cls is not type(value):
            problems = _field_differences(item.cls, type(value))
            if not problems:
                from ._identity import definition_fingerprint, structure_differences

                if definition_fingerprint(item.cls) != definition_fingerprint(type(value)):
                    problems = structure_differences(item.cls, type(value), limit=3)
            if problems:
                warnings.warn(f"The cached nomad_schemas.{item.module}.{item.cls.__name__} differs from the schema "
                              f"this data was written with ({'; '.join(problems[:3])}); the stored schema is used. "
                              f"Generate it again: nomad-api schema generate --entry {qualified[9:].split('.')[0]} "
                              f"--cache --force.", UserWarning, stacklevel=4)
            return
