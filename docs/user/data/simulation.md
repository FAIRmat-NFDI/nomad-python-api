# Simulation data

Simulation archives follow NOMAD's simulation schema: `run` holds what the code did,
`workflow2` what kind of calculation it was, and `results` NOMAD's code-independent
summary. This page reads the common values from two VASP entries of the examples:

| Entry | Project | What it is |
| --- | --- | --- |
| `E_relax` | `UP1` | Geometry optimisation of bulk silicon (2 ionic steps) |
| `E_dos` | `UPW` | Static calculation of the density of states on the relaxed cell |

```mermaid
flowchart LR
    run["run[0]"] --> program["program<br/>name, version"]
    run --> method["method[]<br/>dft.xc_functional"]
    run --> system["system[]<br/>atoms: labels, positions, lattice_vectors"]
    run --> calculation["calculation[]<br/>energy, forces, band_gap, dos_electronic"]
    calculation -- "system_ref" --> system
    calculation -- "method_ref" --> method
```

See [Navigate archive data](archive-objects.md) for how attributes, lists, units, and
references work.

## Before you start { #setup }

```python
--8<-- "tests/snippets/data/test_simulation.py:sim_setup"
```

=== "relax/INCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/INCAR"
    ```

=== "relax/POSCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/POSCAR"
    ```

=== "dos/INCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_workflow/dos/INCAR"
    ```

=== "relax/vasprun.xml (shortened)"

    ```xml
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/vasprun.xml"
    ```

## Program and method { #method }

```python
--8<-- "tests/snippets/data/test_simulation.py:sim_program"
```

The example prints `VASP 6.4.2` and `['GGA_X_PBE'] ['GGA_C_PBE']`: PBE exchange and
correlation.

## Structures { #structures }

`run[0].system` holds every structure of the run; for a relaxation, the last one is
the relaxed structure.

=== "Atoms of the final structure"

    ```python
    --8<-- "tests/snippets/data/test_simulation.py:sim_structure"
    ```

    Prints:

    ```text
    Si [0.0, 0.0, 0.0]
    Si [1.3575, 1.3575, 1.3575]
    a1 = [0.0, 2.715, 2.715] Å
    ```

=== "Before and after"

    ```python
    --8<-- "tests/snippets/data/test_simulation.py:sim_structure_compare"
    ```

    Prints `lattice component: 2.734 Å → 2.715 Å (-0.7%)`.

## Download the structure { #structure-file }

NOMAD builds structure files from a system in `run.system` or
`results.material.topology` (`systems:read`); lengths are in ångström.

=== "CIF"

    ```python
    --8<-- "tests/snippets/data/test_simulation.py:sim_structure_file"
    ```

    Prints `['data_Si2', '_cell_length_a       3.83959', '_cell_length_b       3.83959',
    '_cell_length_c       3.83959']`: the first lines of the relaxed structure's CIF.

=== "XYZ, wrapped, to a file"

    ```python
    --8<-- "tests/snippets/data/test_simulation.py:sim_structure_file_xyz"
    ```

    Prints:

    ```text
    si_relaxed.xyz
    2
    Lattice="0.000000 2.715000 2.715000 2.715000 0.000000 2.715000 2.715000 2.715000 0.000000" Properties=species:S:1:pos:R:3 pbc="T T T"
    Si 0.00000000 0.00000000 0.00000000
    Si 1.35750000 1.35750000 1.35750000
    ```

=== "Every step"

    ```python
    --8<-- "tests/snippets/data/test_simulation.py:sim_structure_file_all"
    ```

    Prints the PDB `CRYST1` line of both steps: `3.866` Å, then `3.840` Å after the
    relaxation.

=== "Operation"

    ```python
    --8<-- "tests/snippets/data/test_simulation.py:sim_structure_file_operation"
    ```

    Prints `2 atoms`: `client.entries.get_system()` takes the entry and the system's path
    (text or an `A` path); `download_system(..., destination=)` writes a file.

| `StructureFormat` | Unit cell | Periodic boundaries | Note |
| --- | --- | --- | --- |
| `CIF` | Cell lengths and angles | — | Fractional coordinates |
| `XYZ` | Full lattice vectors | Yes | Extended XYZ: cell and `pbc` in the comment line |
| `PDB` | Cell lengths and angles | — | Systems without a cell get a dummy `CRYST1` record |

`WrapMode.ORIGINAL` keeps positions as stored, `WRAP` moves atoms into the cell, and
`UNWRAP` keeps a structure whole across cell boundaries. Only systems have
`download()`; on other sections the name does not exist:

```python
--8<-- "tests/snippets/data/test_simulation.py:sim_structure_file_only_systems"
```

Prints `Calculation section /run/0/calculation/1 has no 'download'.`

## Energies and forces per step { #steps }

```python
--8<-- "tests/snippets/data/test_simulation.py:sim_energies"
```

The example prints:

```text
/run/0/calculation/0   E = -10.7916 eV   max |F| = 0.0500 eV/Å   SCF steps = 18
/run/0/calculation/1   E = -10.8003 eV   max |F| = 0.0010 eV/Å   SCF steps = 7
```

Forces are stored in newton; `.to(u.eV / u.angstrom)` converts the whole array.

## Convergence of the optimisation { #convergence }

```python
--8<-- "tests/snippets/data/test_simulation.py:sim_convergence"
```

The example prints `simulationworkflowschema.GeometryOptimization`,
`converged: True | steps: 2`, and
`force tolerance: 0.010 eV/Å | energy change: -8.74 meV`. The tolerance matches
`EDIFFG = -0.01` in the `INCAR`.

## Band gap and Fermi energy { #band-gap }

=== "From the calculation"

    ```python
    --8<-- "tests/snippets/data/test_simulation.py:sim_band_gap"
    ```

    Prints `band gap: 0.60 eV (indirect)` and `Fermi energy: 5.62 eV`.

=== "From NOMAD's summary"

    ```python
    --8<-- "tests/snippets/data/test_simulation.py:sim_band_gap_results"
    ```

    Prints `band gap: 0.60 eV (indirect)`. `results` has the same names for every
    code, which makes it the place to compare entries from different programs.

## Density of states { #dos }

```python
--8<-- "tests/snippets/data/test_simulation.py:sim_dos"
```

The example prints the five points of the shortened DOS, from
`4.993 eV  0.176 states/eV` to `6.242 eV  0.144 states/eV`; the zeros lie in the gap.
Densities are stored per joule; `.to(1 / u.eV)` gives states per eV.

## Compare two calculations { #compare }

```python
--8<-- "tests/snippets/data/test_simulation.py:sim_same_structure"
```

The example prints `DOS used the relaxed cell: True`. The two entries are in different
projects; each object knows its own entry. [Workflows](workflows.md) shows how NOMAD
records such links explicitly.

## The same value for many entries { #many }

Search with `client.entries`, then continue with objects:

```python
--8<-- "tests/snippets/data/test_simulation.py:sim_many"
```

The example prints:

```text
E_relax  GeometryOptimization   -10.8003 eV
E_dos    SinglePoint            -10.8012 eV
```

Each entry reads its `run` and `results` sections on first use. For many entries of
one project, `project.entries.prefetch("run", "results")` reads them page by page; see
[How data is loaded](archive-objects.md#loading).

## Where to find common values { #paths }

| Value | Path |
| --- | --- |
| Program and version | `run[0].program.name`, `.version` |
| Exchange-correlation functional | `run[0].method[0].dft.xc_functional.exchange[0].name` |
| Atom labels and positions | `run[0].system[i].atoms.labels`, `.positions` |
| Cell | `run[0].system[i].atoms.lattice_vectors` |
| Total energy of a step | `run[0].calculation[i].energy.total.value` |
| Forces of a step | `run[0].calculation[i].forces.total.value` |
| Structure of a step | `run[0].calculation[i].system_ref.resolve()` |
| Band gap | `run[0].calculation[i].band_gap[0].value`, or `results.properties.electronic.band_gap[0].value` |
| Fermi energy | `run[0].calculation[i].energy.fermi` |
| DOS | `run[0].calculation[i].dos_electronic[0].energies`, `.total[0].value` |
| Kind of calculation | `workflow2.m_def`, or `results.method.workflow_name` |
| Converged | `workflow2.results.is_converged_geometry` |

Not every parser fills every quantity; [missing names](archive-objects.md#explore)
raise an `AttributeError` that lists what is there.
