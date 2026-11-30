"""REST-aligned dataset operations (``client.datasets``)."""

from ._models import Dataset, DatasetPage
from ._operations import DatasetOperations

__all__ = ["Dataset", "DatasetOperations", "DatasetPage"]
