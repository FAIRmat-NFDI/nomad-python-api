# Explore unfamiliar data

Start from the entry, inspect whether `data` is a native section or a mapping, and
then inspect its definition or keys.

```python
--8<-- "tests/snippets/data/test_explore.py:explore_data"
```

Follow a known reference without using native proxy internals:

```python
--8<-- "tests/snippets/data/test_explore.py:explore_reference"
```

Search backward from a section through NOMAD's indexed entry references:

```python
--8<-- "tests/snippets/data/test_explore.py:explore_related"
```

This workflow distinguishes three concerns: native schema inspection, authenticated
reference resolution, and server-side relationship search.

For parent/child navigation, workflow targets, portable locators, cross-entry
references, and the advanced native escape hatch, see
[Navigate relationships and references](navigation.md).
