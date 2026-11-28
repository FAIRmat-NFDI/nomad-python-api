# Data quick reference

One line per task: the object call, the REST-aligned operation it uses, and the page
with a tested example. `client` is a connected [`NomadClient`](../identity/client.md); the classes come from
`nomad_python_api.data` (`Project`, `Entry`, `Entries`, `Dataset`, `Data`, `F`, `A`). Every object call
also works chained, e.g. `client.data.project("UP1")` for `Project("UP1", client=client)`;
`u` is `nomad_python_api.units` and `F` is `nomad_python_api.data.F`.

Every parameter that names a project, entry, or dataset also accepts the object, a
`nomad:` reference, or a REST mapping; see [Accepted inputs](api.md#accepted-inputs).

## Projects

| Task | Object | Operation | Page |
| --- | --- | --- | --- |
| Create from files and wait | `Project.create(client=client, name=…, files=[…])` | `uploads.create()` + `uploads.wait()` | [Create](upload.md#create) |
| Open | `Project("UP1", client=client)` | `uploads.get()` | [Open](objects.md#open-project) |
| List yours | `Project.list(client=client, published=False)` | `uploads.list()` | [List](upload.md#list) |
| Rename | `project.rename("…")` | `uploads.edit(metadata={"upload_name": …})` | [Edit](upload.md#edit-metadata-and-members) |
| Reprocess | `project.reprocess()` | `uploads.begin_process()` | [Reprocess](upload.md#reprocess) |
| Members | `project.members`, `add_member(…, role=)`, `remove_member(…)` | `uploads.edit(metadata={"coauthors": {"add": …}})` | [Members](admin.md#members) |
| Hand over | `project.transfer_ownership(to=user)` | `ownership_transfers.create()` | [Ownership](admin.md#ownership) |
| Embargo, publish, lift | `set_embargo(12)`, `publish(confirm=True)`, `lift_embargo(confirm=True)` | `uploads.edit()`, `uploads.begin_publish()`, `uploads.lift_embargo()` | [Publication](admin.md#publication) |
| Delete | `project.delete_project(confirm=True)` | `uploads.delete()` | [Delete](upload.md#delete) |
| Bundle out, in | `project.download_bundle(destination=…)`, `Data(client=client).import_bundle(file=…)` | `uploads.download_bundle()`, `uploads.import_bundle()` | [Bundles](admin.md#bundles) |

## Files

| Task | Object | Operation | Page |
| --- | --- | --- | --- |
| Name a file or folder | `project["relax/POSCAR"]`, `["relax"]["POSCAR"]`, `["relax", "POSCAR"]`, `/ "relax" / "POSCAR"` | `raw.get_rawdir()` | [Paths](raw-files.md#paths) |
| Browse | iterate a folder, `files()`, `folders()`, `all_files()` | `raw.list_dir()` | [Browse](raw-files.md#browse) |
| Read | `file.read_text()`, `file.read_bytes(offset=, length=)` | `raw.read_bytes()` | [Read](raw-files.md#read) |
| Download | `file.download_file(destination=…)`, `folder.download_folder(destination=…)` | `raw.download()` | [Download](raw-files.md#download-file) |
| Upload | `folder.upload_files(files=[…])` | `raw.upload_files()` | [Upload](raw-files.md#upload) |
| Create a folder | `folder.create_folder("a/b")` | `raw.create_dir()` | [Create](raw-files.md#create-folder) |
| Delete | `file.delete_file(confirm=True)`, `folder.delete_folder(confirm=True)` | `raw.delete()` | [Delete](raw-files.md#delete) |
| File ↔ entry | `file.entry`, `entry.folder` | `raw.get_rawdir(include_entry_info=True)` | [Files and entries](raw-files.md#files-and-entries) |

## Entries and archive data

| Task | Object | Operation | Page |
| --- | --- | --- | --- |
| Open an entry | `Entry("E_relax", client=client)`, `project.entries["…"]`, `file.entry` | `entries.get()` | [Entries](objects.md#entry-forms) |
| Metadata | `entry.metadata.mainfile`, `entry.metadata["results"]` | `entries.get()` | [Metadata](objects.md#metadata) |
| Edit metadata | `entry.metadata.comment = …`, `metadata.save_changes()` | `entries.edit()` | [Edit](objects.md#edit-metadata) |
| Read a value | `entry.run[0].calculation[-1].energy.total.value.eV` | `entries.get_archive(required=…)` | [Navigate](archive-objects.md#read) |
| Follow a reference | `calculation.system_ref.resolve()` | `entries.get_archive()` | [References](archive-objects.md#references) |
| Who refers to it | `entry.referenced_by()`, `section.referenced_by()`, `entry.refers_to()` | `entries.query(query=F.entry_references.target_entry_id == …)` | [Relationships](archive-objects.md#relationships) |
| Load sections together | `entry.prefetch("run", "results")`, `project.entries.prefetch("results")` | `entries.get_archive()`, `entries.iter_archives()` | [Loading](archive-objects.md#loading) |
| Check a kind | `isinstance(entry.data, models.basesections.Activity)` | — | [Typed data](typed-data.md#isinstance) |
| Read the schema | `section.m_definition.all_quantities["…"].unit` | — | [Schema](typed-data.md#schema) |
| Structure file | `entry.run[0].system[-1].download(format=StructureFormat.XYZ, destination="si.xyz")` | `entries.download_system()` | [Download](simulation.md#structure-file) |
| Suggest values | `F.results.material.elements.suggest("S", client=client)` | `entries.get_suggestions()` | [Suggest](search.md#suggest) |
| Search a plugin quantity | `Entries(client=client).filter(F.of(XPSMeasurement).excitation_energy > 1.4 * u.keV)` | `entries.query()` | [Plugins](plugins.md#search) |
| Describe anything | `eln.ELNSample.describe()`, `entry.data.describe()`, `entry.metadata.describe()`, `F.results.material.describe()` | — | [describe()](discover.md#describe) |
| What the deployment has | `Deployment(client=client).parsers.for_file("relax/vasprun.xml")`, `.plugins`, `.schema_packages` | `info.get()` | [Discover](discover.md) |
| Workflow tasks | `entry.workflow2.tasks[0].task.resolve()` | `entries.get_archive()` | [Workflows](workflows.md#tasks) |
| Workflow graph | `entry.workflow_graph(max_depth=5)` | `entries.iter_archives()` per level | [Graph](workflows.md#full-graph) |
| Select archive branches | `entry.prefetch(A.results.material \| A.run.program)` | `entries.get_archive(required=A.results.material)` | [Archive queries](archive.md#read-part) |

## Search

| Task | Object | Operation | Page |
| --- | --- | --- | --- |
| Filter | `Entries(client=client).filter(F.results.material.elements.contains("Si"))` | `entries.iter_query(query=…)` | [Conditions](search.md#conditions) |
| Ranges with units | `F.results.properties.electronic.band_gap.value > 0.5 * u.eV` | `{"…": {"gt": 8.01e-20}}` | [Conditions](search.md#conditions) |
| A kind, with subclasses | `.of_type(models.basesections.Activity)` | `{"section_defs.definition_qualified_name": …}` | [Kinds](search.md#of-type) |
| Order, pick | `.sort_by(F.entry_create_time, descending=True).limit(5)`, `.with_lowest(F.…)` | `pagination` | [Order](search.md#order) |
| Values, table | `.get_values(F.….to(u.eV))`, `.to_table(F.entry_type, …)` | `required.include` | [Values](search.md#values) |
| Count | `.count()`, `.count_by(F.entry_type)` | `pagination.page_size: 0`, terms aggregation | [Count](search.md#count) |
| One project | `project.entries.filter(…)` | `query=F.upload_id == "UP1"` | [Scope](search.md#scope) |
| The REST request | `.as_rest_request()` | `POST /entries/query` | [REST](search.md#rest) |

## Lab data and custom schemas

| Task | Object | Operation | Page |
| --- | --- | --- | --- |
| Find by lab ID and explore | `Entries(client=client).filter(F.results.eln.lab_ids == …).first()`, `type(entry.data)`, `entry.data.m_definition` | `entries.query()` | [Explore](explore.md) |
| Read ELN data | `entry.data.sample_identifiers.lab_id`, `process.steps[0].duration.to(u.min)` | `entries.get_archive()` | [Lab data](eln.md) |
| Read custom data | `entry.data.mass.mg` (typed from the project's schema) | `entries.get_archive()` | [Read](custom-schemas.md#read) |
| Your classes | `class LabSample(CustomSection, data.EntryData): mass: Annotated[Quantity, unit("mg")]` | — | [schemas.py](custom-schemas.md#schemas-py) |
| Publish a schema | `project.schemas.publish(LabSample, …)` | `raw.upload_files()` | [Create](custom-schemas.md#create) |
| Upload a schema file | `Project.create(client=client, name=…, files=["schema.archive.yaml", …])`, `project.files.upload_files(files=[…])` | `uploads.create()`, `raw.upload_files()` | [Upload a schema](custom-schemas.md#upload-schema) |
| A stored schema package | `SchemaPackage("9f1e…", client=client).sections`, `project.schemas.packages` | `metainfo.get_package()` | [Schema package](archive.md#schema-package) |
| An installed definition | `Schema(eln.ELNSample, client=client).json_schema()` | `metainfo.get_schema()` | [Schema](archive.md#schema) |
| Derived values before upload | `def normalize(self): self.n_peaks = len(self.peaks)` | — | [normalize()](custom-schemas.md#normalize) |
| Extend a section in another module | `class AnnealedSample(LabSample): anneal_time: …` | — | [Inherit](custom-schemas.md#inherit) |
| Plugin sections of an Oasis | `deployment.schema_packages["hu_lab"].sections()`, `.to_python("hu_lab_schemas.py")` | `metainfo.get_schema()` | [Oasis plugins](plugins.md) |
| Create an entry | `project.create_entry(LabSample(sample_id=…), file_name="….archive.json")` | `raw.upload_files()` | [Create](custom-schemas.md#create) |
| Change and save | `entry.data.mass = 12.9 * u.mg`, `entry.save_changes()` | `raw.upload_files(overwrite_if_exists=True)` | [Edit](custom-schemas.md#edit) |

## Datasets

| Task | Object | Operation | Page |
| --- | --- | --- | --- |
| Create | `Dataset.create(client=client, name="…", entries=[…])` or `query=` | `datasets.create()` | [Datasets](admin.md#datasets) |
| Entries | `dataset.entries`, `add_entries(…)`, `remove_entries(…)` | `entries.edit(metadata={"datasets": {"add": […]}})` | [Datasets](admin.md#datasets) |
| DOI, delete | `dataset.assign_doi(confirm=True)`, `dataset.delete(confirm=True)` | `datasets.assign_doi()`, `datasets.delete()` | [Datasets](admin.md#datasets) |

## Values and units

| Task | Code | Page |
| --- | --- | --- |
| Convert | `energy.eV`, `energy.to(u.meV)`, `energy.magnitude` | [Units](units.md) |
| Make a quantity | `0.5 * u.eV`, `u.Quantity(12.5, "mg")` | [Units](units.md) |
