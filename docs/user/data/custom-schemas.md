# Custom schemas

## Read { #read }

Use NOMAD Metainfo directly for local or institutional schema code. The SDK does not
provide a second annotation language.

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_native"
```

In a real plugin, define quantities and subsections with `nomad.metainfo.Quantity`,
`SubSection`, `Reference`, and `Section`. Distribute that plugin as a wheel so every
scientist, notebook, and HPC job imports the same canonical class.

## Native schema modules { #schemas-py }

The Python filename is arbitrary. What matters is importing the plugin package that
defines the native Metainfo class.

## Stored package definitions

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_package"
```

The SDK uses native `Package.m_from_dict` for stored schema documents. Its wrapper
supports project operations, but returned definitions and section classes remain
NOMAD objects.

## Read from an Oasis

```python
--8<-- "tests/snippets/data/test_custom_schemas.py:custom_unknown"
```

| Situation | Recommended action |
| --- | --- |
| Plugin wheel published | Install the version matching the Oasis and import its classes |
| Source is already in your project | Import that package before reading entries |
| Only archive JSON is available | Work with the explicit mapping or REST response |
| Schema version differs | Use a matching environment; do not coerce into a near-match |

!!! danger "Remote code is never executed"

    Reading an entry does not download/import Python from Central or an Oasis. Package
    installation is an explicit user or administrator action.

## Create { #create }

## Upload schema { #upload-schema }

Upload stored schema files as project raw files, or distribute executable schema
code as a versioned plugin wheel.

## Normalize { #normalize }

Call plugin normalization explicitly when the plugin requires it.

## Inherit { #inherit }

Use normal Python inheritance between native `MSection` subclasses.

## Edit { #edit }

## Writing

Construct native sections and serialize with `m_to_dict(with_meta=True)`, or use the
project schema helpers. Run plugin normalization explicitly when required; local
normalizers may depend on files and services and are not silently invoked by the SDK.
