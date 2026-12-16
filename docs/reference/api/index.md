# Operations

<!-- Written by tools/rest_wrap.py sync from nomad-lab 2.0.1; do not edit. -->

One operation per route: 104 in 17 groups. Import the module and pass your
client:

```python
from nomad_python_api.api.datasets import get_dataset

reply = get_dataset.sync("DS1", client=client)  # NOMAD's DatasetResponse
```

| Group | Module | Operations |
| --- | --- | --- |
| [Actions](actions.md) | `nomad_python_api.api.actions` | 12 |
| [Apps](apps.md) | `nomad_python_api.api.apps` | 4 |
| [Auth](auth.md) | `nomad_python_api.api.auth` | 8 |
| [Datasets](datasets.md) | `nomad_python_api.api.datasets` | 5 |
| [Entries](entries.md) | `nomad_python_api.api.entries` | 21 |
| [Graph](graph.md) | `nomad_python_api.api.graph` | 1 |
| [Groups](groups.md) | `nomad_python_api.api.groups` | 5 |
| [Info](info.md) | `nomad_python_api.api.info` | 1 |
| [Metainfo](metainfo.md) | `nomad_python_api.api.metainfo` | 1 |
| [North](north.md) | `nomad_python_api.api.north` | 4 |
| [Notifications](notifications.md) | `nomad_python_api.api.notifications` | 1 |
| [Ownership transfers](ownership_transfers.md) | `nomad_python_api.api.ownership_transfers` | 5 |
| [Schemas](schemas.md) | `nomad_python_api.api.schemas` | 1 |
| [Suggestions](suggestions.md) | `nomad_python_api.api.suggestions` | 1 |
| [Systems](systems.md) | `nomad_python_api.api.systems` | 1 |
| [Uploads](uploads.md) | `nomad_python_api.api.uploads` | 29 |
| [Users](users.md) | `nomad_python_api.api.users` | 4 |

## Models

Bodies and replies are NOMAD's own classes, imported from `nomad_python_api.models`:

| Name | NOMAD class |
| --- | --- |
| `ActionAssetCloneRequest` | `nomad.app.v1.routers.actions.ActionAssetCloneRequest` |
| `ActionAssetPurpose` | `nomad.actions.assets.models.ActionAssetPurpose` |
| `ActionAssetUploadResult` | `nomad.actions.assets.models.ActionAssetUploadResult` |
| `ActionRecord` | `nomad.actions.models.ActionRecord` |
| `ActionRecordPage` | `nomad.actions.models.ActionRecordPage` |
| `ActionSchemaInfo` | `nomad.actions.models.ActionSchemaInfo` |
| `ActionSignalInput` | `nomad.app.v1.routers.actions.ActionSignalInput` |
| `ActionStart` | `nomad.app.v1.routers.actions.ActionStart` |
| `App` | `nomad.config.models.ui.App` |
| `AppToken` | `nomad.app.v1.routers.auth.AppToken` |
| `DatasetCreate` | `nomad.app.v1.routers.datasets.DatasetCreate` |
| `DatasetResponse` | `nomad.app.v1.routers.datasets.DatasetResponse` |
| `DatasetsResponse` | `nomad.app.v1.routers.datasets.DatasetsResponse` |
| `DeleteEntryFilesRequest` | `nomad.app.v1.routers.uploads.models.DeleteEntryFilesRequest` |
| `Direction` | `nomad.config.models.pagination.Direction` |
| `EntriesArchive` | `nomad.app.v1.routers.entries.EntriesArchive` |
| `EntriesArchiveDownload` | `nomad.app.v1.routers.entries.EntriesArchiveDownload` |
| `EntriesArchiveResponse` | `nomad.app.v1.routers.entries.EntriesArchiveResponse` |
| `EntriesRaw` | `nomad.app.v1.routers.entries.EntriesRaw` |
| `EntriesRawDir` | `nomad.app.v1.routers.entries.EntriesRawDir` |
| `EntriesRawDirResponse` | `nomad.app.v1.routers.entries.EntriesRawDirResponse` |
| `EntryArchiveRequest` | `nomad.app.v1.routers.entries.EntryArchiveRequest` |
| `EntryArchiveResponse` | `nomad.app.v1.routers.entries.EntryArchiveResponse` |
| `EntryEdit` | `nomad.app.v1.routers.entries.EntryEdit` |
| `EntryEditResponse` | `nomad.app.v1.routers.entries.EntryEditResponse` |
| `EntryMetadataEdit` | `nomad.app.v1.routers.entries.EntryMetadataEdit` |
| `EntryMetadataEditResponse` | `nomad.app.v1.routers.entries.EntryMetadataEditResponse` |
| `EntryMetadataResponse` | `nomad.app.v1.routers.entries.EntryMetadataResponse` |
| `EntryProcDataQueryResponse` | `nomad.app.v1.routers.uploads.models.EntryProcDataQueryResponse` |
| `EntryProcDataResponse` | `nomad.app.v1.routers.uploads.models.EntryProcDataResponse` |
| `EntryRawDirResponse` | `nomad.app.v1.routers.entries.EntryRawDirResponse` |
| `ExtraEntriesValidateResponse` | `nomad.app.v1.models.models.ExtraEntriesValidateResponse` |
| `IncludedEntriesEditRequest` | `nomad.app.v1.models.models.IncludedEntriesEditRequest` |
| `IncludedEntriesEditResponse` | `nomad.app.v1.models.models.IncludedEntriesEditResponse` |
| `IncludedEntriesValidateRequest` | `nomad.app.v1.models.models.IncludedEntriesValidateRequest` |
| `InfoModel` | `nomad.app.v1.routers.info.InfoModel` |
| `Metadata` | `nomad.app.v1.models.models.Metadata` |
| `MetadataEditRequest` | `nomad.app.v1.models.models.MetadataEditRequest` |
| `MetadataResponse` | `nomad.app.v1.models.models.MetadataResponse` |
| `OIDCToken` | `nomad.auth.keycloak.OIDCToken` |
| `Owner` | `nomad.app.v1.models.models.Owner` |
| `OwnershipTransferActionResponse` | `nomad.app.v1.routers.ownership_transfers.OwnershipTransferActionResponse` |
| `OwnershipTransferCreateRequest` | `nomad.app.v1.routers.ownership_transfers.OwnershipTransferCreateRequest` |
| `OwnershipTransferResource` | `nomad.app.v1.routers.ownership_transfers.OwnershipTransferResource` |
| `OwnershipTransferRespondRequest` | `nomad.app.v1.routers.ownership_transfers.OwnershipTransferRespondRequest` |
| `OwnershipTransferResponse` | `nomad.app.v1.routers.ownership_transfers.OwnershipTransferResponse` |
| `PATCreateRequest` | `nomad.app.v1.routers.auth.PATCreateRequest` |
| `PATCreationResponse` | `nomad.app.v1.routers.auth.PATCreationResponse` |
| `PATQueryResponse` | `nomad.app.v1.routers.auth.PATQueryResponse` |
| `PATResponse` | `nomad.app.v1.routers.auth.PATResponse` |
| `PackageDefinitionResponse` | `nomad.app.v1.routers.metainfo.PackageDefinitionResponse` |
| `PublicUserInfo` | `nomad.app.v1.routers.users.PublicUserInfo` |
| `PutRawFileResponse` | `nomad.app.v1.routers.uploads.models.PutRawFileResponse` |
| `RawDirResponse` | `nomad.app.v1.routers.uploads.models.RawDirResponse` |
| `SearchQuantity` | `nomad.app.v1.routers.apps.SearchQuantity` |
| `SearchQuantityRequest` | `nomad.app.v1.routers.apps.SearchQuantityRequest` |
| `SerializationFormat` | `nomad.app.v1.routers.schemas.SerializationFormat` |
| `SignatureToken` | `nomad.app.v1.routers.auth.SignatureToken` |
| `Suggestion` | `nomad.app.v1.routers.suggestions.Suggestion` |
| `SuggestionsRequest` | `nomad.app.v1.routers.suggestions.SuggestionsRequest` |
| `ToolResponseModel` | `nomad.app.v1.routers.north.ToolResponseModel` |
| `ToolsResponseModel` | `nomad.app.v1.routers.north.ToolsResponseModel` |
| `UploadCommandExamplesResponse` | `nomad.app.v1.routers.uploads.models.UploadCommandExamplesResponse` |
| `UploadProcDataQueryResponse` | `nomad.app.v1.routers.uploads.models.UploadProcDataQueryResponse` |
| `UploadProcDataResponse` | `nomad.app.v1.routers.uploads.models.UploadProcDataResponse` |
| `UploadRole` | `nomad.app.v1.routers.uploads.models.UploadRole` |
| `UploadTransferFormat` | `nomad.app.v1.routers.uploads.models.UploadTransferFormat` |
| `UploadTransferRequest` | `nomad.app.v1.routers.uploads.models.UploadTransferRequest` |
| `User` | `nomad.app.v1.models.models.User` |
| `UserGroup` | `nomad.app.v1.models.groups.UserGroup` |
| `UserGroupEdit` | `nomad.app.v1.models.groups.UserGroupEdit` |
| `UserGroupResponse` | `nomad.app.v1.models.groups.UserGroupResponse` |
| `Users` | `nomad.app.v1.routers.users.Users` |
