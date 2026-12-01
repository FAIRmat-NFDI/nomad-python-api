"""Command-line entry point for explicit local schema stub generation."""

from __future__ import annotations

import argparse
import importlib

from nomad.metainfo import MSection

from . import generate_stubs


def _model(value: str) -> type[MSection]:
    module_name, separator, class_name = value.partition(":")
    if not separator or not module_name or not class_name:
        raise argparse.ArgumentTypeError("Use module.path:ClassName.")
    try:
        cls = getattr(importlib.import_module(module_name), class_name)
    except (ImportError, AttributeError) as error:
        raise argparse.ArgumentTypeError(f"Cannot import {value}.") from error
    if not isinstance(cls, type) or not issubclass(cls, MSection):
        raise argparse.ArgumentTypeError(f"{value} is not a native NOMAD MSection class.")
    return cls


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate IDE .pyi stubs from installed NOMAD schema classes.")
    parser.add_argument("models", nargs="+", type=_model, metavar="MODULE:CLASS")
    parser.add_argument("--output", required=True, help="Stub-root directory, for example .nomad-stubs")
    parser.add_argument("--no-related", action="store_true", help="Do not include related plugin subsections")
    parser.add_argument("--force", action="store_true", help="Replace existing generated module stubs")
    parser.add_argument("--max-models", type=int, default=256)
    options = parser.parse_args()
    for path in generate_stubs(
        options.models,
        options.output,
        include_related=not options.no_related,
        overwrite=options.force,
        max_models=options.max_models,
    ):
        print(path)


if __name__ == "__main__":
    main()
