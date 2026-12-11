from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.and_ import And
    from ..models.criteria import Criteria
    from ..models.empty import Empty
    from ..models.included_entries_validate_request_query_type_6 import (
        IncludedEntriesValidateRequestQueryType6,
    )
    from ..models.metadata_pagination import MetadataPagination
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_ import Or


T = TypeVar("T", bound="IncludedEntriesValidateRequest")


@_attrs_define
class IncludedEntriesValidateRequest:
    query: (
        And
        | Criteria
        | Empty
        | IncludedEntriesValidateRequestQueryType6
        | Nested
        | Not
        | Or
    )
    """ A query can be a very simple list of parameters. Different parameters or values of the same parameter are
    combined
    with a logical **and**.
    The following query would search for all entries that are VASP calculations,
    contain *Na* **and** *Cl*, **and** are authored by *Stefano Curtarolo*
    **and** *Chris Wolverton*.
    ```json
    {
        "results.material.elements": ["Na", "Cl"],
        "results.method.simulation.program_name": "VASP",
        "authors": ["Stefano Curtarolo", "Chris Wolverton"]
    }
    ```

    A short cut to change the logical combination of values in a list, is to
    add a suffix to the quantity `:any`:
    ```json
    {
        "results.material.elements": ["Na", "Cl"],
        "results.method.simulation.program_name": "VASP",
        "authors:any": ["Stefano Curtarolo", "Chris Wolverton"]
    }
    ```

    Otherwise, you can also write complex logical combinations of parameters like this:
    ```json
    {
        "and": [
            {
                "or": [
                    {
                        "results.material.elements": ["Cl", "Na"]
                    },
                    {
                        "results.material.elements": ["H", "O"]
                    }
                ]
            },
            {
                "not": {
                    "results.material.symmetry.crystal_system": "cubic"
                }
            }
        ]
    }
    ```
    Other short-cut prefixes are `none:` and `any:` (the default).

    By default all quantity values have to **equal** the given values to match. For
    some values you can also use comparison operators like this:
    ```json
    {
        "upload_create_time": {
            "gt": "2020-01-01",
            "lt": "2020-08-01"
        },
        "results.properties.geometry_optimization.final_energy_difference": {
            "lte": 1.23e-18
        }
    }
    ```

    or shorter with suffixes:
    ```json
    {
        "upload_create_time:gt": "2020-01-01",
        "upload_create_time:lt": "2020-08-01",
        "results.properties.geometry_optimization.final_energy_difference:lte": 1.23e-18
    }
    ```

    The searchable quantities are a subset of the NOMAD Archive quantities defined
    in the NOMAD Metainfo. The searchable quantities also depend on the API endpoint.

    There is also an additional query parameter that you can use to formulate queries based
    on the optimade filter language:
    ```json
    {
        "optimade_filter": "nelements >= 2 AND elements HAS ALL 'Ti', 'O'"
    }
    ``` """
    pagination: MetadataPagination | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.metadata_pagination import MetadataPagination
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        query: dict[str, Any]
        if isinstance(self.query, And):
            query = self.query.to_dict()
        elif isinstance(self.query, Or):
            query = self.query.to_dict()
        elif isinstance(self.query, Not):
            query = self.query.to_dict()
        elif isinstance(self.query, Nested):
            query = self.query.to_dict()
        elif isinstance(self.query, Criteria):
            query = self.query.to_dict()
        elif isinstance(self.query, Empty):
            query = self.query.to_dict()
        else:
            query = self.query.to_dict()

        pagination: dict[str, Any] | None | Unset
        if isinstance(self.pagination, Unset):
            pagination = UNSET
        elif isinstance(self.pagination, MetadataPagination):
            pagination = self.pagination.to_dict()
        else:
            pagination = self.pagination

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "query": query,
            }
        )
        if pagination is not UNSET:
            field_dict["pagination"] = pagination

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.included_entries_validate_request_query_type_6 import (
            IncludedEntriesValidateRequestQueryType6,
        )
        from ..models.metadata_pagination import MetadataPagination
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        d = dict(src_dict)

        def _parse_query(
            data: object,
        ) -> (
            And
            | Criteria
            | Empty
            | IncludedEntriesValidateRequestQueryType6
            | Nested
            | Not
            | Or
        ):
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_0 = And.from_dict(data)

                return query_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_1 = Or.from_dict(data)

                return query_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_2 = Not.from_dict(data)

                return query_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_3 = Nested.from_dict(data)

                return query_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_4 = Criteria.from_dict(data)

                return query_type_4
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_5 = Empty.from_dict(data)

                return query_type_5
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            query_type_6 = IncludedEntriesValidateRequestQueryType6.from_dict(data)

            return query_type_6

        query = _parse_query(d.pop("query"))

        def _parse_pagination(data: object) -> MetadataPagination | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pagination_type_0 = MetadataPagination.from_dict(data)

                return pagination_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MetadataPagination | None | Unset, data)

        pagination = _parse_pagination(d.pop("pagination", UNSET))

        included_entries_validate_request = cls(
            query=query,
            pagination=pagination,
        )

        included_entries_validate_request.additional_properties = d
        return included_entries_validate_request

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
