# Getting started with data

This page walks through one complete script: put a VASP relaxation into NOMAD, look
at the files, read results from the archive, add a comment, and publish. Each step uses
the data objects (`Project`, `Entry`, …); the following pages explain each step in depth.

You need a token from your deployment in `NOMAD_PAT`
([Create and use PATs](../identity/pats.md)) and the four VASP files below in a folder
called `relax`.

=== "relax/INCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/INCAR"
    ```

=== "relax/KPOINTS"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/KPOINTS"
    ```

=== "relax/POSCAR"

    ```text
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/POSCAR"
    ```

=== "relax/vasprun.xml (shortened)"

    ```xml
    --8<-- "tests/snippets/data/fixtures/si_vasp/relax/vasprun.xml"
    ```

## 1. Connect { #connect }

```python
--8<-- "tests/snippets/data/test_getting_started.py:gs_connect"
```

## 2. Create a project from the files { #create }

```python
--8<-- "tests/snippets/data/test_getting_started.py:gs_create"
```

Prints `<Project 'Si PBE relaxation' UP2 · 1 entries · SUCCESS · unpublished>`. The
call waits while NOMAD processes the files: the VASP parser recognises `vasprun.xml`
and creates one entry. → [Projects](upload.md)

## 3. Look at the files { #files }

```python
--8<-- "tests/snippets/data/test_getting_started.py:gs_files"
```

Prints `INCAR 153 B`, `KPOINTS 48 B`, `POSCAR 135 B`, and `vasprun.xml 514 B`.
→ [Raw files](raw-files.md)

## 4. Get the entry { #entry }

```python
--8<-- "tests/snippets/data/test_getting_started.py:gs_entries"
```

Prints `<Entry E_UP2 vasprun.xml> | GeometryOptimization`. NOMAD recognised the run
as a geometry optimisation. → [Entries and metadata](entries.md)

## 5. Read results from the archive { #values }

```python
--8<-- "tests/snippets/data/test_getting_started.py:gs_values"
```

Prints:

```text
E = -10.8003 eV
relaxed a1 = [0.0, 2.715, 2.715] Å
converged: True
```

The path is the one shown in NOMAD's archive browser; energies and lengths come back
with units. → [Navigate archive data](archive-objects.md),
[Simulation data](simulation.md)

## 6. Describe the data { #edit }

```python
--8<-- "tests/snippets/data/test_getting_started.py:gs_edit"
```

Prints `Si PBE relaxation (520 eV) | PBE reference for the Si wafer study`.
→ [Edit entry metadata](objects.md#edit-metadata)

## 7. Keep a reference { #reference }

```python
--8<-- "tests/snippets/data/test_getting_started.py:gs_reference"
```

Prints `nomad:/uploads/UP2/archive/E_UP2#/run/0/calculation/1`. Save it in your notes
or pass it to the next job; `Data(client=client).resolve()` turns it back into the section.
→ [References](objects.md#references)

## 8. Publish { #publish }

```python
--8<-- "tests/snippets/data/test_getting_started.py:gs_publish"
```

Prints `<Project 'Si PBE relaxation (520 eV)' UP2 · 1 entries · SUCCESS · published>`.
Publishing cannot be undone, so it needs `confirm=True`; the six-month embargo keeps the
data visible only to the project's members until it ends. → [Publish](upload.md#publish)

## Next steps

- [Explore data you know nothing about](explore.md): the reverse direction, from a
  label on a sample to everything NOMAD knows about it
- [How data objects work](objects.md): lazy loading, one object per ID, references,
  and every way to name a project or entry
- [Workflows](workflows.md) and [Custom schemas and ELN data](custom-schemas.md)
- [Datasets](datasets.md) to collect entries for a paper
