# ELN data

Built-in ELN sections are native `nomad.datamodel.metainfo.eln` classes.

```python
--8<-- "tests/snippets/data/test_eln.py:eln_builtin"
```

Deployment entries may instead use a stored schema or an Oasis plugin:

```python
--8<-- "tests/snippets/data/test_eln.py:eln_entry"
```

Install an Oasis plugin wheel for its exact ELN types. When it is unavailable, the
mapping fallback preserves the server payload without claiming unsupported behavior.
