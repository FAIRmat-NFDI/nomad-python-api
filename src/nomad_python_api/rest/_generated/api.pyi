# GENERATED from nomad-lab 2.0.1 by tools/codegen/rest_manifest.py. DO NOT EDIT.
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import date, datetime
from typing import Any, Literal

from ..._core._pipeline import UploadFiles
from ..client import RestClient, RestGroup
from nomad.app.v1.routers.actions import ActionAssetCloneRequest as ActionAssetCloneRequest
from nomad.actions.assets.models import ActionAssetUploadResult as ActionAssetUploadResult
from nomad.actions.models import ActionRecord as ActionRecord
from nomad.actions.models import ActionRecordPage as ActionRecordPage
from nomad.actions.models import ActionSchemaInfo as ActionSchemaInfo
from nomad.app.v1.routers.actions import ActionSignalInput as ActionSignalInput
from nomad.app.v1.routers.actions import ActionStart as ActionStart
from nomad.config.models.ui import App as App
from nomad.app.v1.routers.auth import AppToken as AppToken
from nomad.app.v1.routers.datasets import DatasetCreate as DatasetCreate
from nomad.app.v1.routers.datasets import DatasetResponse as DatasetResponse
from nomad.app.v1.routers.datasets import DatasetsResponse as DatasetsResponse
from nomad.app.v1.routers.uploads.models import DeleteEntryFilesRequest as DeleteEntryFilesRequest
from nomad.config.models.pagination import Direction as Direction
from nomad.app.v1.routers.entries import EntriesArchive as EntriesArchive
from nomad.app.v1.routers.entries import EntriesArchiveDownload as EntriesArchiveDownload
from nomad.app.v1.routers.entries import EntriesArchiveResponse as EntriesArchiveResponse
from nomad.app.v1.routers.entries import EntriesRaw as EntriesRaw
from nomad.app.v1.routers.entries import EntriesRawDir as EntriesRawDir
from nomad.app.v1.routers.entries import EntriesRawDirResponse as EntriesRawDirResponse
from nomad.app.v1.routers.entries import EntryArchiveRequest as EntryArchiveRequest
from nomad.app.v1.routers.entries import EntryArchiveResponse as EntryArchiveResponse
from nomad.app.v1.routers.entries import EntryEdit as EntryEdit
from nomad.app.v1.routers.entries import EntryEditResponse as EntryEditResponse
from nomad.app.v1.routers.entries import EntryMetadataEdit as EntryMetadataEdit
from nomad.app.v1.routers.entries import EntryMetadataEditResponse as EntryMetadataEditResponse
from nomad.app.v1.routers.entries import EntryMetadataResponse as EntryMetadataResponse
from nomad.app.v1.routers.uploads.models import EntryProcDataQueryResponse as EntryProcDataQueryResponse
from nomad.app.v1.routers.uploads.models import EntryProcDataResponse as EntryProcDataResponse
from nomad.app.v1.routers.entries import EntryRawDirResponse as EntryRawDirResponse
from nomad.app.v1.models.models import ExtraEntriesValidateResponse as ExtraEntriesValidateResponse
from nomad.app.v1.routers.systems import FormatEnum as FormatEnum
from nomad.app.v1.models.models import IncludedEntriesEditRequest as IncludedEntriesEditRequest
from nomad.app.v1.models.models import IncludedEntriesEditResponse as IncludedEntriesEditResponse
from nomad.app.v1.models.models import IncludedEntriesValidateRequest as IncludedEntriesValidateRequest
from nomad.app.v1.routers.info import InfoModel as InfoModel
from nomad.app.v1.models.models import Metadata as Metadata
from nomad.app.v1.models.models import MetadataEditRequest as MetadataEditRequest
from nomad.app.v1.models.models import MetadataResponse as MetadataResponse
from nomad.auth.keycloak import OIDCToken as OIDCToken
from nomad.app.v1.models.models import Owner as Owner
from nomad.app.v1.routers.ownership_transfers import OwnershipTransferActionResponse as OwnershipTransferActionResponse
from nomad.app.v1.routers.ownership_transfers import OwnershipTransferCreateRequest as OwnershipTransferCreateRequest
from nomad.app.v1.routers.ownership_transfers import OwnershipTransferResource as OwnershipTransferResource
from nomad.app.v1.routers.ownership_transfers import OwnershipTransferRespondRequest as OwnershipTransferRespondRequest
from nomad.app.v1.routers.ownership_transfers import OwnershipTransferResponse as OwnershipTransferResponse
from nomad.app.v1.routers.auth import PATCreateRequest as PATCreateRequest
from nomad.app.v1.routers.auth import PATCreationResponse as PATCreationResponse
from nomad.app.v1.routers.auth import PATQueryResponse as PATQueryResponse
from nomad.app.v1.routers.auth import PATResponse as PATResponse
from nomad.app.v1.routers.metainfo import PackageDefinitionResponse as PackageDefinitionResponse
from nomad.app.v1.routers.users import PublicUserInfo as PublicUserInfo
from nomad.app.v1.routers.uploads.models import PutRawFileResponse as PutRawFileResponse
from nomad.app.v1.routers.uploads.models import RawDirResponse as RawDirResponse
from nomad.app.v1.routers.apps import SearchQuantity as SearchQuantity
from nomad.app.v1.routers.apps import SearchQuantityRequest as SearchQuantityRequest
from nomad.app.v1.routers.schemas import SerializationFormat as SerializationFormat
from nomad.app.v1.routers.auth import SignatureToken as SignatureToken
from nomad.app.v1.routers.suggestions import Suggestion as Suggestion
from nomad.app.v1.routers.suggestions import SuggestionsRequest as SuggestionsRequest
from nomad.app.v1.routers.north import ToolResponseModel as ToolResponseModel
from nomad.app.v1.routers.north import ToolsResponseModel as ToolsResponseModel
from nomad.app.v1.routers.uploads.models import UploadCommandExamplesResponse as UploadCommandExamplesResponse
from nomad.app.v1.routers.uploads.models import UploadProcDataQueryResponse as UploadProcDataQueryResponse
from nomad.app.v1.routers.uploads.models import UploadProcDataResponse as UploadProcDataResponse
from nomad.app.v1.routers.uploads.models import UploadRole as UploadRole
from nomad.app.v1.routers.uploads.models import UploadTransferFormat as UploadTransferFormat
from nomad.app.v1.routers.uploads.models import UploadTransferRequest as UploadTransferRequest
from nomad.app.v1.routers.users import User as User
from nomad.app.v1.models.groups import UserGroup as UserGroup
from nomad.app.v1.models.groups import UserGroupEdit as UserGroupEdit
from nomad.app.v1.models.groups import UserGroupResponse as UserGroupResponse
from nomad.app.v1.routers.users import Users as Users
from nomad.app.v1.routers.systems import WrapModeEnum as WrapModeEnum


class ActionsApi(RestGroup):
    def action(self, action_instance_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ActionRecord:
        """``GET /actions/{action_instance_id}``: Get a specific action of the authenticated user."""
    def action_asset_clone(self, filename: str, /, *, body: ActionAssetCloneRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ActionAssetUploadResult:
        """``POST /actions/assets/{filename}/clone``: Clone an action asset into a new staged asset"""
    def action_asset_upload(self, /, *, files: UploadFiles | None = ..., content: Iterable[bytes] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ActionAssetUploadResult:
        """``POST /actions/assets/upload``: Upload an action asset"""
    def action_events(self, action_instance_id: str, /, *, from_offset: int | None = ..., topic: Literal['action', 'processing'] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``GET /actions/{action_instance_id}/events``: Stream workflow events"""
    def action_input_schemas(self, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Sequence[ActionSchemaInfo]:
        """``GET /actions/schemas``: Get action schemas"""
    def action_logs(self, action_instance_id: str, /, *, stream: bool | None = ..., offset_lines: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``GET /actions/{action_instance_id}/logs``: Get action logs"""
    def action_result(self, action_instance_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``GET /actions/{action_instance_id}/result``: Get action result"""
    def action_signal_input(self, action_instance_id: str, /, *, body: ActionSignalInput | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``POST /actions/{action_instance_id}/signal-input``: Submit signal input"""
    def action_start(self, action_id: str, /, *, body: ActionStart | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``POST /actions/{action_id}/start``: Start an action"""
    def action_status(self, action_instance_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``GET /actions/{action_instance_id}/status``: Get action status"""
    def action_stop(self, action_instance_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``POST /actions/{action_instance_id}/stop``: Stop an action"""
    def actions(self, /, *, page_size: int | None = ..., cursor: str | None = ..., upload_id: str | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ActionRecordPage:
        """``GET /actions``: List actions of the authenticated user (paginated)"""


class AppsApi(RestGroup):
    def get_entry_point(self, app_path: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Mapping[str, Any]:
        """``GET /apps/entry-points/{app_path}``: Get a specific app"""
    def get_entry_point_search_quantities(self, /, *, body: SearchQuantityRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Sequence[SearchQuantity]:
        """``POST /apps/search-quantities``: Search and filter search quantities"""
    def get_entry_points(self, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Mapping[str, Any]:
        """``GET /apps/entry-points``: Get all apps"""
    def validate(self, /, *, body: App | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Mapping[str, Any]:
        """``POST /apps/validate``: Validate an app setup"""


class AuthApi(RestGroup):
    def create_pat_endpoint(self, /, *, body: PATCreateRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> PATCreationResponse:
        """``POST /auth/pats``: Create a personal access token"""
    def get_app_token(self, /, *, expires_in: int, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> AppToken:
        """``GET /auth/app_token``: Get an app token"""
    def get_pat_endpoint(self, pat_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> PATResponse:
        """``GET /auth/pats/{pat_id}``: Retrieve metadata for a personal access token"""
    def get_signature_token(self, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> SignatureToken:
        """``GET /auth/signature_token``: Get a signature token"""
    def get_token(self, /, *, files: UploadFiles | None = ..., content: Iterable[bytes] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> OIDCToken:
        """``POST /auth/token``: Get an OIDC token response"""
    def list_pat_endpoint(self, /, *, search: str | None = ..., revoked: bool | None = ..., state: Literal['active', 'inactive'] | None = ..., created_after: datetime | None = ..., created_before: datetime | None = ..., last_used_after: datetime | None = ..., last_used_before: datetime | None = ..., expires_after: datetime | None = ..., expires_before: datetime | None = ..., page_size: int | None = ..., order_by: Literal['created_asc', 'created_desc', 'expires_asc', 'expires_desc', 'last_used_asc', 'last_used_desc', 'name_asc', 'name_desc'] | None = ..., order: Direction | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> PATQueryResponse:
        """``GET /auth/pats``: List personal access tokens"""
    def revoke_pat_endpoint(self, pat_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``DELETE /auth/pats/{pat_id}``: Revoke a personal access token"""
    def rotate_pat_endpoint(self, pat_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> PATCreationResponse:
        """``POST /auth/pats/{pat_id}/rotate``: Rotate a personal access token"""


class DatasetsApi(RestGroup):
    def assign_doi(self, dataset_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> DatasetResponse:
        """``POST /datasets/{dataset_id}/action/doi``: Assign a DOI to a dataset"""
    def delete_dataset(self, dataset_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> DatasetResponse:
        """``DELETE /datasets/{dataset_id}``: Delete a dataset"""
    def get_dataset(self, dataset_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> DatasetResponse:
        """``GET /datasets/{dataset_id}``: Get a list of datasets"""
    def get_datasets(self, /, *, dataset_id: str | None = ..., dataset_name: str | None = ..., user_id: Sequence[str] | None = ..., dataset_type: str | None = ..., doi: str | None = ..., prefix: str | None = ..., page_size: int | None = ..., order_by: str | None = ..., order: Direction | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> DatasetsResponse:
        """``GET /datasets``: Get a list of datasets"""
    def post_datasets(self, /, *, body: DatasetCreate | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> DatasetResponse:
        """``POST /datasets``: Create a new dataset"""


class EntriesApi(RestGroup):
    def export_entries_metadata(self, /, *, sink: Callable[[bytes], object], page_size: int | None = ..., owner: Owner | None = ..., json_query: str | None = ..., q: Sequence[str] | None = ..., include: Sequence[str] | None = ..., exclude: Sequence[str] | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /entries/export``: Search entries and download their metadata in selected format"""
    def get_entries_archive_download(self, /, *, sink: Callable[[bytes], object], owner: Owner | None = ..., json_query: str | None = ..., q: Sequence[str] | None = ..., compress: bool | None = ..., glob_pattern: str | None = ..., re_pattern: str | None = ..., include_files: Sequence[str] | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /entries/archive/download``: Search entries and download their archives"""
    def get_entries_archive_query(self, /, *, owner: Owner | None = ..., json_query: str | None = ..., q: Sequence[str] | None = ..., page_size: int | None = ..., order_by: str | None = ..., order: Direction | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntriesArchiveResponse:
        """``GET /entries/archive``: Search entries and access their archives"""
    def get_entries_metadata(self, /, *, owner: Owner | None = ..., json_query: str | None = ..., q: Sequence[str] | None = ..., page_size: int | None = ..., order_by: str | None = ..., order: Direction | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., include: Sequence[str] | None = ..., exclude: Sequence[str] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> MetadataResponse:
        """``GET /entries``: Search entries and retrieve their metadata"""
    def get_entries_raw(self, /, *, sink: Callable[[bytes], object], owner: Owner | None = ..., json_query: str | None = ..., q: Sequence[str] | None = ..., compress: bool | None = ..., glob_pattern: str | None = ..., re_pattern: str | None = ..., include_files: Sequence[str] | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /entries/raw``: Search entries and download their raw files"""
    def get_entries_rawdir(self, /, *, owner: Owner | None = ..., json_query: str | None = ..., q: Sequence[str] | None = ..., page_size: int | None = ..., order_by: str | None = ..., order: Direction | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntriesRawDirResponse:
        """``GET /entries/rawdir``: Search entries and get their raw files metadata"""
    def get_entry_archive(self, entry_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryArchiveResponse:
        """``GET /entries/{entry_id}/archive``: Get the archive for an entry by its id"""
    def get_entry_archive_download(self, entry_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``GET /entries/{entry_id}/archive/download``: Get the archive for an entry by its id as plain archive json"""
    def get_entry_metadata(self, entry_id: str, /, *, include: Sequence[str] | None = ..., exclude: Sequence[str] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryMetadataResponse:
        """``GET /entries/{entry_id}``: Get the metadata of an entry by its id"""
    def get_entry_raw(self, entry_id: str, /, *, sink: Callable[[bytes], object], compress: bool | None = ..., glob_pattern: str | None = ..., re_pattern: str | None = ..., include_files: Sequence[str] | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /entries/{entry_id}/raw``: Get the raw data of an entry by its id"""
    def get_entry_raw_file(self, entry_id: str, path: str, /, *, sink: Callable[[bytes], object], offset: int | None = ..., length: int | None = ..., decompress: bool | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /entries/{entry_id}/raw/{path}``: Get the raw data of an entry by its id"""
    def get_entry_rawdir(self, entry_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryRawDirResponse:
        """``GET /entries/{entry_id}/rawdir``: Get the raw files metadata for an entry by its id"""
    def post_entries_archive_download_query(self, /, *, body: EntriesArchiveDownload | Mapping[str, Any], sink: Callable[[bytes], object], validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``POST /entries/archive/download/query``: Search entries and download their archives"""
    def post_entries_archive_query(self, /, *, body: EntriesArchive | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntriesArchiveResponse:
        """``POST /entries/archive/query``: Search entries and access their archives"""
    def post_entries_edit(self, /, *, body: MetadataEditRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> MetadataEditRequest:
        """``POST /entries/edit``: Edit the user metadata of a set of entries"""
    def post_entries_metadata_query(self, /, *, body: Metadata | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> MetadataResponse:
        """``POST /entries/query``: Search entries and retrieve their metadata"""
    def post_entries_raw_query(self, /, *, body: EntriesRaw | Mapping[str, Any], sink: Callable[[bytes], object], validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``POST /entries/raw/query``: Search entries and download their raw files"""
    def post_entries_rawdir_query(self, /, *, body: EntriesRawDir | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntriesRawDirResponse:
        """``POST /entries/rawdir/query``: Search entries and get their raw files metadata"""
    def post_entry_archive_query(self, entry_id: str, /, *, body: EntryArchiveRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryArchiveResponse:
        """``POST /entries/{entry_id}/archive/query``: Get the archive for an entry by its id"""
    def post_entry_edit(self, entry_id: str, /, *, body: EntryEdit | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryEditResponse:
        """``POST /entries/{entry_id}/edit``: Edit a raw mainfile in archive format."""
    def post_entry_metadata_edit(self, /, *, body: EntryMetadataEdit | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryMetadataEditResponse:
        """``POST /entries/edit_v0``: Edit the user metadata of a set of entries"""


class GraphApi(RestGroup):
    def basic_query(self, /, *, body: Any | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``POST /graph/query``: Query the database with a graph style API."""


class GroupsApi(RestGroup):
    def create_user_group(self, /, *, body: UserGroupEdit | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UserGroup:
        """``POST /groups``: Create user group."""
    def delete_user_group(self, group_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``DELETE /groups/{group_id}``: Delete user group."""
    def get_user_group(self, group_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UserGroup:
        """``GET /groups/{group_id}``: Get data about user group."""
    def get_user_groups(self, /, *, group_id: str | Sequence[str] | None = ..., user_id: str | None = ..., search_terms: str | None = ..., page_size: int | None = ..., order_by: str | None = ..., order: Direction | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UserGroupResponse:
        """``GET /groups``: List user groups."""
    def update_user_group(self, group_id: str, /, *, body: UserGroupEdit | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UserGroup:
        """``POST /groups/{group_id}/edit``: Update user group."""


class InfoApi(RestGroup):
    def get_info(self, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> InfoModel:
        """``GET /info``: Get information about the nomad backend and its configuration"""


class MetainfoApi(RestGroup):
    def get_package_definition(self, definition_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> PackageDefinitionResponse:
        """``GET /metainfo/{definition_id}``: Get the definition of package that contains the target ID based section definition."""


class NorthApi(RestGroup):
    def get_tool(self, name: str, /, *, upload_id: str | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ToolResponseModel:
        """``GET /north/{name}``: Get information for a specific tool."""
    def get_tools(self, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ToolsResponseModel:
        """``GET /north``: Get a list of all configured tools and their current state."""
    def start_tool(self, name: str, /, *, upload_id: str | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ToolResponseModel:
        """``POST /north/{name}``: Start a tool."""
    def stop_tool(self, name: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ToolResponseModel:
        """``DELETE /north/{name}``: Stop a tool."""


class NotificationsApi(RestGroup):
    def stream_notifications(self, /, *, sink: Callable[[bytes], object], source: Literal['all', 'system', 'user'] | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /notifications``: Stream notifications."""


class OwnershipTransfersApi(RestGroup):
    def cancel_ownership_transfer(self, transfer_id: str, /, *, resource_type: str | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> OwnershipTransferActionResponse:
        """``POST /ownership-transfers/{transfer_id}/cancel``: Cancel a pending transfer by transfer id."""
    def create_ownership_transfer(self, /, *, body: OwnershipTransferCreateRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> OwnershipTransferResource:
        """``POST /ownership-transfers``: Create a transfer resource."""
    def get_ownership_transfer(self, transfer_id: str, /, *, resource_type: str | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> OwnershipTransferResource:
        """``GET /ownership-transfers/{transfer_id}``: Get one transfer resource by id."""
    def list_ownership_transfers(self, /, *, direction: Literal['incoming', 'outgoing', 'all'] | None = ..., resource_type: str | None = ..., resource_id: str | None = ..., state: str | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> OwnershipTransferResponse:
        """``GET /ownership-transfers``: List transfer resources for the current user."""
    def respond_to_ownership_transfer(self, transfer_id: str, /, *, body: OwnershipTransferRespondRequest | Mapping[str, Any], resource_type: str | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> OwnershipTransferActionResponse:
        """``POST /ownership-transfers/{transfer_id}/respond``: Accept or refuse a pending transfer by transfer id."""


class SchemasApi(RestGroup):
    def get_schema(self, schema_id: str, /, *, format: SerializationFormat | None = ..., unit_value: bool | None = ..., section_subtypes: bool | None = ..., property_subtypes: bool | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Any:
        """``GET /schemas/{schema_id}``: Return a serialization of a specific data schema."""


class SuggestionsApi(RestGroup):
    def get_suggestions(self, /, *, body: SuggestionsRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Mapping[str, Sequence[Suggestion]]:
        """``POST /suggestions``: Get a list of suggestions for the given quantity names and input."""


class SystemsApi(RestGroup):
    def get_entry_raw_file(self, entry_id: str, /, *, path: str, sink: Callable[[bytes], object], format: FormatEnum | None = ..., wrap_mode: WrapModeEnum | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /systems/{entry_id}``: Build and retrieve an atomistic structure file from data within an entry."""


class UploadsApi(RestGroup):
    def assign_doi(self, upload_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/action/assign-doi``: Assign a DOI to an upload"""
    def delete_upload(self, upload_id: str, /, *, wait_for_processing: bool | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``DELETE /uploads/{upload_id}``: Delete an upload"""
    def delete_upload_raw_path(self, upload_id: str, path: str, /, *, trigger_processing: bool | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``DELETE /uploads/{upload_id}/raw/{path}``: Delete the raw file or folder located at the specified path in the specified upload."""
    def get_command_examples(self, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadCommandExamplesResponse:
        """``GET /uploads/command-examples``: Get example commands for shell based uploads."""
    def get_upload(self, upload_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``GET /uploads/{upload_id}``: Get a specific upload"""
    def get_upload_bundle(self, upload_id: str, /, *, sink: Callable[[bytes], object], format: UploadTransferFormat | None = ..., include_raw_files: bool | None = ..., include_archive_files: bool | None = ..., include_datasets: bool | None = ..., include_schemas: bool | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /uploads/{upload_id}/bundle``: Gets an *upload bundle* for the specified upload."""
    def get_upload_bundle_export(self, upload_id: str, /, *, sink: Callable[[bytes], object], format: UploadTransferFormat | None = ..., include_raw_files: bool | None = ..., include_archive_files: bool | None = ..., include_datasets: bool | None = ..., include_schemas: bool | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /uploads/{upload_id}/export``: Exports the specified upload."""
    def get_upload_entries(self, upload_id: str, /, *, page_size: int | None = ..., order_by: str | None = ..., order: Direction | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryProcDataQueryResponse:
        """``GET /uploads/{upload_id}/entries``: Get the entries of the specific upload as a list"""
    def get_upload_entry(self, upload_id: str, entry_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryProcDataResponse:
        """``GET /uploads/{upload_id}/entries/{entry_id}``: Get a specific entry for a specific upload"""
    def get_upload_entry_archive(self, upload_id: str, entry_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryArchiveResponse:
        """``GET /uploads/{upload_id}/archive/{entry_id}``: Get the full archive for the given upload and entry."""
    def get_upload_entry_archive_mainfile(self, upload_id: str, mainfile: str, /, *, mainfile_key: str | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> EntryArchiveResponse:
        """``GET /uploads/{upload_id}/archive/mainfile/{mainfile}``: Get the full archive for the given upload and mainfile path."""
    def get_upload_raw(self, upload_id: str, /, *, sink: Callable[[bytes], object], validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /uploads/{upload_id}/raw``: Downloads the published upload .zip file with all the raw files of the upload."""
    def get_upload_raw_path(self, upload_id: str, path: str, /, *, sink: Callable[[bytes], object], offset: int | None = ..., length: int | None = ..., decompress: bool | None = ..., ignore_mime_type: bool | None = ..., compress: bool | None = ..., glob_pattern: str | None = ..., re_pattern: str | None = ..., include_files: Sequence[str] | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> int:
        """``GET /uploads/{upload_id}/raw/{path}``: Download the raw file or folder located at the specified path in the specified upload."""
    def get_upload_rawdir_path(self, upload_id: str, path: str, /, *, include_entry_info: bool | None = ..., page_size: int | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> RawDirResponse:
        """``GET /uploads/{upload_id}/rawdir/{path}``: Get the metadata for the raw file or folder located at the specified path in the specified upload."""
    def get_uploads(self, /, *, roles: Sequence[UploadRole] | None = ..., include_all: bool | None = ..., upload_id: Sequence[str] | None = ..., doi: Sequence[str] | None = ..., upload_name: Sequence[str] | None = ..., is_processing: bool | None = ..., is_published: bool | None = ..., process_status: str | None = ..., is_owned: bool | None = ..., page_size: int | None = ..., order_by: str | None = ..., order: Direction | None = ..., page_after_value: str | None = ..., page: int | None = ..., page_offset: int | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataQueryResponse:
        """``GET /uploads``: List uploads of authenticated user."""
    def post_upload(self, /, *, local_path: str | None = ..., example_upload_id: str | None = ..., file_name: str | None = ..., upload_name: str | None = ..., embargo_length: int | None = ..., publish_directly: bool | None = ..., auto_decompress: bool | None = ..., files: UploadFiles | None = ..., content: Iterable[bytes] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads``: Submit a new upload"""
    def post_upload_action_delete_entry_files(self, upload_id: str, /, *, body: DeleteEntryFilesRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/action/delete-entry-files``: Deletes the files of the entries specified by a query."""
    def post_upload_action_lift_embargo(self, upload_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/action/lift-embargo``: Lifts the embargo of an upload."""
    def post_upload_action_process(self, upload_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/action/process``: Manually triggers processing of an upload."""
    def post_upload_action_publish(self, upload_id: str, /, *, embargo_length: int | None = ..., to_central_nomad: bool | None = ..., wait_for_processing: bool | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/action/publish``: Publish an upload"""
    def post_upload_bundle(self, /, *, local_path: str | None = ..., format: UploadTransferFormat | None = ..., embargo_length: int | None = ..., include_raw_files: bool | None = ..., include_archive_files: bool | None = ..., include_datasets: bool | None = ..., include_bundle_info: bool | None = ..., keep_original_timestamps: bool | None = ..., set_from_oasis: bool | None = ..., trigger_processing: bool | None = ..., files: UploadFiles | None = ..., content: Iterable[bytes] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/bundle``: Posts an *upload bundle* to this NOMAD deployment."""
    def post_upload_bundle_import(self, /, *, local_path: str | None = ..., format: UploadTransferFormat | None = ..., embargo_length: int | None = ..., include_raw_files: bool | None = ..., include_archive_files: bool | None = ..., include_datasets: bool | None = ..., include_bundle_info: bool | None = ..., keep_original_timestamps: bool | None = ..., set_from_oasis: bool | None = ..., trigger_processing: bool | None = ..., files: UploadFiles | None = ..., content: Iterable[bytes] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/import``: Imports an upload to this NOMAD deployment."""
    def post_upload_edit(self, upload_id: str, /, *, body: MetadataEditRequest | Mapping[str, Any], wait_for_processing: bool | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/edit``: Updates the metadata of the specified upload."""
    def post_upload_included_entries(self, upload_id: str, /, *, body: IncludedEntriesEditRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> IncludedEntriesEditResponse:
        """``POST /uploads/{upload_id}/included-entries``: Updates the included entries query."""
    def post_upload_included_entries_validate(self, upload_id: str, /, *, body: IncludedEntriesValidateRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> ExtraEntriesValidateResponse:
        """``POST /uploads/{upload_id}/included-entries/validate``: Validate the included entries query."""
    def post_upload_raw_create_dir_path(self, upload_id: str, path: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/raw-create-dir/{path}``: Create a new empty directory with the specified path in the specified upload."""
    def put_upload_raw_path(self, upload_id: str, path: str, /, *, local_path: str | None = ..., file_name: str | None = ..., overwrite_if_exists: bool | None = ..., copy_or_move: str | None = ..., copy_or_move_source_path: str | None = ..., wait_for_processing: bool | None = ..., include_archive: bool | None = ..., entry_hash: str | None = ..., auto_decompress: bool | None = ..., trigger_processing: bool | None = ..., files: UploadFiles | None = ..., content: Iterable[bytes] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> PutRawFileResponse:
        """``PUT /uploads/{upload_id}/raw/{path}``: Upload a raw file to the specified path (directory) in the specified upload."""
    def stop_upload_processing(self, upload_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/action/stop-processing``: Stops the processing of the upload."""
    def transfer_upload(self, upload_id: str, /, *, body: UploadTransferRequest | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> UploadProcDataResponse:
        """``POST /uploads/{upload_id}/action/transfer``: Transfer upload to another NOMAD deployment."""


class UsersApi(RestGroup):
    def get_user(self, user_id: str, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> PublicUserInfo:
        """``GET /users/{user_id}``: Get existing users"""
    def get_users(self, /, *, prefix: str | None = ..., user_id: Sequence[str] | None = ..., username: Sequence[str] | None = ..., email: Sequence[str] | None = ..., max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> Users:
        """``GET /users``: Get existing users"""
    def invite_user(self, /, *, body: User | Mapping[str, Any], max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> User:
        """``PUT /users/invite``: Invite a new user"""
    def read_users_me(self, /, *, max_response_bytes: int | None = ..., validate: bool = ..., overall_timeout: float | None = ...) -> User:
        """``GET /users/me``: Get your account data"""


class RestApi(RestClient):
    actions: ActionsApi
    apps: AppsApi
    auth: AuthApi
    datasets: DatasetsApi
    entries: EntriesApi
    graph: GraphApi
    groups: GroupsApi
    info: InfoApi
    metainfo: MetainfoApi
    north: NorthApi
    notifications: NotificationsApi
    ownership_transfers: OwnershipTransfersApi
    schemas: SchemasApi
    suggestions: SuggestionsApi
    systems: SystemsApi
    uploads: UploadsApi
    users: UsersApi
