"""``SchemaInput``: everything ``schema=`` accepts, as one type for editors and type checkers.

A class (or a ``DataModelBinding``) gives a typed result, ``Entry[YourClass]``; every other form
names a schema without a Python class and gives ``Entry[Any]``. ``"embed"`` is listed on its own
so editors suggest it, and a type checker catches a typo only where a class is expected.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal, TypeAlias, Union

if TYPE_CHECKING:
    from nomad.metainfo import MSection

    from ._bindings import DataModelBinding
    from ._entry import Entry
    from ._namespaces import PluginScope
    from ._packages import SchemaPackage

__all__ = ["SchemaInput"]

SchemaInput: TypeAlias = Union[
    "type[MSection]",           # a class: nomad-lab's, a plugin's, yours, or from a generated/cached module
    "DataModelBinding[Any]",    # a generated binding
    "SchemaPackage",            # a stored schema file (client.data.schema_package(...))
    "Entry[Any]",               # the schema file's entry, or an entry that uses the schema
    "PluginScope",              # client.data.plugins.<name>: "a class of this plugin"
    Literal["embed"],           # writing only: put the class into the entry's own file
    str,                        # a definition ID, "entry_id:<schema entry>.<Name>", a reference, a class name
]
