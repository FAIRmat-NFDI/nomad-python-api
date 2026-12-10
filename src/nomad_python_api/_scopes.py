from enum import Enum


class Scope(str, Enum):
    """NOMAD permission names used by this SDK.

    Each value is written as ``resource:action`` and matches a scope that NOMAD
    2.0.1 declares on its API routes.
    """

    USERS_READ = "users:read"
    USERS_INVITE = "users:invite"
    GROUPS_READ = "groups:read"
    GROUPS_WRITE = "groups:write"
    GROUPS_DELETE = "groups:delete"
    UPLOADS_READ = "uploads:read"
    UPLOADS_WRITE = "uploads:write"
    UPLOADS_PROCESS = "uploads:process"
    UPLOADS_PUBLISH = "uploads:publish"
    UPLOADS_ASSIGN_DOI = "uploads:assign_doi"
    UPLOADS_EXPORT = "uploads:export"
    UPLOADS_IMPORT = "uploads:import"
    ENTRIES_READ = "entries:read"
    ENTRIES_WRITE = "entries:write"
    DATASETS_READ = "datasets:read"
    DATASETS_WRITE = "datasets:write"
    DATASETS_DELETE = "datasets:delete"
    DATASETS_ASSIGN_DOI = "datasets:assign_doi"
    METAINFO_READ = "metainfo:read"
    SCHEMAS_READ = "schemas:read"
    INFO_READ = "info:read"
    APPS_READ = "apps:read"
    SUGGESTIONS_READ = "suggestions:read"
    SYSTEMS_READ = "systems:read"
    GRAPH_READ = "graph:read"
    TOKENS_CREATE = "tokens:create"
    TOKENS_READ = "tokens:read"
    TOKENS_DELETE = "tokens:delete"
    ACTIONS_READ = "actions:read"
    ACTIONS_RUN = "actions:run"
    NORTH_READ = "north:read"
    NORTH_RUN = "north:run"

    @property
    def resource(self) -> str:
        """Return the resource part, such as ``uploads``."""
        return self.value.split(":", 1)[0]

    @property
    def action(self) -> str:
        """Return the action part, such as ``read``."""
        return self.value.split(":", 1)[1]
