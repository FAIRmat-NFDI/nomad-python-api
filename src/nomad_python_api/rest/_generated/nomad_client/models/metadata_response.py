from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.owner import Owner, check_owner
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.and_ import And
    from ..models.code_response import CodeResponse
    from ..models.criteria import Criteria
    from ..models.empty import Empty
    from ..models.metadata_required import MetadataRequired
    from ..models.metadata_response_aggregations_type_0 import (
        MetadataResponseAggregationsType0,
    )
    from ..models.metadata_response_data_item import MetadataResponseDataItem
    from ..models.metadata_response_query_type_6 import MetadataResponseQueryType6
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_ import Or
    from ..models.pagination_response import PaginationResponse


T = TypeVar("T", bound="MetadataResponse")


@_attrs_define
class MetadataResponse:
    aggregations: MetadataResponseAggregationsType0 | None | Unset = UNSET
    code: CodeResponse | None | Unset = UNSET
    data: list[MetadataResponseDataItem] | Unset = UNSET
    """ The entries data as a list. Each item is a dictionary with the metadata for each
    entry. """
    es_query: Any | Unset = UNSET
    """ The elasticsearch query that was used to retrieve the results. """
    owner: None | Owner | Unset = "public"
    pagination: PaginationResponse | Unset = UNSET
    query: (
        And
        | Criteria
        | Empty
        | MetadataResponseQueryType6
        | Nested
        | None
        | Not
        | Or
        | Unset
    ) = UNSET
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
    required: MetadataRequired | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.code_response import CodeResponse
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.metadata_required import MetadataRequired
        from ..models.metadata_response_aggregations_type_0 import (
            MetadataResponseAggregationsType0,
        )
        from ..models.metadata_response_query_type_6 import MetadataResponseQueryType6
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        aggregations: dict[str, Any] | None | Unset
        if isinstance(self.aggregations, Unset):
            aggregations = UNSET
        elif isinstance(self.aggregations, MetadataResponseAggregationsType0):
            aggregations = self.aggregations.to_dict()
        else:
            aggregations = self.aggregations

        code: dict[str, Any] | None | Unset
        if isinstance(self.code, Unset):
            code = UNSET
        elif isinstance(self.code, CodeResponse):
            code = self.code.to_dict()
        else:
            code = self.code

        data: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.data, Unset):
            data = []
            for data_item_data in self.data:
                data_item = data_item_data.to_dict()
                data.append(data_item)

        es_query = self.es_query

        owner: None | str | Unset
        if isinstance(self.owner, Unset):
            owner = UNSET
        elif isinstance(self.owner, str):
            owner = self.owner
        else:
            owner = self.owner

        pagination: dict[str, Any] | Unset = UNSET
        if not isinstance(self.pagination, Unset):
            pagination = self.pagination.to_dict()

        query: dict[str, Any] | None | Unset
        if isinstance(self.query, Unset):
            query = UNSET
        elif isinstance(self.query, And):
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
        elif isinstance(self.query, MetadataResponseQueryType6):
            query = self.query.to_dict()
        else:
            query = self.query

        required: dict[str, Any] | None | Unset
        if isinstance(self.required, Unset):
            required = UNSET
        elif isinstance(self.required, MetadataRequired):
            required = self.required.to_dict()
        else:
            required = self.required

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if aggregations is not UNSET:
            field_dict["aggregations"] = aggregations
        if code is not UNSET:
            field_dict["code"] = code
        if data is not UNSET:
            field_dict["data"] = data
        if es_query is not UNSET:
            field_dict["es_query"] = es_query
        if owner is not UNSET:
            field_dict["owner"] = owner
        if pagination is not UNSET:
            field_dict["pagination"] = pagination
        if query is not UNSET:
            field_dict["query"] = query
        if required is not UNSET:
            field_dict["required"] = required

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_ import And
        from ..models.code_response import CodeResponse
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.metadata_required import MetadataRequired
        from ..models.metadata_response_aggregations_type_0 import (
            MetadataResponseAggregationsType0,
        )
        from ..models.metadata_response_data_item import MetadataResponseDataItem
        from ..models.metadata_response_query_type_6 import MetadataResponseQueryType6
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or
        from ..models.pagination_response import PaginationResponse

        d = dict(src_dict)

        def _parse_aggregations(
            data: object,
        ) -> MetadataResponseAggregationsType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                aggregations_type_0 = MetadataResponseAggregationsType0.from_dict(data)

                return aggregations_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MetadataResponseAggregationsType0 | None | Unset, data)

        aggregations = _parse_aggregations(d.pop("aggregations", UNSET))

        def _parse_code(data: object) -> CodeResponse | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                code_type_0 = CodeResponse.from_dict(data)

                return code_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(CodeResponse | None | Unset, data)

        code = _parse_code(d.pop("code", UNSET))

        _data = d.pop("data", UNSET)
        data: list[MetadataResponseDataItem] | Unset = UNSET
        if _data is not UNSET:
            data = []
            for data_item_data in _data:
                data_item = MetadataResponseDataItem.from_dict(data_item_data)

                data.append(data_item)

        es_query = d.pop("es_query", UNSET)

        def _parse_owner(data: object) -> None | Owner | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                owner_type_0 = check_owner(data)

                return owner_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Owner | Unset, data)

        owner = _parse_owner(d.pop("owner", UNSET))

        _pagination = d.pop("pagination", UNSET)
        pagination: PaginationResponse | Unset
        if isinstance(_pagination, Unset):
            pagination = UNSET
        else:
            pagination = PaginationResponse.from_dict(_pagination)

        def _parse_query(
            data: object,
        ) -> (
            And
            | Criteria
            | Empty
            | MetadataResponseQueryType6
            | Nested
            | None
            | Not
            | Or
            | Unset
        ):
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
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
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                query_type_6 = MetadataResponseQueryType6.from_dict(data)

                return query_type_6
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                And
                | Criteria
                | Empty
                | MetadataResponseQueryType6
                | Nested
                | None
                | Not
                | Or
                | Unset,
                data,
            )

        query = _parse_query(d.pop("query", UNSET))

        def _parse_required(data: object) -> MetadataRequired | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                required_type_0 = MetadataRequired.from_dict(data)

                return required_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MetadataRequired | None | Unset, data)

        required = _parse_required(d.pop("required", UNSET))

        metadata_response = cls(
            aggregations=aggregations,
            code=code,
            data=data,
            es_query=es_query,
            owner=owner,
            pagination=pagination,
            query=query,
            required=required,
        )

        metadata_response.additional_properties = d
        return metadata_response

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
