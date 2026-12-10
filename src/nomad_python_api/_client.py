from __future__ import annotations

from collections.abc import Iterable
from threading import Lock
from os import PathLike
from types import TracebackType
from typing import TYPE_CHECKING
from httpx import Client as HttpClient

from ._core._pipeline import RequestPipeline
from ._core._transport import NomadTransport
from ._network import ConnectionLimits, NetworkTimeouts, RetryPolicy
from ._scopes import Scope
from .identity import AnonymousCredential, BearerTokenCredential, BrowserCredential, PasswordCredential
from .identity._operations import IdentityOperations
from .ownership import OwnershipTransferOperations
from .datasets import DatasetOperations
from .entries import EntryOperations
from .info import InfoOperations
from .metainfo import MetainfoOperations
from .raw import RawOperations
from .uploads import UploadOperations

if TYPE_CHECKING:
    from .data import Data
    from .rest import RestClient
    from .rest._generated.api import RestApi

class NomadClient:
    """Use a bearer credential to call a NOMAD deployment.

    Args:
        credential: The credential whose bound API endpoint selects the deployment.
        enforced_scopes: Optional local limit on the operations the client attempts. It is
            checked before any token or HTTP request and never changes what the token grants.
        ca_bundle: Optional PEM CA bundle for a deployment using a private CA.
        pool_limits: Optional limits for the client's API connection pool.
        timeouts: Optional per-phase timeouts for the client's API requests.
        retry_policy: Optional bounded retry policy for reads and other operations
            that the SDK explicitly marks safe to replay. Writes are never retried.
        transport: Optional caller-owned NOMAD connection pool.
        http_client: Optional trusted, caller-owned synchronous HTTPX client.
    """

    def __init__(
        self,
        *,
        credential: BearerTokenCredential | BrowserCredential | PasswordCredential | AnonymousCredential,
        enforced_scopes: Iterable[Scope] | None = None,
        ca_bundle: str | PathLike[str] | None = None,
        pool_limits: ConnectionLimits | None = None,
        timeouts: NetworkTimeouts | None = None,
        retry_policy: RetryPolicy | None = None,
        transport: NomadTransport | None = None,
        http_client: HttpClient | None = None,
    ) -> None:
        self._pipeline = RequestPipeline(
            endpoint=credential._endpoint,
            credential=credential,
            enforced_scopes=enforced_scopes,
            ca_bundle=ca_bundle,
            pool_limits=pool_limits,
            timeouts=timeouts,
            retry_policy=retry_policy,
            transport=transport,
            http_client=http_client,
        )
        self._ownership_transfers = OwnershipTransferOperations(self._pipeline)
        self._identity = IdentityOperations(self._pipeline, self._ownership_transfers)
        self._uploads = UploadOperations(self._pipeline)
        self._raw = RawOperations(self._pipeline)
        self._entries = EntryOperations(self._pipeline)
        self._datasets = DatasetOperations(self._pipeline)
        self._metainfo = MetainfoOperations(self._pipeline)
        self._info = InfoOperations(self._pipeline)
        self._data: Data | None = None
        self._data_lock = Lock()
        self._rest: RestClient | None = None

    @property
    def identity(self) -> IdentityOperations:
        """Operations on the identity associated with this credential."""
        return self._identity

    @property
    def ownership_transfers(self) -> OwnershipTransferOperations:
        """Create, discover, and respond to ownership transfers."""
        return self._ownership_transfers

    @property
    def data(self) -> Data:
        """Connected typed data objects (requires ``nomad-python-api[core]`` or ``[data]``)."""
        data = self._data
        if data is not None:
            return data
        try:
            from nomad import metainfo as _nomad_metainfo  # noqa: F401
        except ImportError as exc:
            from .exceptions import MissingOptionalDependencyError

            raise MissingOptionalDependencyError("client.data", "core") from exc
        from .data import Data

        with self._data_lock:                   # one Data (and one identity map) per client, also across threads
            if self._data is None:
                self._data = Data._make(self)
            return self._data

    @property
    def rest(self) -> RestApi:
        """Every NOMAD REST route as a typed call (``client.rest.datasets.get_dataset("…")``),
        generated from nomad-lab's own routes and returning NOMAD's own models."""
        if self._rest is None:
            from .rest import RestClient

            with self._data_lock:
                if self._rest is None:
                    self._rest = RestClient(self._pipeline)
        return self._rest                       # type: ignore[return-value]  # RestApi is its typed view

    @property
    def uploads(self) -> UploadOperations:
        """REST-aligned upload (project) operations: ``/uploads``."""
        return self._uploads

    @property
    def raw(self) -> RawOperations:
        """REST-aligned raw-file operations: ``/uploads/{upload_id}/raw…``."""
        return self._raw

    @property
    def entries(self) -> EntryOperations:
        """REST-aligned entry, metadata, and archive operations: ``/entries``."""
        return self._entries

    @property
    def datasets(self) -> DatasetOperations:
        """REST-aligned dataset operations: ``/datasets``."""
        return self._datasets

    @property
    def metainfo(self) -> MetainfoOperations:
        """REST-aligned schema-definition lookups: ``/metainfo``."""
        return self._metainfo

    @property
    def info(self) -> InfoOperations:
        """REST-aligned deployment information: ``/info``."""
        return self._info

    @property
    def enforced_scopes(self) -> frozenset[Scope] | None:
        """Return the immutable local policy, or None for no local restriction."""
        return self._pipeline.enforced_scopes

    def close(self) -> None:
        """Close the client and any HTTP connections it owns."""
        self._pipeline.close()

    def __enter__(self) -> NomadClient:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def __reduce_ex__(self, protocol: int) -> object:
        raise TypeError("NOMAD clients cannot be pickled. Construct one in the worker.")
