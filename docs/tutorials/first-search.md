# Find materials and download their files

In this tutorial you search NOMAD Central for calculations of materials made of silicon and
oxygen, look at what you found, and download the main file of one of them. You need Python 3.10 or
newer, and no NOMAD account: everything here is public data.

## 1. Install the package

```sh
pip install "nomad-python-api @ git+https://github.com/FAIRmat-NFDI/nomad-python-api@develop"
```

## 2. Connect

A `NomadClient` is your connection to one NOMAD deployment. Without arguments it connects to
NOMAD Central, anonymously. Ask NOMAD which version it runs, to check that the connection works:

```python
--8<-- "test_tutorial.py:connect"
```

```text
Connected to NOMAD 1.4.0
```

## 3. Search for entries

An *entry* is one calculation or measurement in NOMAD. You search entries with a
[query](https://nomad-lab.eu/prod/v1/docs/howto/manage/program/api.html): here, all public entries
whose material contains both Si and O. `required` asks NOMAD for only the fields you need, which
keeps the reply small:

```python
--8<-- "test_tutorial.py:search"
```

```text
2 entries contain Si and O
zQJMKax7xk384h_rx7VW_-6bRIgi O2Si SiO2/quartz/vasprun.xml
8Nh3vYxRaW5mgW4cXQ1HqsEP5ePa O2Si SiO2/cristobalite/vasprun.xml
```

On NOMAD Central you will see many more entries; the numbers above come from a small test.
`found` is NOMAD's own `MetadataResponse`: `found.pagination` tells you how many entries match,
`found.data` holds this page of them.

## 4. Download the main file

Each entry has a *main file*, the file NOMAD parsed (here VASP's `vasprun.xml`). Download it into
the current folder. The file is written in chunks as it arrives, so even large files never have to
fit into memory:

```python
--8<-- "test_tutorial.py:download"
```

```text
Saved vasprun.xml (44 bytes)
```

`client.close()` closes the connection. In scripts, `with NomadClient() as client:` does that for
you.

## What next

- Narrow the search, or page through thousands of results: [Search entries](../how-to/search-entries.md).
- Download all files of an entry, or read its parsed results: [Download files and archives](../how-to/download-files.md).
- Work with your own data: [Connect with a token](../how-to/connect.md#sign-in-with-a-token).
