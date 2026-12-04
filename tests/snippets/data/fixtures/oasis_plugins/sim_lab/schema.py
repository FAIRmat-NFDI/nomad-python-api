"""sim_lab/schema.py: an Oasis lab's simulation models, extending Central's runschema plugin.

Subclasses fill NOMAD's existing places: a ``Run2`` is stored in ``run`` and a
``Calc2`` in ``run.calculation``; code that works with ``Run``/``Calculation`` finds them.
Needs ``nomad-python-api[data]`` (or ``nomad-schema-plugin-run``).
"""

from nomad.metainfo import MSection, Quantity, SchemaPackage, SubSection
from runschema.calculation import Calculation
from runschema.run import Run

m_package = SchemaPackage()


class Convergence(MSection):
    """A lab-specific convergence record."""

    threshold = Quantity(type=float, unit="eV")
    reached = Quantity(type=bool)


class Calc2(Calculation):
    """NOMAD's Calculation plus the lab's tag."""

    lab_tag = Quantity(type=str)


class Run2(Run):
    """NOMAD's Run plus the lab's convergence records."""

    convergence = SubSection(sub_section=Convergence, repeats=True)


m_package.__init_metainfo__()
