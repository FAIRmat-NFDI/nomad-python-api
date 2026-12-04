"""Build local, typed schema modules from trusted NOMAD schema sources."""

from __future__ import annotations

import importlib
import json
import pprint
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from nomad.metainfo import MSection, Package


def _registered_classes() -> set[type[MSection]]:
    from .data._metainfo import _initialize_once

    _initialize_once()
    return {
        definition.section_cls
        for package in Package.registry.values()
        for definition in package.section_definitions
        if isinstance(definition.section_cls, type)
        and issubclass(definition.section_cls, MSection)
    }


def _import_plugin(name: str) -> list[type[MSection]]:
    if not isinstance(name, str) or not name:
        raise ValueError("plugin names must be non-empty import paths.")
    before = _registered_classes()
    module = importlib.import_module(name)
    after = _registered_classes()
    exported = {
        value
        for value in vars(module).values()
        if isinstance(value, type)
        and issubclass(value, MSection)
        and getattr(value, "m_def", None) is not None
        and value.__module__ == module.__name__
    }
    prefix = name + "."
    owned = {cls for cls in after if cls.__module__ == name or cls.__module__.startswith(prefix)}
    return sorted((after - before) | exported | owned, key=_qualified)


def _import_plugin_path(path: str | Path) -> tuple[list[type[MSection]], Path]:
    source = Path(path).resolve()
    if source.is_dir():
        module_name, root = source.name, source.parent
        if not (source / "__init__.py").is_file():
            raise ValueError(f"Local plugin directory must contain __init__.py: {source}")
    elif source.is_file() and source.suffix == ".py":
        module_name, root = source.stem, source.parent
    else:
        raise ValueError(f"Local plugin path must be a Python file or package directory: {source}")
    if not module_name.isidentifier():
        raise ValueError(f"Local plugin name is not importable: {module_name!r}.")
    loaded = sys.modules.get(module_name)
    loaded_name = getattr(loaded, "__file__", None)
    loaded_file = Path(loaded_name).resolve() if isinstance(loaded_name, str) else None
    expected = (source / "__init__.py").resolve() if source.is_dir() else source
    if loaded_file is not None and loaded_file != expected:
        raise ValueError(
            f"Local plugin name {module_name!r} is already imported from another path: {loaded_file}"
        )
    sys.path.insert(0, str(root))
    try:
        return _import_plugin(module_name), root
    finally:
        sys.path.remove(str(root))


def _load_document(path: str | Path) -> dict[str, Any]:
    source = Path(path).resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    text = source.read_text(encoding="utf-8")
    if source.suffix.lower() == ".json":
        value = json.loads(text)
    elif source.suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml
        except ImportError as error:  # pragma: no cover - supplied by the data extra
            raise ValueError("YAML schema files require nomad-python-api[data].") from error
        value = yaml.safe_load(text)
    else:
        raise ValueError(f"Schema files must be JSON or YAML: {source}")
    if not isinstance(value, dict):
        raise ValueError(f"Schema file must contain a mapping: {source}")
    definitions = value.get("definitions", value)
    if not isinstance(definitions, dict) or not isinstance(definitions.get("section_definitions"), list):
        raise ValueError(f"Schema file has no definitions.section_definitions list: {source}")
    return definitions


def _qualified(cls: type[MSection]) -> str:
    return cls.m_def.qualified_name()


def _check_conflicts(classes: Iterable[type[MSection]]) -> list[type[MSection]]:
    by_definition: dict[str, type[MSection]] = {}
    for cls in classes:
        qualified = _qualified(cls)
        previous = by_definition.get(qualified)
        if previous is not None and previous is not cls:
            raise ValueError(f"Two local models claim the same m_def {qualified!r}.")
        by_definition[qualified] = cls
    return sorted(set(by_definition.values()), key=_qualified)


def _source(
    imported: list[type[MSection]], documents: list[dict[str, Any]], plugin_roots: list[Path],
    *, root_model: str | None, binding_name: str | None, origins: dict[str, dict[str, Any]] | None = None,
) -> str:
    lines = [
        '"""Generated from trusted local NOMAD schemas; do not edit."""',
        "",
        "from importlib import import_module as _import_module",
        "from nomad_python_api.data._metainfo import _initialize_once as _initialize, section_class as _section_class",
        "",
        "_initialize()",
    ]
    if plugin_roots:
        lines.extend([
            "import sys as _sys",
            f"_LOCAL_PLUGIN_ROOTS = {[str(path) for path in plugin_roots]!r}",
            "for _root in reversed(_LOCAL_PLUGIN_ROOTS):",
            "    if _root not in _sys.path:",
            "        _sys.path.insert(0, _root)",
        ])
    custom_names = [str(item["name"]) for document in documents for item in document["section_definitions"]]
    counts = {name: sum(cls.__name__ == name for cls in imported) + custom_names.count(name)
              for name in {*(cls.__name__ for cls in imported), *custom_names}}
    aliases: list[tuple[type[MSection], str]] = []
    for index, cls in enumerate(imported):
        alias = cls.__name__ if counts[cls.__name__] == 1 else f"_Model_{index}"
        if _is_importable(cls):
            lines.append(f"{alias} = getattr(_import_module({cls.__module__!r}), {cls.__name__!r})")
        else:
            lines.append(f"_import_module({cls.__module__!r})")
            lines.append(f"{alias} = _section_class({_qualified(cls)!r})")
        lines.append(f"assert {alias} is not None")
        aliases.append((cls, alias))
    lines.extend(["", "MODELS = {"])
    lines.extend(f"    {_qualified(cls)!r}: {alias}," for cls, alias in aliases)
    lines.append("}")
    if plugin_roots:
        lines.extend([
            "for _root in _LOCAL_PLUGIN_ROOTS:",
            "    if _root in _sys.path:",
            "        _sys.path.remove(_root)",
            "del _root, _sys",
        ])
    if documents:
        lines.extend([
            "",
            "from nomad.metainfo import Package as _Package",
            "from nomad_python_api.data._metainfo import resolve_definition_proxies as _resolve",
            "",
        ])
        lines.append(f"_DOCUMENTS = {pprint.pformat(documents, sort_dicts=False, width=100)}")
        lines.extend([
            "_PACKAGES = []",
            "for _document in _DOCUMENTS:",
            "    _package = _resolve(_Package.m_from_dict(_document))  # its classes refer to each other",
            "    _package.init_metainfo()",
            "    _PACKAGES.append(_package)",
            "    for _definition in _package.section_definitions:",
            "        MODELS[_definition.qualified_name()] = _definition.section_cls",
            f"        if _definition.name in {sorted(name for name, count in counts.items() if count == 1)!r}:",
            "            globals()[_definition.name] = _definition.section_cls",
            "del _document, _package, _definition, _Package, _resolve",
        ])
    if origins:
        lines.extend([
            "",
            "# Where each class came from: lets schema=<Class> find the stored schema without IDs.",
            "from nomad_python_api.data import register_schema_origin as _register_origin",
            f"_ORIGINS = {pprint.pformat(origins, sort_dicts=True, width=100)}",
            "for _package in _PACKAGES:",
            "    for _definition in _package.section_definitions:",
            "        if _definition.name in _ORIGINS:",
            "            _register_origin(_definition.section_cls, **_ORIGINS[_definition.name])",
            "del _register_origin, _package, _definition",
        ])
    names = sorted(name for name, count in counts.items() if count == 1)
    exports = ["MODELS", *names]
    if root_model is not None:
        assert binding_name is not None
        data_binding = f"{binding_name}_Data"
        lines.extend([
            "",
            "from nomad_python_api.data import DataModelBinding as _DataModelBinding",
            f"_ROOT_NAME = {root_model!r}",
            "_ROOT_MATCHES = [",
            "    _model for _qualified, _model in MODELS.items()",
            "    if _qualified == _ROOT_NAME or _model.__name__ == _ROOT_NAME",
            "]",
            "if len(_ROOT_MATCHES) != 1:",
            "    raise ValueError(f'Root model {_ROOT_NAME!r} matched {len(_ROOT_MATCHES)} local models.')",
            f"{data_binding} = _DataModelBinding(_ROOT_MATCHES[0])",
            "del _DataModelBinding, _ROOT_MATCHES, _ROOT_NAME",
        ])
        exports.append(data_binding)
    lines.extend(["", "del _import_module, _initialize, _section_class", f"__all__ = {exports!r}", ""])
    return "\n".join(lines)


def _stub_source(
    imported: list[type[MSection]], documents: list[dict[str, Any]],
    *, root_model: str | None, binding_name: str | None,
) -> str:
    lines = ['"""Generated IDE declarations for the local schema bundle."""']
    custom_names = [str(item["name"]) for document in documents for item in document["section_definitions"]]
    counts = {name: sum(cls.__name__ == name for cls in imported) + custom_names.count(name)
              for name in {*(cls.__name__ for cls in imported), *custom_names}}
    lines.extend(
        f"from {cls.__module__} import {cls.__name__} as {cls.__name__}  # type: ignore[import-untyped]"
        for cls in imported if counts[cls.__name__] == 1 and _is_importable(cls)
    )
    lines.extend([
        "from typing import Any",
        "from nomad.metainfo import MSection  # type: ignore[import-untyped]",
        "MODELS: dict[str, type]",
    ])
    for cls in imported:
        if counts[cls.__name__] == 1 and not _is_importable(cls):
            lines.extend(["", f"class {cls.__name__}(MSection):  # type: ignore[misc]", "    ..."])
    if documents:
        lines.extend([
            "", "from typing import Sequence",
            "from nomad_python_api.data import ReferenceTo",
        ])
    for document in documents:
        for definition in document["section_definitions"]:
            if counts[str(definition["name"])] != 1:
                continue
            lines.extend(["", f"class {definition['name']}(MSection):  # type: ignore[misc]"])
            fields: list[tuple[str, str]] = []
            quantities = definition.get("quantities", {})
            quantity_items = quantities.items() if isinstance(quantities, dict) else (
                (item.get("name"), item) for item in quantities
            )
            for name, quantity in quantity_items:
                if isinstance(name, str) and isinstance(quantity, dict):
                    reference_type = _stub_reference_type(document, quantity.get("type"))
                    if reference_type is not None:
                        value_type = f"ReferenceTo[{reference_type}]"
                    else:
                        value_type = "Any" if quantity.get("unit") else _stub_value_type(quantity.get("type"))
                    fields.append((name, value_type))
            subsections = definition.get("sub_sections", {})
            subsection_items = subsections.items() if isinstance(subsections, dict) else (
                (item.get("name"), item) for item in subsections
            )
            for name, subsection in subsection_items:
                if isinstance(name, str) and isinstance(subsection, dict):
                    child = _stub_reference_type(document, subsection.get("section")) or "MSection"
                    value_type = f"Sequence[{child}]" if subsection.get("repeats") else child
                    fields.append((name, value_type))
            if fields:
                lines.extend(f"    {name}: {value_type} | None" for name, value_type in fields)
            else:
                lines.append("    ...")
    if root_model is not None:
        assert binding_name is not None
        root_name = root_model.rsplit(".", 1)[-1]
        lines.extend([
            "",
            "from nomad_python_api.data import DataModelBinding",
            "",
            f"{binding_name}_Data: DataModelBinding[{root_name}]",
        ])
    return "\n".join(lines).rstrip() + "\n"


def _stub_value_type(value: Any) -> str:
    if not isinstance(value, str):
        return "Any"
    if value in {"str", "string"}:
        return "str"
    if value in {"int", "integer"}:
        return "int"
    if value in {"float", "bool", "boolean"}:
        return "float" if value == "float" else "bool"
    return "Any"


def _stub_reference_type(document: dict[str, Any], value: Any) -> str | None:
    """Resolve a local Metainfo section reference to its declared Python name."""
    if not isinstance(value, str) or "section_definitions/" not in value:
        return None
    part = value.rstrip("/").rsplit("/", 1)[-1]
    definitions = document["section_definitions"]
    if part.isdecimal():
        index = int(part)
        if index < len(definitions) and isinstance(definitions[index], dict):
            name = definitions[index].get("name")
            return name if isinstance(name, str) and name.isidentifier() else None
    return part if part.isidentifier() else None


def _is_importable(cls: type[MSection]) -> bool:
    try:
        return getattr(importlib.import_module(cls.__module__), cls.__name__, None) is cls
    except ImportError:
        return False


_ARCHIVE_ROOTED = "#/definitions/section_definitions/"


def _package_rooted(value: Any) -> Any:
    """A schema file's definitions with references into the archive made references into the package.

    A module rebuilds the file's ``definitions`` as a package of its own, so
    ``#/definitions/section_definitions/<n>`` (how NOMAD writes and serves them) becomes
    ``/section_definitions/<n>``; references to other files are kept.
    """
    if isinstance(value, dict):
        return {key: _package_rooted(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_package_rooted(item) for item in value]
    if isinstance(value, str) and value.startswith(_ARCHIVE_ROOTED):
        return "/section_definitions/" + value[len(_ARCHIVE_ROOTED):]
    return value


def _plain(document: dict[str, Any]) -> dict[str, Any]:
    """Definitions as plain JSON values, so they can be written into a module as Python literals.

    Definitions read from an archive may hold objects such as annotation enums
    (``TabularMode.row``); they are written as their values, as NOMAD stores them.
    """
    import enum

    def value(item: Any) -> Any:
        if isinstance(item, enum.Enum):
            return item.value
        if hasattr(item, "m_to_dict"):
            return item.m_to_dict()
        if hasattr(item, "isoformat"):
            return item.isoformat()
        return str(item)

    return json.loads(json.dumps(document, default=value))


def schema_cache_dir() -> Path:
    """The per-user folder for generated schema modules (``nomad_schemas.<name>``)."""
    import os
    import sys

    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "nomad-python-api"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Caches" / "nomad-python-api"
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "nomad-python-api"
    return base / "schemas"


def schema_cache_pth() -> Path:
    """The ``nomad_schemas.pth`` file that ``enable_schema_cache(permanent=True)`` writes (this environment)."""
    import sysconfig

    return Path(sysconfig.get_paths()["purelib"]) / "nomad_schemas.pth"


def schema_cache_is_permanent() -> bool:
    """Whether every new Python process of this environment already imports from the schema cache."""
    pth = schema_cache_pth()
    try:
        return pth.read_text(encoding="utf-8").strip() == str(schema_cache_dir())
    except OSError:
        return False


def enable_schema_cache(*, permanent: bool = False) -> Path:
    """Make ``import nomad_schemas.<name>`` work: now, and with ``permanent=True`` in every new process.

    ``permanent=True`` writes ``nomad_schemas.pth`` into the active environment's site-packages
    (Python's standard way to add an import folder); returns the folder that is importable.
    """
    import sys

    folder = schema_cache_dir()
    folder.mkdir(parents=True, exist_ok=True)
    if str(folder) not in sys.path:
        sys.path.append(str(folder))
    if permanent:
        pth = schema_cache_pth()
        if not schema_cache_is_permanent():
            pth.write_text(f"{folder}\n", encoding="utf-8")
    return folder


def generate_schema_bundle(
    output: str | Path,
    *,
    plugins: Iterable[str] = (),
    plugin_paths: Iterable[str | Path] = (),
    schema_files: Iterable[str | Path] = (),
    schema_documents: Iterable[dict[str, Any]] = (),
    origins: dict[str, dict[str, Any]] | None = None,
    include_registered: bool = False,
    stubs: bool = False,
    overwrite: bool = False,
    max_models: int = 4096,
    root_model: str | None = None,
    binding_name: str | None = None,
) -> tuple[Path, ...]:
    """Generate one importable schema module from explicit trusted sources.

    ``schema_documents`` are definitions already in memory (for example read from a
    deployment by ``SchemaPackage.to_module()``); ``origins`` records, per section name,
    where it came from (see ``nomad_python_api.data.register_schema_origin``).
    """
    if type(max_models) is not int or max_models < 1:
        raise ValueError("max_models must be a positive integer.")
    imported: list[type[MSection]] = list(_registered_classes()) if include_registered else []
    plugin_roots: list[Path] = []
    for plugin in plugins:
        imported.extend(_import_plugin(plugin))
    for path in plugin_paths:
        classes, root = _import_plugin_path(path)
        imported.extend(classes)
        plugin_roots.append(root)
    documents: list[dict[str, Any]] = []
    for path in schema_files:
        document = _load_document(path)
        documents.append(document)
    for document in schema_documents:
        definitions = document.get("definitions", document) if isinstance(document, dict) else None
        if not isinstance(definitions, dict) or not isinstance(definitions.get("section_definitions"), list):
            raise ValueError("A schema document needs definitions.section_definitions.")
        documents.append(_package_rooted(_plain(definitions)))
    imported = _check_conflicts(imported)
    custom_names: list[str] = []
    for document in documents:
        for definition in document["section_definitions"]:
            name = definition.get("name") if isinstance(definition, dict) else None
            if not isinstance(name, str) or not name.isidentifier():
                raise ValueError(f"Schema section name is not a valid Python identifier: {name!r}.")
            custom_names.append(name)
    model_count = len(imported) + len(custom_names)
    if not model_count:
        raise ValueError("No schema models were found in the selected local sources.")
    if model_count > max_models:
        raise ValueError(f"Selected model count exceeds max_models={max_models}.")
    if root_model is not None:
        if not isinstance(root_model, str) or not root_model:
            raise ValueError("root_model must be a non-empty qualified or unique model name.")
        binding_name = binding_name or "Generated"
        if not isinstance(binding_name, str) or not binding_name.isidentifier():
            raise ValueError("binding_name must be a valid Python identifier.")
    elif binding_name is not None:
        raise ValueError("binding_name requires root_model.")

    target = Path(output)
    if target.suffix != ".py":
        raise ValueError("output must be a .py file.")
    targets = [target, target.with_suffix(".pyi")] if stubs else [target]
    if not overwrite:
        existing = next((path for path in targets if path.exists()), None)
        if existing is not None:
            raise FileExistsError(f"Refusing to overwrite generated schema file: {existing}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        _source(
            imported, documents, plugin_roots,
            root_model=root_model, binding_name=binding_name, origins=origins,
        ),
        encoding="utf-8",
    )
    if stubs:
        targets[1].write_text(
            _stub_source(
                imported, documents,
                root_model=root_model, binding_name=binding_name,
            ),
            encoding="utf-8",
        )
    return tuple(targets)


def generate_full_schema_local(
    output: str | Path,
    *,
    schema_files: Iterable[str | Path] = (),
    stubs: bool = False,
    overwrite: bool = False,
    max_models: int = 4096,
    root_model: str | None = None,
    binding_name: str | None = None,
) -> tuple[Path, ...]:
    """Generate a bundle for every native schema already registered locally."""
    return generate_schema_bundle(
        output,
        schema_files=schema_files,
        include_registered=True,
        stubs=stubs,
        overwrite=overwrite,
        max_models=max_models,
        root_model=root_model,
        binding_name=binding_name,
    )


__all__ = ["generate_full_schema_local", "generate_schema_bundle"]
