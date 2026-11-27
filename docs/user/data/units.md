# Units and quantities

## Why units need care in NOMAD

Simulation codes report numbers in their own units: VASP uses electronvolts, other codes
use hartree or rydberg. NOMAD's parsers convert everything to **SI units** when they store
it, so data from different codes is directly comparable. The unit is kept in the
**schema** (for example `unit='joule'`), not in the data. A stored total energy is just a
number:

```json
"total": { "value": -1.7304e-18 }
```

There is no `"eV"` key in NOMAD's data. The SDK attaches the schema's unit to the number
and converts it when you ask, using [pint](https://pint.readthedocs.io), the unit library
NOMAD itself uses.

| Piece | Comes from |
| --- | --- |
| The number `-1.7304e-18` | NOMAD's data |
| "it is in joules" | NOMAD's schema |
| "1 eV = 1.602176634e-19 J" | The unit registry (pint) |

## Read a value in any unit

**Prerequisites:** none. This example works offline.

```python
--8<-- "tests/snippets/data/test_units.py:units_read"
```

**Expected output:**

```text
<Quantity -1.7304e-18 J>
-10.8
-0.3969
-1.7304e-18
```

A `Quantity` offers **unit attributes of its own dimension only**. An energy suggests
`eV`, `meV`, `hartree`, `J`, and similar names when you press Tab in Jupyter. A length
suggests `angstrom`, `nm`, or `bohr`.

| You want | Write |
| --- | --- |
| The value in a named unit | `energy.eV`, `length.angstrom`, `temperature.degC` |
| A compound or uncommon unit | `force.to(u.eV / u.angstrom)` |
| The stored SI number | `energy.magnitude` or `float(energy)` |
| The unit itself | `energy.unit` |

Units are objects (`u.eV`, `u.angstrom`), so editors can complete them and typos fail
early. A unit expression string such as `"eV / angstrom"` is also accepted where a unit is
expected.

## Compare and convert

```python
--8<-- "tests/snippets/data/test_units.py:units_compare"
```

**Expected output:**

```text
True
[[0.0, 2.715, 2.715]]
449.85
True
```

- Comparisons accept any compatible unit: `energy < -10 * u.eV` converts before comparing.
- Lists and nested lists convert element by element, so you get the same nesting back.
- Offset units such as `degC` convert correctly.
- Comparing with a plain number raises `TypeError`. Write `-10 * u.eV` rather than `-10`,
  so an energy is never compared to a number of unknown unit.

## Errors explain the dimension

```python
--8<-- "tests/snippets/data/test_units.py:units_errors"
```

The message names the unit and its physical dimension, for example
`J cannot be expressed in angstrom; it measures [mass] * [length] ** 2 / [time] ** 2.`
An unknown unit name suggests close matches: `u.eVv` asks "Did you mean eV?".
