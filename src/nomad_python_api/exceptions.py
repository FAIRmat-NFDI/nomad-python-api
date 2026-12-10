"""Exceptions raised by the NOMAD SDK."""

from ._scopes import Scope

__all__ = [
    "AmbiguousUserError",
    "AuthorizationError",
    "BrowserAuthenticationError",
    "ClientAuthenticationError",
    "CredentialEndpointMismatchError",
    "DataWriteOutcomeUnknownError",
    "DataModelMismatchError",
    "DatasetNotFoundError",
    "DatasetRequestError",
    "DefinitionNotFoundError",
    "DeploymentVersionWarning",
    "SchemaNotFoundError",
    "EntryNotFoundError",
    "EntryRequestError",
    "GroupNotFoundError",
    "HttpResponseError",
    "IdentityWriteOutcomeUnknownError",
    "InvalidResponseError",
    "MissingOptionalDependencyError",
    "NomadError",
    "OwnershipTransferNotFoundError",
    "OwnershipTransferNotPendingError",
    "OwnershipTransferRequestError",
    "OwnershipTransferOutcomeUnknownError",
    "PatNotFoundError",
    "PatRequestError",
    "PatWriteOutcomeUnknownError",
    "PasswordAuthenticationError",
    "PoolTimeoutError",
    "ProcessingTimeoutError",
    "RawFileNotFoundError",
    "RateLimitError",
    "ReauthenticationRequiredError",
    "ModelNotInstalledError",
    "PluginNotInstalledError",
    "SchemaNotStoredError",
    "SchemaBindingConflictError",
    "ProcessingFailedError",
    "SchemaMismatchError",
    "UntypedDataWarning",
    "ScopeNotAllowedError",
    "ScopeNotGrantedError",
    "TransportError",
    "UploadNotFoundError",
    "UploadRequestError",
    "UserNotFoundError",
]


class NomadError(Exception):
    """Base class for SDK request failures."""


class MissingOptionalDependencyError(NomadError, ImportError):
    """An optional SDK feature was used without installing its dependencies."""

    def __init__(self, feature: str, extra: str) -> None:
        self.feature = feature
        self.extra = extra
        hint = (" (NOMAD's foundation only), or \"nomad-python-api[data]\" for NOMAD's concepts and "
                "Central's simulation schemas" if extra == "core" else "")
        super().__init__(
            f"{feature} requires the optional {extra!r} dependencies. "
            f"Install them with: pip install \"nomad-python-api[{extra}]\"{hint}"
        )


class ScopeNotAllowedError(NomadError):
    """The client's local policy blocked the operation before HTTP."""

    def __init__(self, operation: str, missing_scopes: frozenset[Scope]) -> None:
        self.operation = operation
        self.missing_scopes = missing_scopes
        scope_names = ", ".join(sorted(scope.value for scope in missing_scopes))
        super().__init__(f"{operation} requires scopes outside this client's policy: {scope_names}." if scope_names
                         else f"{operation} declares no scope, so a client with enforced scopes does not send it.")


class ScopeNotGrantedError(NomadError):
    """The credential's known token grants lack a required scope, so no request was sent."""

    def __init__(self, operation: str, missing_scopes: frozenset[Scope]) -> None:
        self.operation = operation
        self.missing_scopes = missing_scopes
        scope_names = ", ".join(sorted(scope.value for scope in missing_scopes))
        super().__init__(
            f"{operation} requires scopes the credential's token was not granted: {scope_names}."
        )


class CredentialEndpointMismatchError(NomadError):
    """The supplied credential is bound to a different deployment."""


class BrowserAuthenticationError(NomadError):
    """Interactive sign-in or communication with the identity service failed."""


class ReauthenticationRequiredError(BrowserAuthenticationError):
    """The caller must start a new interactive sign-in."""


class PasswordAuthenticationError(NomadError):
    """NOMAD password sign-in or token acquisition failed."""


class HttpResponseError(NomadError):
    """NOMAD returned an unsuccessful or unexpected status."""

    def __init__(self, operation: str, status_code: int, *, guidance: str | None = None) -> None:
        self.operation = operation
        self.status_code = status_code
        super().__init__(f"{operation} failed with HTTP {status_code}. {guidance or self._guidance}")

    _guidance = "Check the operation and deployment."


class ClientAuthenticationError(HttpResponseError):
    """NOMAD rejected authentication with HTTP 401."""

    _guidance = "Check the token and its issuing deployment."


class AuthorizationError(HttpResponseError):
    """NOMAD refused access with HTTP 403."""

    _guidance = "Check the token's scopes and the account's resource access."


class RateLimitError(HttpResponseError):
    """NOMAD throttled the request with HTTP 429."""

    _guidance = "Wait before issuing another request."


class TransportError(NomadError):
    """A connection, timeout, or other HTTP transport failure occurred."""


class PoolTimeoutError(TransportError):
    """An API request timed out waiting for a connection before it was sent."""


class InvalidResponseError(NomadError):
    """The response could not be safely interpreted as the expected model."""


class PatRequestError(HttpResponseError):
    """NOMAD rejected the PAT request or the state of its target."""


class PatNotFoundError(HttpResponseError):
    """NOMAD could not find a PAT accessible to the caller."""

    _guidance = "Check the PAT ID, account, and deployment."


class UserNotFoundError(NomadError):
    """The exact user lookup returned no accessible user."""


class AmbiguousUserError(NomadError):
    """The exact selector matched more than one user."""


class GroupNotFoundError(HttpResponseError):
    """NOMAD could not find an accessible group."""

    _guidance = "Check the group ID, account, and deployment."


class OwnershipTransferRequestError(HttpResponseError):
    """NOMAD rejected an ownership-transfer request or target state."""


class OwnershipTransferNotFoundError(HttpResponseError):
    """NOMAD could not find an ownership transfer accessible to the caller."""

    _guidance = "Check the transfer ID, resource type, account, and deployment."


class OwnershipTransferNotPendingError(OwnershipTransferRequestError):
    """The ownership transfer is no longer pending."""


class OwnershipTransferOutcomeUnknownError(NomadError):
    """An ownership-transfer write may have taken effect."""

    def __init__(self, operation: str, status_code: int | None = None) -> None:
        self.operation = operation
        self.status_code = status_code
        super().__init__(
            f"The outcome of {operation} is unknown. Refresh the transfer and resource before another write."
        )


class IdentityWriteOutcomeUnknownError(NomadError):
    """A user or group write may have taken effect."""

    def __init__(self, operation: str, status_code: int | None = None) -> None:
        self.operation = operation
        self.status_code = status_code
        super().__init__(f"The outcome of {operation} is unknown. Verify server state before another write.")


class PatWriteOutcomeUnknownError(NomadError):
    """A PAT write may have taken effect before its outcome could be confirmed."""

    def __init__(
        self, operation: str, status_code: int | None = None, *, guidance: str | None = None
    ) -> None:
        self.operation = operation
        self.status_code = status_code
        super().__init__(
            f"The outcome of {operation} is unknown. "
            f"{guidance or 'Check your PATs in NOMAD before retrying.'}"
        )


class UploadNotFoundError(HttpResponseError):
    """NOMAD could not find an upload (project) accessible to the caller."""

    _guidance = "Check the upload ID, account, and deployment."


class UploadRequestError(HttpResponseError):
    """NOMAD rejected the upload request or the upload's current state."""

    _guidance = "Check the upload's state: it may be processing, published, or not yet processed."


class DataWriteOutcomeUnknownError(NomadError):
    """A data write may have taken effect before its outcome could be confirmed."""

    def __init__(self, operation: str, status_code: int | None = None) -> None:
        self.operation = operation
        self.status_code = status_code
        super().__init__(
            f"The outcome of {operation} is unknown. Refresh the upload and check its state before another write."
        )


class DataModelMismatchError(NomadError, TypeError):
    """An entry's native data section is not the model requested by the caller."""

    def __init__(self, expected: str, actual: str | None) -> None:
        self.expected = expected
        self.actual = actual
        found = actual or "an untyped mapping"
        super().__init__(
            f"Expected entry data compatible with {expected}, but NOMAD returned {found}. "
            "Install and import the deployment's matching schema plugin before reading the entry."
        )


class ProcessingTimeoutError(NomadError, TimeoutError):
    """Processing did not finish within the wait time; it continues on the server."""

    def __init__(self, upload_id: str, last: object) -> None:
        self.upload_id = upload_id
        self.last = last
        super().__init__(
            f"Upload {upload_id} is still processing. Processing continues on NOMAD; wait again later."
        )


class RawFileNotFoundError(HttpResponseError):
    """NOMAD could not find the raw file or folder in the upload."""

    _guidance = "Check the upload ID and the path inside the upload."


class EntryNotFoundError(HttpResponseError):
    """NOMAD could not find an entry accessible to the caller."""

    _guidance = "Check the entry ID, account, and deployment. Unpublished entries need a suitable owner setting."


class EntryRequestError(HttpResponseError):
    """NOMAD rejected the entry query or edit."""

    _guidance = "Check the query, the required sections, and the edit fields."


class DatasetNotFoundError(HttpResponseError):
    """NOMAD could not find a dataset accessible to the caller."""

    _guidance = "Check the dataset ID, account, and deployment."


class DatasetRequestError(HttpResponseError):
    """NOMAD rejected the dataset request, e.g. a duplicate name or a dataset with a DOI."""

    _guidance = "Check the dataset's name, entries, and state: a dataset with a DOI cannot be deleted."


class DefinitionNotFoundError(HttpResponseError):
    """NOMAD has no stored schema package containing the section definition."""

    _guidance = "Check the 40-character section definition ID."


class SchemaNotFoundError(DefinitionNotFoundError):
    """The deployment has no installed section definition with this class name."""

    _guidance = "Check the full class name; the deployment may not have the plugin installed (deployment.plugins)."


class ModelNotInstalledError(NomadError, AttributeError):
    """Typed access to data whose model is not available here (plugin not installed, schema not readable).

    The data stays readable by key (``entry.data["peaks"]``) and path (``entry.at("#/data/peaks")``);
    ``fixes`` says how to get the model. Subclasses ``AttributeError``, so ``hasattr`` and
    ``getattr(..., default)`` behave as usual.
    """

    def __init__(self, where: str, model: str | None, attribute: str | None, fixes: list[str]) -> None:
        self.where, self.model, self.attribute, self.fixes = where, model, attribute, fixes
        what = f"{model}, whose model is not available here" if model else "a section whose model is not available here"
        access = f" (.{attribute})" if attribute else ""
        lines = [f"{where} is {what}, so typed access{access} is not possible."]
        lines += [f"  {fix}" for fix in fixes]
        lines.append(f"  Read it untyped: entry.at(\"#{where}\"), keys like [\"name\"], or .raw for dot access.")
        super().__init__("\n".join(lines))


class PluginNotInstalledError(NomadError, AttributeError):
    """A plugin named in ``plugins.<name>`` (or by data) is not installed in this Python environment."""

    def __init__(self, plugin: str, fixes: list[str]) -> None:
        self.plugin, self.fixes = plugin, fixes
        lines = [f"The plugin {plugin!r} is not installed here."] + [f"  {fix}" for fix in fixes]
        super().__init__("\n".join(lines))


class SchemaNotStoredError(NomadError, ValueError):
    """The schema for data you are writing is not available on the deployment.

    A class defined in your script or notebook is unknown to NOMAD until it is stored as a
    schema file, and a plugin class is unknown when the deployment does not run the plugin.
    ``options`` lists what to do.
    """

    def __init__(self, name: str, reason: str, options: list[str]) -> None:
        self.name, self.reason, self.options = name, reason, options
        lines = [f"{name}: {reason}"] + [f"  - {option}" for option in options]
        super().__init__("\n".join(lines))


class ProcessingFailedError(NomadError):
    """NOMAD could not process a file the SDK wrote (a schema, an entry, or saved changes).

    ``errors`` are NOMAD's own messages. The file stays in the project so it can be
    inspected, fixed, or deleted.
    """

    def __init__(self, mainfile: str, entry_id: str | None, errors: list[str]) -> None:
        self.mainfile = mainfile
        self.entry_id = entry_id
        self.errors = errors
        detail = "; ".join(errors) if errors else "no details reported"
        super().__init__(f"NOMAD could not process {mainfile}: {detail}")


class SchemaMismatchError(NomadError, TypeError):
    """A class in your ``schemas.py`` does not match the schema NOMAD has for it."""

    def __init__(self, name: str, problems: list[str]) -> None:
        self.name = name
        self.problems = problems
        super().__init__(f"{name} does not match its schema in NOMAD: " + "; ".join(problems))


class SchemaBindingConflictError(NomadError, TypeError):
    """An entry's data is already read as one class, and ``schema=`` names another for the same stored schema.

    Both classes match the stored schema (otherwise it would be ``SchemaMismatchError``), but one
    entry's data is one object of one class at a time. Switching silently would detach the
    object you already hold, or lose unsaved changes. ``options`` lists what to do.
    """

    def __init__(self, entry_id: str, bound: str, requested: str, schema: str | None, unsaved: bool,
                 options: list[str]) -> None:
        self.entry_id, self.bound, self.requested = entry_id, bound, requested
        self.schema, self.unsaved, self.options = schema, unsaved, options
        why = "it has unsaved changes" if unsaved else "the object you already hold would be detached"
        lines = [f"Entry {entry_id}: its data is read as {bound}; schema={requested} names the same stored "
                 f"schema{f' ({schema})' if schema else ''} with another class, and {why}. Choose:"]
        super().__init__("\n".join(lines + [f"  - {option}" for option in options]))


class UntypedDataWarning(UserWarning):
    """Data names a class that is not installed locally, so it is read without its typed class.

    Issued once per class and client. Install the plugin distribution that provides
    the class (``deployment.compatibility()`` lists them) and import it.
    """


class DeploymentVersionWarning(UserWarning):
    """The deployment runs another NOMAD release line (major.minor) than the installed nomad-lab.

    Issued once per client, on the first archive read after ``/info`` was read.
    """
