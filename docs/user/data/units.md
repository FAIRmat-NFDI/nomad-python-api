# Units

Archive quantities use NOMAD's native Pint registry. Import the same registry through
the SDK convenience module:

```python
--8<-- "tests/snippets/data/test_units.py:units_read"
```

Use `.to(unit).magnitude` for an explicit numeric conversion. Unit attributes on a
quantity, such as `energy.eV`, are not part of Pint's API.

```python
--8<-- "tests/snippets/data/test_units.py:units_compare"
```

| Need | Expression |
| --- | --- |
| Unit object | `u.eV`, `u.angstrom`, `u.kelvin` |
| Quantity | `12.5 * u.milligram` or `u.Quantity(12.5, "mg")` |
| Convert | `value.to(u.eV)` |
| Plain number | `value.to(u.eV).magnitude` |
| Original unit | `value.units` |
| Dimensionality | `value.dimensionality` |

Incompatible conversions raise Pint's typed error:

```python
--8<-- "tests/snippets/data/test_units.py:units_errors"
```

Using NOMAD's registry is important: quantities from different Pint registries cannot
be compared or combined safely.
