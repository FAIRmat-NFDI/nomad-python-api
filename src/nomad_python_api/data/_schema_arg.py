"""One ``schema=`` for everything: what a value passed as ``schema=`` means when writing and reading.

``schema=`` accepts whatever the user has at hand — an installed class (nomad-lab or a plugin),
a class from a generated module or written with ``project.schemas.create``, a plain local
class, a ``SchemaPackage``, an ``Entry``, a definition ID, a schema reference, a qualified name
``entry_id:<schema entry>.<Name>``, a dotted class name, a plugin scope (``plugins.zeiss_lab``),
a ``DataModelBinding``, or ``"embed"``. This module turns each into the class to build or check
with, and holds ``check_schema`` and the field comparison with the deployment's plugin classes."""

from __future__ import annotations

import enum
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from nomad.metainfo import MSection
from typing import TYPE_CHECKING, Any, Literal, TypeAlias, Union
import json
from dataclasses import dataclass, field
from hashlib import sha256
from typing import TYPE_CHECKING, Generic, TypeVar
from typing import Any
from weakref import WeakKeyDictionary


if TYPE_CHECKING:
    from ._data import Data
    from ._entry import Entry
    from ._packages import SchemaPackage
    from ._project import Project


DEFINITION_ID = re.compile(r"[a-f0-9]{40}")
QUALIFIED = re.compile(r"^entry_id:(?P<entry>[A-Za-z0-9_-]+)\.(?P<name>[A-Za-z_][\w.]*)$")

_ACCEPTED = ("a section class, a SchemaPackage, an Entry, a definition ID, a schema reference "
             "(../uploads/<id>/raw/<file>#/definitions/...), a qualified name entry_id:<schema entry>.<Name>, "
             "a class name such as 'nomad.datamodel.metainfo.eln.ELNSample', plugins.<name>, a DataModelBinding, "
             "or 'embed'")


class SchemaCheckStatus(str, enum.Enum):
    """Whether a class was compared with a schema, and with what outcome."""

    MATCH = "match"            # compared: the same
    MISMATCH = "mismatch"      # compared: ``differences`` lists how
    UNKNOWN = "unknown"        # not compared (``reason``): the deployment could not be read; NOMAD decides


@dataclass(frozen=True)
class SchemaCheck:
    """The result of :func:`check_schema`: ``status``, and how your class differs from the stored one.

    ``ok`` (and ``bool(check)``) is true only for ``MATCH``: a comparison that could not run is
    ``UNKNOWN`` with a ``reason``, never reported as a match.
    """

    status: SchemaCheckStatus
    differences: tuple[str, ...]
    source: str
    reason: str | None = None

    @property
    def ok(self) -> bool:
        return self.status is SchemaCheckStatus.MATCH

    def __bool__(self) -> bool:
        return self.ok

    def __str__(self) -> str:
        if self.status is SchemaCheckStatus.MATCH:
            return f"matches {self.source}"
        if self.status is SchemaCheckStatus.UNKNOWN:
            return (f"not compared with {self.source}: {self.reason}; NOMAD decides when it processes the file")
        return f"differs from {self.source}:\n" + "\n".join(f"  {line}" for line in self.differences)

    @classmethod
    def compared(cls, differences: list[str] | tuple[str, ...], source: str) -> SchemaCheck:
        status = SchemaCheckStatus.MISMATCH if differences else SchemaCheckStatus.MATCH
        return cls(status, tuple(differences), source)


# ── what a schema= value names ─────────────────────────────────────────────
def is_section_class(value: Any) -> bool:
    return isinstance(value, type) and issubclass(value, MSection)


def stored_section(data: Data, schema: Any) -> tuple[type[MSection], SchemaPackage | None]:
    """``(class, package)`` for any non-class ``schema=`` value (an ID, a reference, an entry, …).

    ``package`` is the stored schema package for a schema file's class, ``None`` for an
    installed (nomad-lab or plugin) class.
    """
    from ._entry import Entry
    from ._packages import SchemaPackage, schema_package
    from ._schemas import CUSTOM_REF

    if isinstance(schema, (SchemaPackage, Entry)):
        package = schema_package(data, schema)
        return _single(package), package
    if not isinstance(schema, str):
        raise TypeError(f"schema= must be {_ACCEPTED}.")
    if DEFINITION_ID.fullmatch(schema):
        qualified = qualified_for_id(data, schema)
        if qualified is None:
            package = SchemaPackage(schema, client=data._client)
            return package.section(package.section_name(schema)), package
        return stored_section(data, qualified) if qualified.startswith("entry_id:") else (_installed(data, qualified), None)
    match = QUALIFIED.match(schema)
    if match:
        name = match["name"]
        if "." in name:
            raise ValueError(f"{schema} is a section inside {name.split('.')[0]}; write data with its top-level "
                             f"section, schema='entry_id:{match['entry']}.{name.split('.')[0]}'.")
        package = schema_package(data, data.entry(match["entry"]))
        return package.section(name), package
    match = CUSTOM_REF.match(schema)
    if match:
        package = schema_package(data, schema)
        index = package._package().index_of(match["fragment"])
        if index is None:
            raise KeyError(f"{schema}: the schema file has no such section; it has {', '.join(package._package().names())}.")
        return package._package().section(index), package
    if "." in schema and not schema.startswith(("../", "#", "/")):
        return _installed(data, schema), None
    raise ValueError(f"schema={schema!r}: pass {_ACCEPTED}.")


def _single(package: SchemaPackage) -> type[MSection]:
    sections = package.sections
    if len(sections) != 1:
        raise ValueError(f"Schema package {package.name!r} has several sections "
                         f"({', '.join(c.__name__ for c in sections)}); pass one: "
                         f"schema=package.section('Name') or schema='{package.qualified_name(sections[0].__name__)}'.")
    return sections[0]


def _installed(data: Data, name: str) -> type[MSection]:
    """The installed class for a dotted name; ``PluginNotInstalledError`` (with the fix) if missing."""
    from ._metainfo import section_class

    cls = section_class(name.split("@", 1)[0])
    if cls is None:
        from ..exceptions import PluginNotInstalledError

        root = name.split(".", 1)[0]
        raise PluginNotInstalledError(root, plugin_fixes(data, root))
    return cls


def plugin_fixes(data: Data | None, plugin: str) -> list[str]:
    """How to install a plugin, with the deployment's URL and version when already known (no request)."""
    url = f" --url {data.endpoint}" if data is not None else " --url <deployment>"
    fixes = [f"Install it: nomad-api plugins sync{url} --only {plugin} "
             f"(or client.data.deployment.sync_plugins(only=[{plugin!r}], yes=True))."]
    if data is not None:
        from ._compat import _plugin_for

        found = _plugin_for(data, f"{plugin}.x")
        if found is not None and found[1]:
            fixes.append(f'Or by hand: pip install "{found[0]}=={found[1]}".')
    return fixes


def qualified_for_id(data: Data, definition_id: str) -> str | None:
    """NOMAD's name for a definition ID, from its search index (``section_defs``); None if not indexed."""
    page = data._client.entries.query(
        owner="visible", query={"section_defs.definition_id": definition_id}, pagination={"page_size": 1},
        required={"include": ["entry_id", "section_defs.definition_qualified_name", "section_defs.definition_id"]})
    for hit in list(getattr(page, "data", None) or []):
        values = hit if isinstance(hit, dict) else hit.model_dump()
        for item in values.get("section_defs") or []:
            if item.get("definition_id") == definition_id:
                return str(item.get("definition_qualified_name"))
    return None


# ── writing ────────────────────────────────────────────────────────────────
def for_create(project: Project, data: Any, schema: Any) -> tuple[type[MSection], Any]:
    """``(class to build/check with, schema package or None)`` for ``Entry.create(..., schema=...)``."""
    from ._namespaces import PluginScope
    from ._packages import SchemaPackage, schema_package

    facade = project._data
    if schema is None and isinstance(data, MSection) and origin_for(facade, type(data)) is not None:
        schema = type(data)                     # a class written with schemas.create or generated: its stored schema
    if schema is None or schema == "embed":
        if isinstance(data, Mapping):
            raise TypeError(f"Pass schema= to write a dict of values: {_ACCEPTED}.")
        return type(data), None
    if isinstance(schema, DataModelBinding):
        schema = schema.model
    if isinstance(schema, PluginScope):
        if not isinstance(data, MSection):
            raise TypeError(f"schema={schema!r} names a plugin, not a class; pass the class for a dict of values: "
                            f"schema={schema!r}.<ClassName>.")
        if not schema.contains(type(data)):
            from ..exceptions import DataModelMismatchError

            raise DataModelMismatchError(f"a class of the plugin {schema.name}", type(data).m_def.qualified_name())
        return type(data), None
    origin = origin_for(facade, schema)
    if origin is not None:                      # generated, or stored with schemas.create: its stored schema
        package = schema_package(facade, schema)
        return package.section(origin.name), package
    if isinstance(schema, SchemaPackage):
        if isinstance(data, MSection):
            return schema.section(type(data).m_def.name), schema
        return _single(schema), schema
    if is_section_class(schema):
        return schema, None
    cls, package = stored_section(facade, schema)
    return cls, package


def compare_with_deployment(data: Data, cls: type[MSection]) -> SchemaCheck | None:
    """An installed plugin class compared with the deployment's; None if not a plugin class.

    Reads NOMAD's JSON Schema of the class once per client (``/schemas/<class>``) and compares
    the fields the class defines itself: names, and for quantities NOMAD's type (``nomad_type``),
    unit, and shape. Inherited fields come from nomad-lab, whose version is compared by
    ``deployment.compatibility()``; normalizer code is never published, so it is not compared.
    ``SchemaNotStoredError`` if the deployment does not have the class; ``UNKNOWN`` (with the reason)
    when its definition cannot be read: no permission, a server error, or no connection.
    """
    from ..exceptions import HttpResponseError, SchemaNotFoundError, SchemaNotStoredError, TransportError
    from ._packages import Schema
    from ._schemas import _importable

    name = cls.m_def.qualified_name()
    root = name.split(".", 1)[0]
    if root == "nomad" or not _importable(cls):    # nomad-lab's own, or not from an installed package
        return None
    if type(cls.m_def.m_parent).__name__ == "Section":  # an inner section: /schemas cannot find it by name
        return None
    try:
        document = Schema(name, client=data._client).json_schema()
    except SchemaNotFoundError:
        raise SchemaNotStoredError(name, f"the deployment {data.endpoint} does not have this class (plugin {root!r}).", [
            f"check the deployment's plugins: client.data.deployment.compatibility()",
            f"write it with a schema file instead: project.schemas.create({cls.__name__}), then schema={cls.__name__}",
            "skip this check: check_deployment=False (NOMAD then decides when it processes the file)",
        ]) from None
    except HttpResponseError as error:
        return _unknown(name, f"the deployment answered {error.status_code} for /schemas/{name}")
    except TransportError as error:
        return _unknown(name, f"the deployment could not be reached ({error})")
    properties = document.get("properties") or {}
    theirs = set(properties) - {"m_def"}
    mine = {q.name for q in cls.m_def.quantities} | {s.name for s in cls.m_def.sub_sections}
    problems = [f"{cls.__name__}.{field}: only in your installed {root}" for field in sorted(mine - theirs)]
    problems += [f"{cls.__name__}.{field}: only in the deployment's {root}" for field in sorted(theirs - mine)]
    for quantity in sorted(cls.m_def.quantities, key=lambda q: q.name):
        spec = properties.get(quantity.name)
        if isinstance(spec, Mapping) and "nomad_type" in spec:
            problems += [f"{cls.__name__}.{quantity.name}: {what} is {here} in your installed {root}, "
                         f"{there} on the deployment"
                         for what, here, there in _quantity_differences(quantity, spec)]
    return SchemaCheck.compared(problems, f"the deployment's {name}")


def _unknown(name: str, reason: str) -> SchemaCheck:
    return SchemaCheck(SchemaCheckStatus.UNKNOWN, (), f"the deployment's {name}", reason)


def _type_name(quantity: Any) -> str:
    """NOMAD's name for a quantity's type, as its JSON Schema writes it (``nomad_type``)."""
    kind = quantity.type
    return str(kind.standard_type()) if hasattr(kind, "standard_type") else type(kind).__name__


def _quantity_differences(quantity: Any, spec: Mapping[str, Any]) -> list[tuple[str, str, str]]:
    """``(aspect, yours, theirs)`` for the type, unit, and shape of one quantity."""
    found = []
    mine_type, their_type = _type_name(quantity), str(spec.get("nomad_type"))
    if mine_type != their_type:
        found.append(("the type", mine_type, their_type))
    value, levels = spec, []
    complex_parts = spec.get("properties") if spec.get("type") == "object" else None
    if isinstance(complex_parts, Mapping) and isinstance(complex_parts.get("re"), Mapping):
        value = complex_parts["re"]             # complex numbers: {"re": ..., "im": ...}, each shaped and unit-ed
    while isinstance(value, Mapping) and value.get("type") == "array" and isinstance(value.get("items"), Mapping):
        size = value.get("minItems")
        levels.append(size if isinstance(size, int) and size == value.get("maxItems") else "*")
        value = value["items"]
    their_unit = value.get("unit") if isinstance(value, Mapping) else None
    mine_unit = str(quantity.unit) if quantity.unit is not None else None
    if not _same_unit(mine_unit, their_unit):
        found.append(("the unit", mine_unit or "none", str(their_unit or "none")))
    if "$ref" not in (value if isinstance(value, Mapping) else {}):
        mine_shape = [size if isinstance(size, int) else "*" for size in (quantity.shape or [])]
        if mine_shape != levels:
            found.append(("the shape", _shape(mine_shape), _shape(levels)))
    return found


def _shape(levels: list[Any]) -> str:
    return "scalar" if not levels else "[" + ", ".join(str(level) for level in levels) + "]"


def _same_unit(mine: str | None, theirs: Any) -> bool:
    if mine is None or theirs is None:
        return mine is None and theirs is None
    if mine == theirs:
        return True
    try:
        from nomad.units import ureg

        return bool(ureg.Unit(mine) == ureg.Unit(str(theirs)))
    except Exception:
        return False


def check_deployment(data: Data, cls: type[MSection]) -> SchemaCheck | None:
    """``SchemaMismatchError`` when the installed plugin class differs from the deployment's.

    When the comparison cannot run (``UNKNOWN``) the write goes ahead and a warning, once per class
    and client, says so: NOMAD then decides when it processes the file.
    """
    check = compare_with_deployment(data, cls)
    if check is not None and check.status is SchemaCheckStatus.UNKNOWN:
        key = f"unknown:{cls.m_def.qualified_name()}"
        with data._lock:
            first = key not in data._warned
            data._warned.add(key)
        if first:
            import warnings

            warnings.warn(f"{cls.m_def.qualified_name()} was not compared with {check.source}: {check.reason}. "
                          f"Writing anyway; NOMAD decides when it processes the file.", UserWarning, stacklevel=5)
    if check is not None and check.status is SchemaCheckStatus.MISMATCH:
        from ..exceptions import SchemaMismatchError

        problems = list(check.differences)
        root = cls.m_def.qualified_name().split(".", 1)[0]
        raise SchemaMismatchError(cls.m_def.qualified_name(), [
            *problems, f"install the deployment's version: nomad-api plugins sync --url {data.endpoint} --only {root} "
                       f"(or pass check_deployment=False)"])
    return check


# ── reading ────────────────────────────────────────────────────────────────
def stored_qualified(data: Data | None, value: MSection) -> str | None:
    """``entry_id:<schema entry>.<Name>`` for a section whose class comes from a project's schema file."""
    from ._archive import SdkContext

    definition = type(value).m_def
    root = definition.m_root()
    context = getattr(root, "m_context", None)
    if isinstance(context, SdkContext) and root is not definition:
        names = []
        current = definition
        while current is not None and type(current).__name__ == "Section":
            names.append(current.name)
            current = current.m_parent
        return f"entry_id:{context._entry.id}.{'.'.join(reversed(names))}"
    if data is None:
        return None
    from ._packages import SchemaPackage
    from ._schemas import CUSTOM_REF

    match = CUSTOM_REF.match(data._schemas.reference_for(type(value)) or "")
    if match is None or match["upload"] is None:
        return None
    return SchemaPackage._make(data, upload_id=match["upload"], path=match["path"]).qualified_name(definition.name)


def _stored_file(data: Data | None, value: MSection) -> tuple[str, str] | None:
    """``(project, file)`` of the schema file that defines ``value``'s class, or None."""
    if data is None:
        return None
    from ._schemas import CUSTOM_REF

    match = CUSTOM_REF.match(data._schemas.reference_for(type(value)) or "")
    return (match["upload"], match["path"]) if match and match["upload"] else None


def check_read(value: Any, schema: Any, where: str, data: Data | None, entry: Entry | None = None) -> bool:
    """True when ``value`` is what ``schema`` names; raises ``DataModelMismatchError``/``SchemaMismatchError``.

    Handles every ``schema=`` form except ``DataModelBinding`` (checked by ``Entry.data_as_model``).
    """
    from ..exceptions import DataModelMismatchError
    from ._entry import Entry as EntryType, _matches_origin
    from ._namespaces import PluginScope
    from ._packages import SchemaPackage

    actual = (value.m_def.qualified_name() if isinstance(value, MSection) else
              (value.get("m_def") if isinstance(value, dict) and isinstance(value.get("m_def"), str) else
               (type(value).__name__ if value is not None else None)))
    if schema == "embed":
        raise ValueError("schema='embed' is for writing; to read, pass the class, the entry, or nothing.")
    if isinstance(schema, PluginScope):
        if isinstance(value, MSection) and schema.contains(type(value)):
            return True
        raise DataModelMismatchError(f"a class of the plugin {schema.name} (at {where})", actual)
    if is_section_class(schema):
        if isinstance(value, schema):
            return True
        if isinstance(value, MSection) and _matches_origin(value, schema, data):
            return True
        if isinstance(value, MSection) and _matches_fields(value, schema, data):
            return True
        raise DataModelMismatchError(f"{schema.m_def.qualified_name()} (at {where})", actual)
    if not isinstance(value, MSection):
        raise DataModelMismatchError(f"{schema!r} (at {where})", actual)
    if isinstance(schema, str) and DEFINITION_ID.fullmatch(schema):
        used = _section_defs(entry)
        qualified = used.get(schema) if used is not None else (qualified_for_id(data, schema) if data else None)
        if qualified is None:
            raise DataModelMismatchError(f"definition {schema} (at {where})", actual)
        schema = qualified
    if isinstance(schema, str) and QUALIFIED.match(schema):
        here = stored_qualified(data, value)
        if here == schema:
            return True
        raise DataModelMismatchError(f"{schema} (at {where})", here or actual)
    if isinstance(schema, (SchemaPackage, EntryType)) or (isinstance(schema, str) and "/raw/" in schema):
        from ._packages import schema_package

        if data is None:
            raise TypeError("Checking against a package needs the client's data; use Entry.get(..., client=...).")
        package = schema_package(data, schema)
        here = _stored_file(data, value)
        if here == (package.project.id, package.path):
            return True
        raise DataModelMismatchError(f"a class of {package.path} in project {package.project.id} (at {where})",
                                     f"{actual}" + (f" from {here[1]} in project {here[0]}" if here else ""))
    if isinstance(schema, str):
        if actual == schema or any(getattr(base, "m_def", None) is not None and base.m_def.qualified_name() == schema
                                   for base in type(value).__mro__):
            return True
        raise DataModelMismatchError(f"{schema} (at {where})", actual)
    raise TypeError(f"schema= must be {_ACCEPTED}.")


def _section_defs(entry: Entry | None) -> dict[str, str] | None:
    """Definition ID → qualified name of the definitions the entry uses (from its metadata)."""
    if entry is None:
        return None
    if entry._metadata is not None:
        metadata = entry._metadata
        items = metadata["section_defs"] if "section_defs" in metadata else None
    else:                                       # only these fields: an entry's full metadata can be large
        page = entry._data._client.entries.query(
            owner="visible", query={"entry_id": entry.id}, pagination={"page_size": 1},
            required={"include": ["entry_id", "section_defs.definition_qualified_name",
                                  "section_defs.definition_id"]})
        hits = [hit if isinstance(hit, dict) else hit.model_dump() for hit in list(getattr(page, "data", None) or [])]
        items = hits[0].get("section_defs") if hits else None
    if not items:
        return None
    return {str(item.get("definition_id")): str(item.get("definition_qualified_name"))
            for item in items if isinstance(item, Mapping) and item.get("definition_id")}


def _matches_fields(value: MSection, model: type[MSection], data: Data | None) -> bool:
    """A plain local class (handed over, not generated) against data from a schema file: same name and fields.

    Same fields → accepted. Same name, other fields → ``SchemaMismatchError`` with the differences.
    """
    from ._schemas import _field_differences

    if origin_for(data, model) is not None or value.m_def.name != model.m_def.name:
        return False
    if stored_qualified(data, value) is None:
        return False
    problems = _field_differences(model, type(value))
    if problems:
        from ..exceptions import SchemaMismatchError

        raise SchemaMismatchError(model.m_def.name, [
            *problems, "your class differs from the schema this data was written with; generate the stored one: "
                       "nomad-api schema generate --entry <entry> --output module.py"])
    return True


# ── check_schema ───────────────────────────────────────────────────────────
def check_schema(data: Data, cls: type[MSection], source: Any = None) -> SchemaCheck:
    """Compare ``cls`` with a stored schema, field by field, without raising for differences.

    ``source`` is anything ``schema=`` accepts (an ID, an entry, a package, a reference, a
    qualified name, a class); omitted, it is the class's recorded origin, or, for a plugin
    class, the deployment's definition.
    """
    from ._schemas import _field_differences

    if not is_section_class(cls):
        raise TypeError("check_schema compares a section class; pass the class, such as check_schema(HisPy, ...).")
    if source is None:
        origin = origin_for(data, cls)
        if origin is not None:
            from ._packages import schema_package

            source = schema_package(data, cls).section(origin.name)
            label = f"{origin.path} in project {origin.upload_id}"
        else:
            check = compare_with_deployment(data, cls)
            if check is None:
                raise ValueError(f"{cls.__name__} has no recorded origin and is not a plugin class (or is an inner "
                                 f"section, which the deployment cannot look up by name): pass source=, such as a "
                                 f"definition ID, an entry, or project.schemas.packages[0]; for an inner section, "
                                 f"check the section it belongs to.")
            return check
    else:
        label = source if isinstance(source, str) else repr(source)
    if is_section_class(source):
        stored = source
    else:
        stored, package = stored_section(data, source)
        if package is not None:
            label = f"{package.path} in project {package.project.id}"
    if stored is cls:
        return compare_with_deployment(data, cls) or SchemaCheck.compared([], f"the deployment's {cls.m_def.qualified_name()}")
    problems = _field_differences(cls, stored)
    if not problems:
        from ._identity import definition_fingerprint, structure_differences

        if definition_fingerprint(cls) != definition_fingerprint(stored):
            problems = structure_differences(cls, stored)
    return SchemaCheck.compared(problems, str(label))


if TYPE_CHECKING:
    from nomad.metainfo import MSection

    from ._entry import Entry
    from ._namespaces import PluginScope
    from ._packages import SchemaPackage


SchemaInput: TypeAlias = Union[
    "type[MSection]",           # a class: nomad-lab's, a plugin's, yours, or from a generated/cached module
    "DataModelBinding[Any]",    # a generated binding
    "SchemaPackage",            # a stored schema file (client.data.schema_package(...))
    "Entry[Any]",               # the schema file's entry, or an entry that uses the schema
    "PluginScope",              # client.data.plugins.<name>: "a class of this plugin"
    Literal["embed"],           # writing only: put the class into the entry's own file
    str,                        # a definition ID, "entry_id:<schema entry>.<Name>", a reference, a class name
]


if TYPE_CHECKING:
    from ._entry import Entry

_DataT = TypeVar("_DataT", bound=MSection, covariant=True)


@dataclass(frozen=True, slots=True)
class DataModelBinding(Generic[_DataT]):
    """An explicitly injected native model for an entry's ``archive.data``.

    Generated schema modules can create a locally distinct Metainfo class for the
    same qualified definition as a project schema processed by NOMAD. A binding
    therefore records the qualified definition as its wire identity; passing a
    class directly to ``data_as_model`` keeps the stricter ``isinstance`` gate.
    """

    model: type[_DataT]
    _fingerprint: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.model, type) or not issubclass(self.model, MSection):
            raise TypeError("model must be a native NOMAD MSection class.")
        object.__setattr__(self, "_fingerprint", _definition_fingerprint(self.model))

    def bind(self, entry: Entry) -> _DataT:
        """Validate and return the entry's unchanged native ``data`` section."""
        return entry.data_as_model(self)

    @property
    def definition_name(self) -> str:
        """The qualified Metainfo identity expected from the deployment."""
        return self.model.m_def.qualified_name()

    def matches_definition(self, model: type[MSection]) -> bool:
        """Whether another native class has the same stable Metainfo shape."""
        return (
            model.m_def.qualified_name() == self.definition_name
            and _definition_fingerprint(model) == self._fingerprint
        )


def _definition_fingerprint(model: type[MSection]) -> str:
    definition = model.m_def
    quantities = {
        name: {
            "type": str(quantity.type),
            "unit": str(quantity.unit) if quantity.unit is not None else None,
            "shape": list(quantity.shape or []),
        }
        for name, quantity in definition.all_quantities.items()
    }
    subsections = {
        name: {
            "target": subsection.sub_section.qualified_name(),
            "repeats": subsection.repeats,
        }
        for name, subsection in definition.all_sub_sections.items()
    }
    bases = [base.qualified_name() for base in definition.base_sections]
    payload = json.dumps(
        {"bases": bases, "quantities": quantities, "subsections": subsections},
        sort_keys=True,
        separators=(",", ":"),
    )
    return sha256(payload.encode("utf-8")).hexdigest()






@dataclass(frozen=True)
class SchemaOrigin:
    """The schema file a generated class was made from, on one deployment."""

    name: str                           # the section's name in the file
    upload_id: str                      # the project holding the schema file
    path: str                           # the schema file in that project
    schema_entry_id: str | None = None  # NOMAD indexes the class as "entry_id:<this>.<name>"
    definition_id: str | None = None    # NOMAD's ID of the definition, when known (pins the version)
    endpoint: str | None = None         # the deployment's API URL

    @property
    def qualified_name(self) -> str | None:
        """The name NOMAD's search index uses for this class (``section_defs.definition_qualified_name``)."""
        return f"entry_id:{self.schema_entry_id}.{self.name}" if self.schema_entry_id else None


_ORIGINS: WeakKeyDictionary[type, SchemaOrigin] = WeakKeyDictionary()


def register_schema_origin(cls: type, **origin: Any) -> None:
    """Record where a generated class came from (called by generated modules)."""
    _ORIGINS[cls] = SchemaOrigin(**origin)


def origin_for(data: Any, cls: Any) -> SchemaOrigin | None:
    """The origin that applies on ``data``'s deployment.

    Classes stored with ``project.schemas.create`` are recorded per client; a generated
    module's origin applies only on the deployment it was generated from.
    """
    if data is not None:
        try:
            found = data._origins.get(cls)
        except (AttributeError, TypeError):
            found = None
        if found is not None:
            return found
    origin = origin_of(cls)
    if origin is None or data is None or not origin.endpoint:
        return origin
    return origin if origin.endpoint.rstrip("/") == data.endpoint.rstrip("/") else None


def origin_of(cls: Any) -> SchemaOrigin | None:
    """The recorded origin of a generated class, or None."""
    try:
        return _ORIGINS.get(cls)
    except TypeError:
        return None

__all__ = ["DataModelBinding", "SchemaCheck", "SchemaCheckStatus", "SchemaInput", "SchemaOrigin", "check_schema", "origin_for", "origin_of", "register_schema_origin"]
