# Data quick reference

## Installation

```bash
pip install "nomad-python-api[data]"    # foundation + Central's simulation schemas
pip install "nomad-python-api[core]"    # foundation only; bring your own models
```

## Resources

| Need | API |
| --- | --- |
| Open project | `client.data.project(upload_id)` |
| Open entry | `client.data.entry(entry_id)`, `Entry(entry_id, client=client)` |
| Open entry, typed and checked | `Entry.get(entry_id, client=client, schema=ELNSample)` |
| Create entry | `Entry.create(project=project, data=..., schema=..., file_name="s5", format=ArchiveFormat.YAML)` |
| Write a schema file | `project.schemas.create(LabSample, file_name="lab")`, `project.schemas.upload(path)` |
| Schema file processing | `package.status()` |
| Browse files | `project.files`, `project["folder/file"]` |
| Search | `Entries(client=client).filter(F.… == value)` |
| Dataset | `client.data.datasets[dataset_id]` |

## Native archive data

| Need | API |
| --- | --- |
| Read section | `entry.run[0].calculation[-1]`, `entry.data.peaks[0]` |
| Plugin's own slot | `entry.WKlogic`, `entry.section("WKlogic", schema=WKlogic)` |
| Explain a section | `node = entry.context(section)`, `show_path(section)` |
| Checked archive path | `A.of(XRDMeasurement).peaks.position` |
| Whole archive | `Entry.get(entry_id, client=client, prefetch="*").archive.native` |
| Compatibility with an Oasis | `client.data.deployment.compatibility()` |
| Definition | `node.definition` |
| Archive path | `node.path` |
| Containing section | `node.parent` |
| Direct child sections | `node.children` |
| Serialize | `section.m_to_dict(with_meta=False)` |
| Follow reference | `client.data.resolve(reference)` |
| Follow workflow link | `link.target` |
| Portable section identity | `node.reference` or `node.locator` |
| Find incoming references | `node.referenced_by()` |
| Convert unit | `value.to(u.eV).magnitude` |

See [Navigate relationships and references](navigation.md) for complete notebook
examples, network behavior, Central/Oasis cases, and the advanced native escape hatch.

## Loading

| Need | API |
| --- | --- |
| Complete connected branch | `entry.prefetch("run", "results")` |
| Complete archive | `entry.prefetch("*")` |
| Detached narrow projection | `entry.archive.project(A.run.calculation.energy)` |
| Raw REST-shaped archive | `client.entries.get_archive(entry_id, required=...)` |

## Relationships and files

| Need | API |
| --- | --- |
| Entries referencing an entry | `entry.referenced_by()` |
| Entries referencing one section | `client.data.context(section).referenced_by()` |
| Entries this entry references | `entry.refers_to()` |
| Convert structure | `client.entries.get_system(entry, path=client.data.context(section).path, format="xyz")` |

## Central and Oasis types

| Data | Result |
| --- | --- |
| Core NOMAD | Native `nomad-lab` class |
| Installed plugin | Native plugin class |
| Missing Oasis plugin | Mapping; install the matching wheel for types |
| Stored custom definition | Native Metainfo package/section when resolvable |
