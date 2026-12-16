# Datasets

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

The operations in `nomad_python_api.api.datasets`. Each one has `sync(...)`, which returns the reply as NOMAD's
model, and `sync_detailed(...)`, which returns a `Response` with the status code and headers too.

| Operation | Route | Returns | Access |
| --- | --- | --- | --- |
| [`assign_doi`](#nomad_python_api.api.datasets.assign_doi) | `POST /datasets/{dataset_id}/action/doi` | `DatasetResponse` | `datasets:assign_doi`, login |
| [`delete_dataset`](#nomad_python_api.api.datasets.delete_dataset) | `DELETE /datasets/{dataset_id}` | `DatasetResponse` | `datasets:delete`, login |
| [`get_dataset`](#nomad_python_api.api.datasets.get_dataset) | `GET /datasets/{dataset_id}` | `DatasetResponse` | `datasets:read` |
| [`get_datasets`](#nomad_python_api.api.datasets.get_datasets) | `GET /datasets` | `DatasetsResponse` | `datasets:read` |
| [`post_datasets`](#nomad_python_api.api.datasets.post_datasets) | `POST /datasets` | `DatasetResponse` | `datasets:write`, login |

::: nomad_python_api.api.datasets.assign_doi
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.datasets.delete_dataset
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.datasets.get_dataset
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.datasets.get_datasets
    options:
      members: [sync, sync_detailed]

::: nomad_python_api.api.datasets.post_datasets
    options:
      members: [sync, sync_detailed]
