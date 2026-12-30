# Download files and archives

Each entry has *raw files* (what was uploaded: inputs, outputs, logs) and an *archive* (what NOMAD
parsed from them, in NOMAD's schema). You need the entry's ID, for example from a
[search](search-entries.md).

## List an entry's files

```python
--8<-- "test_how_to_files.py:list"
```

```text
SiO2/quartz/vasprun.xml 40
SiO2/quartz/OUTCAR 12
```

## Download files

Downloads are written to a *sink*, a function that receives the bytes chunk by chunk. A file's
`write` method is the usual sink, so large files go straight to disk:

```python
--8<-- "test_how_to_files.py:download"
```

`sync` returns the number of bytes written.

## Read part of a file

`offset` and `length` select bytes, for example to look at the start of a large file. Any function
that takes bytes works as a sink, such as a `bytearray`'s `extend`:

```python
--8<-- "test_how_to_files.py:part"
```

## Read parsed results from the archive

`post_entry_archive_query` returns the parts of the archive you name in `required`; `"*"` means
everything below that point. Values are in SI units:

```python
--8<-- "test_how_to_files.py:archive"
```

```text
Band gap: 5.55 eV
```

Ask for small parts: a whole archive can be tens of megabytes.
