"""What a deployment offers: ``Deployment(client=client)``, the same object as ``client.data.deployment``.

Everything comes from one ``GET /info`` request (read once, ``refresh()`` reads again):
the NOMAD version, whether it is an Oasis, its parsers (with the file patterns they
match), its plugin packages and their entry points (schema packages, apps,
normalizers, …), and the codes it supports. Every object has ``describe()``.
"""

from __future__ import annotations

import difflib
import re
import time
import warnings
from collections.abc import Iterator
from typing import TYPE_CHECKING, Any, Generic, TypeVar

from .._describe import Description, Row, first_sentence, read_ago

if TYPE_CHECKING:
    from ._compat import Compatibility
    from ..client import NomadClient
    from ..info import DeploymentInfo, PluginPackageInfo
    from ._data import Data

__all__ = ["App", "Catalog", "Deployment", "EntryPoint", "Normalizer", "Parser", "Plugin", "SchemaPlugin",
           "SearchQuantity"]

# NOMAD 2.0.1 matches contents against the first ``config.process.parser_matching_size`` bytes.
MATCHING_SIZE = 12_000

T = TypeVar("T", bound="_Item")


class _Item:
    """Something a deployment has, with a name and a description."""

    kind = "item"

    def __init__(self, deployment: Deployment, name: str, description: str = "") -> None:
        self._deployment, self.name, self.description = deployment, name, description or ""

    def _keys(self) -> tuple[str, ...]:
        return (self.name,)

    def describe(self) -> Description:
        return Description(self.name, self.kind, text=self.description, facts=self._facts())

    def _facts(self) -> tuple[tuple[str, str], ...]:
        return ()

    def _row(self) -> Row:
        return Row(self.name, text=self.description)

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.name}>"


class EntryPoint(_Item):
    """A plugin entry point: what one plugin package adds to the deployment."""

    kind = "entry point"

    def __init__(self, deployment: Deployment, raw: dict[str, Any]) -> None:
        super().__init__(deployment, str(raw.get("name") or raw.get("id")), str(raw.get("description") or ""))
        self.id: str = str(raw.get("id", ""))
        self.type: str = str(raw.get("entry_point_type", ""))
        self.raw: dict[str, Any] = dict(raw)

    @property
    def plugin(self) -> Plugin | None:
        """The plugin package that provides this entry point."""
        package = self.raw.get("plugin_package")
        return self._deployment.plugins.get(package) if package else None

    def _keys(self) -> tuple[str, ...]:
        return (self.name, self.id)

    def _facts(self) -> tuple[tuple[str, str], ...]:
        facts = [("id", self.id), ("type", self.type)]
        if self.raw.get("plugin_package"):
            facts.append(("plugin", str(self.raw["plugin_package"])))
        return tuple(facts)


class Parser(EntryPoint):
    """A parser: which files it reads (``mainfile_name_re``, mime type, contents) and what it is.

    ``matches(path, contents=None)`` applies NOMAD's checks: the file path must match
    ``mainfile_name_re`` in full; with ``contents`` (the start of the file), the
    contents pattern must match too. NOMAD also checks the mime type and siblings.
    """

    kind = "parser"

    def __init__(self, deployment: Deployment, raw: dict[str, Any]) -> None:
        super().__init__(deployment, raw)
        full = str(raw.get("name") or raw.get("id"))
        self.name = full.removeprefix("parsers/")
        self.full_name = full
        self.aliases: tuple[str, ...] = tuple(raw.get("aliases") or ())
        self.mainfile_name_re: str | None = raw.get("mainfile_name_re")
        self.mainfile_mime_re: str | None = raw.get("mainfile_mime_re")
        self.mainfile_contents_re: str | None = raw.get("mainfile_contents_re")
        self.built_in = not raw.get("plugin_package")
        self._compiled: dict[str, re.Pattern[str] | None] = {}

    def _keys(self) -> tuple[str, ...]:
        return (self.name, self.full_name, self.id, *self.aliases)

    def _pattern(self, attribute: str) -> re.Pattern[str] | None:
        """The compiled pattern, once per parser; an invalid one never matches (warned once)."""
        if attribute not in self._compiled:
            source = getattr(self, attribute)
            try:
                self._compiled[attribute] = re.compile(source) if source else None
            except re.error as error:
                warnings.warn(f"Parser {self.name}: the deployment's {attribute} {source!r} is not a valid "
                              f"pattern ({error}); treating it as no match.", RuntimeWarning, stacklevel=3)
                self._compiled[attribute] = None
        return self._compiled[attribute]

    def matches(self, path: str, *, contents: str | bytes | None = None) -> bool:
        """Whether NOMAD would consider ``path`` (relative to the project) a mainfile of this parser.

        The patterns come from the deployment. Like NOMAD, only the first
        ``MATCHING_SIZE`` bytes of ``contents`` are checked, which also bounds the work
        a pattern can do; Python's regular expressions cannot be interrupted, so use
        ``contents`` only with deployments you trust.
        """
        name_re = self._pattern("mainfile_name_re")
        if name_re is None or name_re.fullmatch(path) is None:
            return False
        contents_re = self._pattern("mainfile_contents_re") if contents is not None else None
        if contents_re is not None:
            if isinstance(contents, bytes):
                text = contents[:MATCHING_SIZE].decode("utf-8", "replace")
            else:
                text = contents[:MATCHING_SIZE]
            return contents_re.search(text) is not None
        return True

    def _facts(self) -> tuple[tuple[str, str], ...]:
        facts = [("full name", self.full_name)]
        if self.id and self.id != self.full_name:
            facts.append(("id", self.id))
        facts.append(("plugin", str(self.raw.get("plugin_package") or "built in")))
        for label, value in (("file name", self.mainfile_name_re), ("mime type", self.mainfile_mime_re),
                             ("contents", self.mainfile_contents_re)):
            if value:
                facts.append((label, first_sentence(value, 70)))
        if self.raw.get("supported_compressions"):
            facts.append(("compressed", ", ".join(self.raw["supported_compressions"])))
        return tuple(facts)

    def _row(self) -> Row:
        return Row(self.name, str(self.raw.get("plugin_package") or "built in"), text=self.description)


class SchemaPlugin(EntryPoint):
    """A schema package entry point: section definitions a plugin installs on the deployment.

    ``module`` is the Python module its classes live in, such as ``runschema``.
    ``sections()`` lists its classes that entries use, typed; ``section(name)`` gives
    one; ``to_python()`` writes a ``schemas.py`` for them.
    """

    kind = "schema package"

    @property
    def module(self) -> str:
        return self.id.split(":", 1)[0]

    def _counts(self, size: int) -> dict[str, int]:
        """Entries per class of this package: one aggregation of ``section_defs`` (``entries:read``)."""
        package = self.module.split(".", 1)[0]
        prefix = self.module.split(".", 1)[0] + "."
        data = self._deployment._data
        counts = data.entries._terms("section_defs.definition_qualified_name", size, include=package)
        return {name: count for name, count in counts.items() if str(name).startswith(prefix)}

    def sections(self, *, size: int = 100) -> list[type]:
        """The package's classes that entries you can see use, most used first, as typed classes.

        One search aggregation (``entries:read``). Only classes installed locally are
        returned; install the plugin's distribution to get the others.
        """
        from ._metainfo import installed_class

        found = [installed_class(name) for name in self._counts(size)]
        return [cls for cls in found if cls is not None]

    def section(self, name: str) -> type:
        """One class of this package, by its name (``XPSMeasurement``) or full name."""
        from ._metainfo import installed_class

        if "." in name:
            cls = installed_class(name)
        else:
            cls = next((c for c in self.sections() if c.__name__ == name), None)
        if cls is None:
            fix = self._install_hint()
            if fix:
                raise KeyError(f"{name!r} comes from the deployment's plugin {self.raw.get('plugin_package')!r}, "
                               f"which is not installed here (or another version): {fix}, then import it.")
            raise KeyError(f"{self.name} has no section {name!r} that the deployment serves or entries use.")
        return cls

    def _install_hint(self) -> str | None:
        """The pip command for this plugin when it is missing here or another version, else None."""
        from ._compat import check

        package = self.raw.get("plugin_package")
        if not package:
            return None
        try:
            result = check(self._deployment)[package]
        except KeyError:
            return None
        return result.fix

    def to_python(
        self,
        path: str | None = None,
        *,
        sections: list[type] | None = None,
        replace_existing: bool = False,
    ) -> str:
        """A ``schemas.py`` that imports the package's installed classes, for editor completion.

        Written to ``path`` when given; returned as text. It only imports classes from
        the plugin distribution installed locally; it never generates class bodies
        from the deployment's JSON Schema.
        """
        from ._metainfo import python_source

        title = (f"schemas.py for the {self.name} schema package ({self.module}).\n\n"
                 f"Read from {self._deployment.endpoint} by the NOMAD Python SDK; edit as you need.")
        text = python_source(sections if sections is not None else self.sections(), title=title)
        if path is not None:
            from .._core.values import write_file

            write_file(path, lambda write: write(text.encode("utf-8")), replace_existing=replace_existing)
        return text

    def describe(self) -> Description:
        counts = self._counts(100)
        rows = tuple(Row(name.rsplit(".", 1)[-1], name, str(count)) for name, count in counts.items())
        return Description(self.name, self.kind, text=self.description, facts=self._facts(),
                           groups=(("Sections with data", rows),) if rows else ())

    def _keys(self) -> tuple[str, ...]:
        return (self.name, self.id, self.module, str(self.raw.get("plugin_package") or ""))

    def _row(self) -> Row:
        return Row(self.name, self.module, text=self.description)


class App(EntryPoint):
    """A search app of the GUI: a label, a path, and the resource it searches."""

    kind = "app"

    def __init__(self, deployment: Deployment, raw: dict[str, Any]) -> None:
        super().__init__(deployment, raw)
        app = raw.get("app") if isinstance(raw.get("app"), dict) else {}
        self.label: str = str(app.get("label") or self.name)
        self.path: str = str(app.get("path") or "")
        self.category: str = str(app.get("category") or "")
        self.description = str(app.get("description") or self.description)
        self.name = self.path or self.id

    def _keys(self) -> tuple[str, ...]:
        return (self.path, self.label, self.id)

    def _row(self) -> Row:
        return Row(self.path, self.label, self.category, self.description)


class Normalizer(EntryPoint):
    kind = "normalizer"


class SearchQuantity(_Item):
    """A quantity an app can search: built in, or added by a plugin's schema (``dynamic``)."""

    kind = "search quantity"

    def __init__(self, deployment: Deployment, info: Any) -> None:
        super().__init__(deployment, info.quantity, info.description or "")
        self.dtype, self.unit, self.shape = info.dtype, info.unit, info.shape
        self.dynamic, self.aggregatable, self.repeats = info.dynamic, info.aggregatable, info.repeats
        self.schema = info.quantity.split("#", 1)[1] if "#" in info.quantity else None

    def _facts(self) -> tuple[tuple[str, str], ...]:
        facts = [("type", str(self.dtype or "")), ("unit", str(self.unit or "")),
                 ("dynamic", "yes: defined by a schema, search it with F.of()" if self.dynamic else "no"),
                 ("aggregatable", "yes" if self.aggregatable else "no")]
        return tuple(fact for fact in facts if fact[1])

    def _row(self) -> Row:
        kind = str(self.dtype or "") + (f" [{self.unit}]" if self.unit else "")
        return Row(self.name, kind, "dynamic" if self.dynamic else "", self.description)


class Plugin(_Item):
    """An installed plugin package (name, version, links, and its entry points)."""

    kind = "plugin"

    def __init__(self, deployment: Deployment, info: PluginPackageInfo) -> None:
        super().__init__(deployment, info.name, info.description or "")
        self.version, self.homepage = info.version, info.homepage
        self.documentation, self.repository = info.documentation, info.repository
        self._entry_point_ids = info.entry_points

    @property
    def entry_points(self) -> list[EntryPoint]:
        return [point for point in self._deployment._entry_points() if point.id in self._entry_point_ids]

    def _facts(self) -> tuple[tuple[str, str], ...]:
        facts = [(label, value) for label, value in (("version", self.version), ("homepage", self.homepage),
                                                      ("documentation", self.documentation),
                                                      ("repository", self.repository)) if value]
        return tuple(facts)

    def describe(self) -> Description:
        rows = tuple(Row(point.name, point.type, text=point.description) for point in self.entry_points)
        return Description(self.name, self.kind, text=self.description, facts=self._facts(),
                           groups=(("Entry points", rows),) if rows else ())

    def _row(self) -> Row:
        return Row(self.name, self.version or "", text=self.description)


class Catalog(Generic[T]):
    """Things a deployment has, by name: iterate them, ``catalog["vasp"]``, ``find("xps")``, ``describe()``."""

    def __init__(self, title: str, items: list[T]) -> None:
        self._title, self._items = title, items
        self._by_key: dict[str, T] = {}
        for item in items:
            for key in item._keys():
                if key:
                    self._by_key.setdefault(key, item)

    def __iter__(self) -> Iterator[T]:
        return iter(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, name: object) -> bool:
        return name in self._by_key

    def __getitem__(self, name: str) -> T:
        try:
            return self._by_key[name]
        except KeyError:
            close = difflib.get_close_matches(name, [item.name for item in self._items], n=3)
            hint = f" Did you mean {', '.join(close)}?" if close else ""
            raise KeyError(f"The deployment has no {self._title.lower().rstrip('s')} {name!r}.{hint}") from None

    def get(self, name: str, default: Any = None) -> T | Any:
        return self._by_key.get(name, default)

    @property
    def names(self) -> list[str]:
        return [item.name for item in self._items]

    def find(self, text: str) -> list[T]:
        """The items whose name or description contains ``text`` (case-insensitive)."""
        needle = text.lower()
        return [item for item in self._items if needle in item.name.lower() or needle in item.description.lower()]

    def describe(self) -> Description:
        return Description(self._title, "catalog", groups=((self._title, tuple(item._row() for item in self._items)),))

    def __repr__(self) -> str:
        shown = ", ".join(self.names[:5]) + (", …" if len(self._items) > 5 else "")
        return f"<{self._title}: {len(self._items)} ({shown})>"


class Parsers(Catalog[Parser]):
    def for_file(self, path: str, *, contents: str | bytes | None = None) -> list[Parser]:
        """The parsers that would read ``path`` (relative to the project), in NOMAD's matching order.

        Pass ``contents`` (the start of the file) to apply the parsers' contents patterns
        too; without it only the file name is checked, so more parsers may match. The
        patterns come from the deployment; only the first ``MATCHING_SIZE`` bytes are checked.
        """
        found = [parser for parser in self._items if parser.matches(path, contents=contents)]
        return sorted(found, key=lambda p: (int(p.raw.get("level") or 0), int(p.raw.get("matching_order") or 0),
                                            p.name))


class Deployment:
    """The deployment the client is connected to: version, parsers, plugins, schema packages, apps.

    ``Deployment(client=client)`` is ``client.data.deployment``. It reads ``GET /info``
    once (``info:read``); ``refresh()`` reads again.
    """

    def __new__(cls, *, client: NomadClient) -> Deployment:
        from ._data import _data_for

        return _data_for(client, None, "Deployment").deployment

    def __init__(self, *, client: NomadClient | None = None) -> None:
        """Construction happens in ``__new__``; there is one deployment object per client."""

    @classmethod
    def _make(cls, data: Data) -> Deployment:
        deployment = object.__new__(cls)
        deployment._data, deployment._info, deployment._cache = data, None, {}
        deployment._read_at = None
        return deployment

    @property
    def info(self) -> DeploymentInfo:
        """NOMAD's ``/info`` reply as a typed record. Reads once."""
        if self._info is None:
            self._info, self._read_at = self._data._client.info.get(), time.time()
        return self._info

    def refresh(self) -> Deployment:
        """Read ``/info`` again now."""
        self._forget()
        self.info
        return self

    def _forget(self) -> None:
        self._info, self._cache, self._read_at = None, {}, None

    def sync_plugins(self, *, only: tuple[str, ...] | list[str] = (), dry_run: bool = False, yes: bool = False,
                     requirements: str | None = None, allow_system: bool = False,
                     allow_unconfirmed: bool = False) -> Any:
        """Install this deployment's schema plugins, in its versions, into the current Python environment.

        Without ``yes=True`` nothing is installed and the report lists the planned commands. Same as
        ``nomad-api plugins sync``. Only confirmed requirements are installed (an exact release of a
        known distribution); a guessed distribution name or an assumed Git tag needs
        ``allow_unconfirmed=True``; invalid values from the deployment are refused. Returns a
        ``PluginSyncReport`` (per plugin: requirement, its source, and
        ``matching``/``planned``/``installed``/``failed``/``skipped``/``refused``).
        """
        from ._compat import sync_plugins

        return sync_plugins(self, only=only, dry_run=dry_run, yes=yes, requirements=requirements,
                            allow_system=allow_system, allow_unconfirmed=allow_unconfirmed)

    def compatibility(self) -> Compatibility:
        """How the installed nomad-lab and plugin distributions compare with this deployment.

        Compares the deployment's NOMAD version and each plugin package it lists with
        what is installed here; packages differing in major.minor, or missing, are
        ``problems``, each with a ``fix``. Reads ``/info`` once (``info:read``).
        """
        from ._compat import check

        return check(self)

    @property
    def endpoint(self) -> str:
        return self._data.endpoint

    @property
    def version(self) -> str | None:
        return self.info.version

    @property
    def name(self) -> str | None:
        """The deployment's name, such as ``nomad-prod``."""
        return self.info.deployment

    @property
    def oasis(self) -> bool:
        return self.info.oasis

    @property
    def statistics(self) -> dict[str, Any]:
        """Counts NOMAD collects, such as ``n_entries`` and ``n_uploads`` (may be empty)."""
        return dict(self.info.statistics or {})

    # ── catalogs ─────────────────────────────────────────────────────────────
    def _entry_points(self) -> list[EntryPoint]:
        if "points" not in self._cache:
            kinds = {"parser": Parser, "schema_package": SchemaPlugin, "app": App, "normalizer": Normalizer}
            self._cache["points"] = [kinds.get(raw.get("entry_point_type"), EntryPoint)(self, raw)
                                     for raw in self.info.plugin_entry_points]
        return self._cache["points"]

    def _of(self, kind: type[T]) -> list[T]:
        return [point for point in self._entry_points() if type(point) is kind]

    @property
    def parsers(self) -> Parsers:
        """Every parser: plugin parsers with their file patterns, and NOMAD's built-in ones by name."""
        if "parsers" not in self._cache:
            items = self._of(Parser)
            known = {key for parser in items for key in parser._keys()}
            for name in self.info.parsers:
                if ":" in name or name in known or f"parsers/{name}" in known:
                    continue
                items.append(Parser(self, {"name": name}))
                known.add(name)
            self._cache["parsers"] = Parsers("Parsers", items)
        return self._cache["parsers"]

    @property
    def plugins(self) -> Catalog[Plugin]:
        if "plugins" not in self._cache:
            self._cache["plugins"] = Catalog("Plugins", [Plugin(self, info) for info in self.info.plugin_packages])
        return self._cache["plugins"]

    @property
    def schema_packages(self) -> Catalog[SchemaPlugin]:
        """The schema packages plugins install (their section definitions are typed on read)."""
        return self._catalog("schema_packages", "Schema packages", SchemaPlugin)

    @property
    def apps(self) -> Catalog[App]:
        return self._catalog("apps", "Apps", App)

    @property
    def normalizers(self) -> Catalog[Normalizer]:
        """Plugin normalizers, and NOMAD's built-in ones by name."""
        if "normalizers" not in self._cache:
            items = self._of(Normalizer)
            known = {point.name for point in items}
            items += [Normalizer(self, {"name": name}) for name in self.info.normalizers if name not in known]
            self._cache["normalizers"] = Catalog("Normalizers", items)
        return self._cache["normalizers"]

    @property
    def codes(self) -> dict[str, str | None]:
        """The codes and input formats the parsers support, with their homepages."""
        return {code.code_name: code.code_homepage for code in self.info.codes}

    def search_quantities(self, *, app: str = "entries", dynamic: bool | None = None, text: str | None = None,
                          page_size: int = 100) -> Catalog[SearchQuantity]:
        """The quantities an app searches (``apps:read``): ``dynamic=True`` only those plugins add.

        Plugin quantities are named ``data.<path>#<class>``; search them with
        ``F.of(cls).<path>``. ``text`` keeps quantities whose name contains it.
        """
        infos = self._data._client.entries.search_quantities(app_path=app, input=text, page_size=page_size)
        items = [SearchQuantity(self, info) for info in infos if dynamic is None or info.dynamic == dynamic]
        return Catalog("Search quantities", items)

    def _catalog(self, key: str, title: str, kind: type[T]) -> Catalog[T]:
        if key not in self._cache:
            self._cache[key] = Catalog(title, self._of(kind))
        return self._cache[key]

    def describe(self) -> Description:
        info = self.info
        facts = [("endpoint", self.endpoint), ("NOMAD", info.version or "unknown"),
                 ("Oasis", "yes" if info.oasis else "no")]
        if info.deployment:
            facts.append(("name", info.deployment))
        facts.append(("read", read_ago(self._read_at)))
        counts = [(len(self.parsers), "parsers"), (len(self.plugins), "plugins"),
                  (len(self.schema_packages), "schema packages"), (len(self.apps), "apps"),
                  (len(self.codes), "codes")]
        facts.append(("has", ", ".join(f"{n} {label if n != 1 else label[:-1]}" for n, label in counts)))
        rows = tuple(plugin._row() for plugin in self.plugins)
        return Description(info.deployment or self.endpoint, "deployment", facts=tuple(facts),
                           groups=(("Plugins", rows),) if rows else ())

    def __repr__(self) -> str:
        if self._info is None:
            return f"<Deployment {self.endpoint}>"
        kind = "Oasis" if self._info.oasis else "NOMAD"
        return f"<Deployment {self._info.deployment or self.endpoint} · {kind} {self._info.version}>"
