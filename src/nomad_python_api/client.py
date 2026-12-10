"""``NomadClient``: one credential, one deployment, every feature of the SDK.

Features are created on first use, so importing the SDK and constructing a client stay fast;
NOMAD's own model classes load only when a feature that returns them is first used.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from os import PathLike
from threading import RLock
from types import TracebackType
from typing import TYPE_CHECKING, Any, TypeVar

from httpx import Client as HttpClient

from ._core.http import ConnectionLimits, NetworkTimeouts, NomadTransport, RequestPipeline, RetryPolicy
from ._scopes import Scope

if TYPE_CHECKING:
    from .data import Data
    from .datasets import DatasetOperations
    from .entries import EntryOperations
    from .identity import AnonymousCredential, BearerTokenCredential, BrowserCredential, PasswordCredential
    from .identity.directory import IdentityOperations
    from .info import InfoOperations
    from .metainfo import MetainfoOperations
    from .ownership import OwnershipTransferOperations
    from .raw import RawOperations
    from .rest._generated.api import RestApi
    from .uploads import UploadOperations

T = TypeVar("T")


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
            endpoint=credential._endpoint, credential=credential, enforced_scopes=enforced_scopes,
            ca_bundle=ca_bundle, pool_limits=pool_limits, timeouts=timeouts, retry_policy=retry_policy,
            transport=transport, http_client=http_client,
        )
        self._features: dict[str, Any] = {}
        self._lock = RLock()                    # one instance per feature, also across threads

    def _feature(self, name: str, make: Callable[[], T]) -> T:
        feature = self._features.get(name)
        if feature is None:
            with self._lock:
                feature = self._features.get(name)
                if feature is None:
                    feature = self._features[name] = make()
        return feature                          # type: ignore[no-any-return]

    @property
    def identity(self) -> IdentityOperations:
        """Operations on the identity associated with this credential."""
        from .identity.directory import IdentityOperations
        return self._feature("identity", lambda: IdentityOperations(self._pipeline, self.ownership_transfers))

    @property
    def ownership_transfers(self) -> OwnershipTransferOperations:
        """Create, discover, and respond to ownership transfers."""
        from .ownership import OwnershipTransferOperations
        return self._feature("ownership", lambda: OwnershipTransferOperations(self._pipeline))

    @property
    def data(self) -> Data:
        """Connected typed data objects: projects, entries, archives, schemas, queries."""
        from .data import Data
        return self._feature("data", lambda: Data._make(self))   # one identity map per client

    @property
    def rest(self) -> RestApi:
        """Every NOMAD REST route as a typed call (``client.rest.datasets.get_dataset("…")``),
        generated from nomad-lab's own routes and returning NOMAD's own models."""
        from .rest import RestClient
        return self._feature("rest", lambda: RestClient(self._pipeline))  # type: ignore[return-value]

    @property
    def uploads(self) -> UploadOperations:
        """REST-aligned upload (project) operations: ``/uploads``."""
        from .uploads import UploadOperations
        return self._feature("uploads", lambda: UploadOperations(self._pipeline))

    @property
    def raw(self) -> RawOperations:
        """REST-aligned raw-file operations: ``/uploads/{upload_id}/raw…``."""
        from .raw import RawOperations
        return self._feature("raw", lambda: RawOperations(self._pipeline))

    @property
    def entries(self) -> EntryOperations:
        """REST-aligned entry, metadata, and archive operations: ``/entries``."""
        from .entries import EntryOperations
        return self._feature("entries", lambda: EntryOperations(self._pipeline))

    @property
    def datasets(self) -> DatasetOperations:
        """REST-aligned dataset operations: ``/datasets``."""
        from .datasets import DatasetOperations
        return self._feature("datasets", lambda: DatasetOperations(self._pipeline))

    @property
    def metainfo(self) -> MetainfoOperations:
        """REST-aligned schema-definition lookups: ``/metainfo``."""
        from .metainfo import MetainfoOperations
        return self._feature("metainfo", lambda: MetainfoOperations(self._pipeline))

    @property
    def info(self) -> InfoOperations:
        """REST-aligned deployment information: ``/info``."""
        from .info import InfoOperations
        return self._feature("info", lambda: InfoOperations(self._pipeline))

    @property
    def enforced_scopes(self) -> frozenset[Scope] | None:
        """Return the immutable local policy, or None for no local restriction."""
        return self._pipeline.enforced_scopes

    def close(self) -> None:
        """Close the client and any HTTP connections it owns."""
        self._pipeline.close()

    def __enter__(self) -> NomadClient:
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc_value: BaseException | None,
                 traceback: TracebackType | None) -> None:
        self.close()

    def __reduce_ex__(self, protocol: int) -> object:
        raise TypeError("NOMAD clients cannot be pickled. Construct one in the worker.")
