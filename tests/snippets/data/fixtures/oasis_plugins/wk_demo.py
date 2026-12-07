"""Reading an entry whose archive has the WKlogic section (run by the tests in a subprocess).

Expects ``client`` to be a NomadClient connected to the Oasis.
"""

# --8<-- [start:wk_read]
import wk_lab.schema  # noqa: F401  importing the plugin adds the WKlogic section
from wk_lab.schema import WKlogic

from nomad_python_api.data import A, Entry, show_path

entry = Entry("E_wk", client=client)  # noqa: F821  (the Oasis client)
logic = entry.section("WKlogic", schema=WKlogic)     # checked: it must be a WKlogic
print(logic.title)
print(entry.WKlogic.methods[0].formula)              # the same section, generically

chain = entry.WKlogic.chains[0]
print(chain.target.formula, chain.weight)            # the reference resolves, also across entries
print(A.WKlogic.chains.weight.required)
# --8<-- [end:wk_read]

# --8<-- [start:wk_show_path]
show_path(chain, resolve=True)
# --8<-- [end:wk_show_path]
