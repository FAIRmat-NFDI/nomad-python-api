# Guide examples

The code shown in the user guides, as tests. Each example sits between snippet markers, and the
guide includes it from here, so readers see exactly the code that was tested:

```python
def test_get_a_dataset(fake_nomad):
    # --8<-- [start:get_dataset]
    ...  # the code the guide shows
    # --8<-- [end:get_dataset]
    assert ...  # checks the guide does not show
```

Tests in this folder are marked `docs` automatically and run offline against `fakes.FakeNomad`.
Examples read tokens from the environment (`os.environ["NOMAD_PAT"]`), never from literals.
