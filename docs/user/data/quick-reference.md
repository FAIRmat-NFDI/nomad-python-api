# Data quick reference

## Installation

```bash
pip install "nomad-python-api[data]"
```

## Resources

| Need | API |
| --- | --- |
| Open project | `client.data.project(upload_id)` |
| Open entry | `client.data.entry(entry_id)` |
| Browse files | `project.files`, `project["folder/file"]` |
| Search | `Entries(client=client).filter(F.… == value)` |
| Dataset | `client.data.datasets[dataset_id]` |

## Native archive data

| Need | API |
| --- | --- |
| Read section | `entry.run[0].calculation[-1]` |
| Definition | `section.m_def` |
| Archive path | `section.m_path()` |
| Serialize | `section.m_to_dict(with_meta=False)` |
| Follow reference | `reference.m_proxy_resolve()` |
| Convert unit | `value.to(u.eV).magnitude` |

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
| Entries referencing one path | `entry.referenced_by(path=section.m_path())` |
| Entries this entry references | `entry.refers_to()` |
| Convert structure | `client.entries.get_system(entry, path=section.m_path(), format="xyz")` |

## Central and Oasis types

| Data | Result |
| --- | --- |
| Core NOMAD | Native `nomad-lab` class |
| Installed plugin | Native plugin class |
| Missing Oasis plugin | Mapping; install the matching wheel for types |
| Stored custom definition | Native Metainfo package/section when resolvable |
