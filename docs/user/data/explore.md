# Explore data you know nothing about

You have a silicon wafer with the label `HU-hd-20261126-W-03`. You don't know which
project it was recorded in, which schema describes it, or what else exists about it.
This page starts from the label and finds everything else by following objects. Apart
from the label and a dataset name, no step needs a string: no field paths, no section
names, no IDs.

You need a token in `NOMAD_PAT` ([Create and use PATs](../identity/pats.md)):

```python
--8<-- "tests/snippets/data/test_explore.py:explore_setup"
```

The examples run against these files in project `UPL` ("Si wafer samples"). You don't
need them to follow along; they show what NOMAD has stored:

=== "sample_03.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/sample_03.archive.yaml"
    ```

=== "xrd_03.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/xrd_03.archive.yaml"
    ```

=== "schema.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/schema.archive.yaml"
    ```

What the steps find:

```mermaid
flowchart LR
    label(["label<br/>HU-hd-20261126-W-03"]) -. "1 · search" .-> sample["E_sample3 · UPL<br/>LabSample"]
    sample -- "5 · data.simulation" --> relax["E_relax · UP1<br/>run/0/system/1<br/>PBE structure"]
    xrd["E_xrd3 · UPL<br/>XRDScan"] -- "6 · data.sample" --> sample
    others["E_workflow, E_analysis, E_sample"] -- "6 · reference" --> relax
    sample -. "7 · same type" .- sibling["E_sample · UPL<br/>LabSample"]
```

## 1. Start from the label { #find }

NOMAD indexes every lab ID it finds in ELN data as `results.eln.lab_ids`. Search for it:

=== "Entries(...)"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_find"
    ```

    Prints `1`, then `<Entry E_sample3> <Project UPL>`: one entry, in project `UPL`.

=== "client.data.entries"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_find_chained"
    ```

    Prints `<Entry E_sample3> True`: the chained search returns the same object.

=== "REST JSON"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_find_rest_json"
    ```

    Prints `POST /entries/query` and the request body NOMAD receives.

→ [Search entries](search.md#conditions)

## 2. What is it? { #what }

`entry.data` is a typed section. Its class, definition, and names describe it:

=== "The section"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_what"
    ```

    Prints `<LabSample /data: sample_id, lab_id, mass, anneal_T, simulation>` and
    `['LabSample', 'EntryData', 'ArchiveSection']`. `LabSample` comes from the
    project's own schema, built on NOMAD's `EntryData`.

=== "Its definition"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_definition"
    ```

    Prints each quantity with its type, unit, and description:

    ```text
    sample_id  str       -
    lab_id     str       -         The ID on the sample's label.
    mass       float     milligram
    anneal_T   float     kelvin
    simulation reference -         The simulated structure this sample is compared with.
    ```

=== "Its names"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_keys"
    ```

    Prints `['m_def', 'sample_id', 'lab_id', 'mass', 'anneal_T', 'simulation']`: the
    names that hold values in this sample.

→ [Custom schemas](custom-schemas.md), [Typed data](typed-data.md)

## 3. Read it { #read }

=== "Typed values"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_read"
    ```

    Prints `Si-W-03 HU-hd-20261126-W-03 <Quantity 11.8 mg> <Quantity 1223.15 K>`. Values
    with a unit are quantities.

=== "In other units"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_read_units"
    ```

    Prints `0.0118 g, annealed at 950 °C`.

=== "As a dict"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_read_dict"
    ```

    Prints the stored values as NOMAD keeps them, in the schema's units, with the
    reference as text.

→ [Units and quantities](units.md)

## 4. Where did it come from? { #origin }

=== "Project"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_origin"
    ```

    Prints `<Project 'Si wafer samples' UPL · 7 entries · SUCCESS · published>`, its
    name, and `sample_03.archive.yaml`, the file the entry was processed from.

=== "Files next to it"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_origin_files"
    ```

    Prints the seven files in the sample's folder, among them `schema.archive.yaml` and
    `xrd_03.archive.yaml`.

=== "Metadata"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_origin_metadata"
    ```

    Prints `LabSample parsers/archive 2026-11-20`: the type NOMAD indexed, the parser,
    and when the project was created.

→ [Raw files](raw-files.md), [Entries and metadata](entries.md)

## 5. Forward: what does it refer to? { #forward }

The definition said `simulation` is a reference. `resolve()` follows it, here into
another project:

=== "Follow the reference"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_forward"
    ```

    Prints `<System /run/0/system/1: atoms> in <Entry E_relax> <Project UP1>`, then
    `['Si', 'Si'] a = 5.43 Å`: the relaxed PBE structure.

=== "The calculation behind it"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_forward_calculation"
    ```

    Prints `VASP` and the entry's `GeometryOptimization` workflow, then
    `E = -10.800 eV`, the final total energy.

=== "Every reference"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_forward_all"
    ```

    Prints `[<Entry E_relax>]`: all entries the sample refers to, read from its
    metadata, without reading the archive.

→ [References](archive-objects.md#references), [Simulation data](simulation.md),
[Workflows](workflows.md)

## 6. Backward: what refers to it? { #backward }

The sample doesn't know which measurements used it, but NOMAD indexes every reference.
`referenced_by()` searches that index:

=== "Who uses the sample"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_backward"
    ```

    Prints `<Entry E_xrd3> XRDScan XRD 2026-11-26` and its three fitted peaks:

    ```text
      2θ = 28.44°  I = 1.00
      2θ = 47.30°  I = 0.55
      2θ = 56.12°  I = 0.30
    ```

=== "Who uses the simulation"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_backward_simulation"
    ```

    Prints four entries in two projects that use the same PBE structure:

    ```text
    <Entry E_workflow workflow.archive.yaml> Workflow <Project UPW>
    <Entry E_analysis analysis_02.archive.yaml> ELNAnalysis <Project UPL>
    <Entry E_sample sample_01.archive.yaml> LabSample <Project UPL>
    <Entry E_sample3 sample_03.archive.yaml> LabSample <Project UPL>
    ```

→ [Who refers to what](archive-objects.md#relationships)

## 7. Siblings: more of the same type { #siblings }

The class from step 2 is also a search filter:

=== "Same type"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_siblings"
    ```

    Prints `2`, then both samples with their mass and annealing temperature:

    ```text
    E_sample Si-W-01 <Quantity 12.5 mg> 900 °C
    E_sample3 Si-W-03 <Quantity 11.8 mg> 950 °C
    ```

    `prefetch(A.data)` reads the `data` sections of a page of entries in one request.

=== "As a table"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_siblings_table"
    ```

    Prints:

    ```text
    entry_id   results.eln.lab_ids    upload_id
    ---------  ---------------------  ---------
    E_sample                          UPL
    E_sample3  [HU-hd-20261126-W-03]  UPL
    ```

    `E_sample` was recorded without a lab ID.

→ [Entries of a kind](search.md#of-type), [Values and tables](search.md#values)

## 8. Collect what you found { #collect }

=== "From the objects"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_collect"
    ```

    Prints `<Dataset 'Si wafer W-03' DS1> ['E_relax', 'E_sample3', 'E_xrd3']`: the sample,
    its scan, and its simulation, from two projects.

=== "From a query"

    ```python
    --8<-- "tests/snippets/data/test_explore.py:explore_collect_query"
    ```

    Prints `Scans of W-03 ['E_xrd3']`. A query adds every entry that matches when the
    dataset is created.

→ [Datasets](datasets.md)

## What you used

| Question | Call |
| --- | --- |
| Which entry has this label? | `Entries(client=client).filter(F.results.eln.lab_ids == …).first()` |
| What is it? | `entry.data`, `type(entry.data).__mro__`, `entry.data.m_definition`, `entry.data.m_keys()` |
| Where is it from? | `entry.project`, `entry.mainfile`, `entry.folder.files()`, `entry.metadata` |
| What does it use? | `reference.resolve()`, `entry.refers_to()` |
| What uses it? | `entry.referenced_by()`, `section.referenced_by()` |
| What else is like it? | `Entries(client=client).of_type(type(entry.data))` |
| Keep it together | `Dataset.create(client=client, name=…, entries=[…])` |
