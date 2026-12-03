# Discover a deployment

## Describe native objects { #describe }

Inspect deployment metadata before assuming that a parser or plugin exists.

```python
--8<-- "tests/snippets/data/test_discover.py:discover_deployment"
```

Native section definitions are the authoritative description of loaded data:

```python
--8<-- "tests/snippets/data/test_discover.py:discover_definition"
```

## Search fields { #fields }

Typed search fields expose their native quantity or section definition:

```python
--8<-- "tests/snippets/data/test_discover.py:discover_field"
```

For an Oasis, a plugin listed by the deployment is not necessarily installed in your
Python environment. `deployment.compatibility()` compares the two and tells you what
to install; see [Check compatibility](plugins.md#compatibility).
