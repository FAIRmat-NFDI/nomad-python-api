"""wk_lab/schema.py: an Oasis lab's own concepts, built only from NOMAD's metamodel.

No NOMAD concept is inherited: ``Chain`` and ``Mths`` are new ideas. The plugin adds a
top-level archive section ``WKlogic`` next to ``data`` and ``workflow2`` when it is
imported, on the Oasis and on your machine alike.
"""

from nomad.datamodel import EntryArchive
from nomad.metainfo import MSection, Quantity, Reference, SchemaPackage, Section, SectionProxy, SubSection

m_package = SchemaPackage()


class Mths(MSection):
    """A method of the lab's logic."""

    formula = Quantity(type=str)
    parameters = Quantity(type=float, shape=["*"])


class Chain(MSection):
    """A link to a method, in this entry or another one (a core Reference)."""

    target = Quantity(type=Reference(SectionProxy("Mths")))
    weight = Quantity(type=float)


class WKlogic(MSection):
    """The lab's logic: methods and the chains between them."""

    title = Quantity(type=str)
    methods = SubSection(sub_section=Mths, repeats=True)
    chains = SubSection(sub_section=Chain, repeats=True)


m_package.__init_metainfo__()

# The archive root gets a new top-level section, as nomad-lab itself does for ``run``.
if "WKlogic" not in EntryArchive.m_def.all_sub_sections:
    EntryArchive.m_def.m_add_sub_section(Section.sub_sections,
                                         SubSection(name="WKlogic", sub_section=WKlogic.m_def))
