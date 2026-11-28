# Lab data: samples, processes, and analyses

NOMAD's electronic lab notebook (ELN) describes lab work with built-in sections:
**entities** such as samples and instruments, and **activities** such as processes,
measurements, and analyses. Activities reference the entities they used, and
analyses reference their inputs, which may be other activities or simulations. The SDK
reads these sections as [typed classes](typed-data.md) and follows their references.

The examples use project `UPL` ("Si wafer samples"): a wafer, its annealing, and an
analysis that compares the annealed wafer with the PBE relaxation of project `UP1`.

=== "wafer_02.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/wafer_02.archive.yaml"
    ```

=== "anneal_02.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/anneal_02.archive.yaml"
    ```

=== "analysis_02.archive.yaml"

    ```yaml
    --8<-- "tests/snippets/data/fixtures/si_eln/analysis_02.archive.yaml"
    ```

```mermaid
flowchart LR
    wafer["E_wafer<br/>ELNSample<br/>(Entity)"] -- "samples[0].reference" --- anneal["E_anneal<br/>ELNProcess<br/>(Activity)"]
    anneal -- "inputs[0].reference" --- analysis["E_analysis<br/>ELNAnalysis<br/>(Activity)"]
    relax["E_relax · UP1<br/>run/0/system/1<br/>PBE structure"] -- "inputs[1].reference" --- analysis
```

| Section | Kind | Key members |
| --- | --- | --- |
| `ELNSample` | Entity (`CompositeSystem`) | `name`, `lab_id`, `datetime`, `description`, `tags`, `elemental_composition[]`, `sample_identifiers` |
| `ELNProcess` | Activity (`Process`) | `datetime`, `end_time`, `method`, `location`, `samples[]`, `steps[]` (with `duration`), `process_identifiers` |
| `ELNAnalysis` | Activity (`Analysis`) | `method`, `inputs[]` (references), `outputs[]`, `analysis_identifiers` |
| `ReadableIdentifiers` | — | `institute`, `owner`, `short_name`, `datetime`, `lab_id` |

## Before you start { #setup }

```python
--8<-- "tests/snippets/data/test_eln.py:eln_setup"
```

## Samples { #samples }

=== "The sample"

    ```python
    --8<-- "tests/snippets/data/test_eln.py:eln_sample"
    ```

    Prints:

    ```text
    <ELNSample /data: name, datetime, lab_id, description, tags, sample_identifiers, …>
    Si wafer W-02 | HU-hd-20261120-W-02 | 2026-11-20
    ['wafer', 'float-zone'] [('Si', 1.0)]
    ```

=== "Readable identifiers"

    ```python
    --8<-- "tests/snippets/data/test_eln.py:eln_identifiers"
    ```

    Prints `HU Berlin | hd | W-02 | HU-hd-20261120-W-02`. NOMAD builds the `lab_id`
    from owner, short name, institute, and date.

## Processes { #processes }

=== "Steps and durations"

    ```python
    --8<-- "tests/snippets/data/test_eln.py:eln_process"
    ```

    Prints:

    ```text
    Anneal W-02 at 900 °C | Rapid thermal annealing | Lab 2.14
      08:00  Heat to 900 °C     10 min
      08:10  Hold at 900 °C     60 min
      09:10  Cool down          80 min
    total: 2:30:00
    ```

=== "The samples it used"

    ```python
    --8<-- "tests/snippets/data/test_eln.py:eln_process_samples"
    ```

    Prints `Si wafer W-02 → ELNSample E_wafer Float-zone Si(100) wafer, …`: the
    reference leads to the sample's own entry.

## Analyses { #analyses }

=== "Inputs and outputs"

    ```python
    --8<-- "tests/snippets/data/test_eln.py:eln_analysis"
    ```

    Prints:

    ```text
    Lattice constant of W-02 vs. PBE
      input:  Annealing of W-02      ELNProcess E_anneal
      input:  PBE relaxed structure  System     E_relax
      output: Lattice constant: a(XRD) = 5.431 Å, a(PBE) = 5.430 Å
    ```

=== "Trace the chain"

    ```python
    --8<-- "tests/snippets/data/test_eln.py:eln_trace"
    ```

    Prints `Si wafer W-02 → Anneal W-02 at 900 °C → Lattice constant of W-02 vs. PBE`
    and `compared with a = 5.430 Å (VASP, UP1)`: lab work and simulation in one chain.

## Entities and activities in a project { #kinds }

```python
--8<-- "tests/snippets/data/test_eln.py:eln_kinds"
```

The example prints each entry with its class and kind:

```text
E_analysis  ELNAnalysis  activity
E_anneal    ELNProcess   activity
E_sample    LabSample    other
E_sample3   LabSample    other
E_wafer     ELNSample    entity
E_xrd3      XRDScan      other
```

`E_sample`, `E_sample3`, and `E_xrd3` use the project's custom schema, whose sections are
neither entities nor activities; see [Custom schemas](custom-schemas.md). The schema file itself is an
entry without `data`, so the loop skips it. `prefetch("data")` reads the `data` sections of a
page of entries in one request.

## Find by lab ID { #find }

```python
--8<-- "tests/snippets/data/test_eln.py:eln_find"
```

The example prints `E_anneal Anneal W-02 at 900 °C`. NOMAD indexes ELN lab IDs in
`results.eln.lab_ids`.
