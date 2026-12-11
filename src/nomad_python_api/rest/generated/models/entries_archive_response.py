from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.owner import Owner, check_owner
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.and_ import And
    from ..models.criteria import Criteria
    from ..models.empty import Empty
    from ..models.entries_archive_response_query_type_6 import (
        EntriesArchiveResponseQueryType6,
    )
    from ..models.entries_archive_response_required_type_1 import (
        EntriesArchiveResponseRequiredType1,
    )
    from ..models.entry_archive import EntryArchive
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_ import Or
    from ..models.pagination_response import PaginationResponse


T = TypeVar("T", bound="EntriesArchiveResponse")


@_attrs_define
class EntriesArchiveResponse:
    data: list[EntryArchive] | None | Unset = UNSET
    owner: None | Owner | Unset = "public"
    pagination: PaginationResponse | Unset = UNSET
    query: (
        And
        | Criteria
        | Empty
        | EntriesArchiveResponseQueryType6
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
    required: EntriesArchiveResponseRequiredType1 | None | str | Unset = "*"
    """ The `required` part allows you to specify what parts of the requested archives
    should be returned. The NOMAD Archive is a hierarchical data format and
    you can *require* certain branches (i.e. *sections*) in the hierarchy.
    By specifying certain sections with specific contents or all contents (via
    the directive `"*"`), you can determine what sections and what quantities should
    be returned. The default is the whole archive, i.e., `"*"`.

    For example to specify that you are only interested in the `metadata`
    use:

    ```json
    {
        "metadata": "*"
    }
    ```

    Or to only get the `energy_total` from each individual entry, use:
    ```json
    {
        "run": {
            "configuration": {
                "energy": "*"
            }
        }
    }
    ```

    You can also request certain parts of a list, e.g. the last calculation:
    ```json
    {
        "run": {
            "calculation[-1]": "*"
        }
    }
    ```

    These required specifications are also very useful to get workflow results.
    This works because we can use references (e.g. workflow to final result calculation)
    and the API will resolve these references and return the respective data.
    For example just the total energy value and reduced formula from the resulting
    calculation:
    ```json
    {
        "workflow": {
            "calculation_result_ref": {
                "energy": "*",
                "system_ref": {
                    "value": {
                        "chemical_composition": "*"
                    }
                }
            }
        }
    }
    ```

    You can also resolve all references in a branch with the `include-resolved`
    directive. This will resolve all references in the branch, and also all references
    in referenced sections:
    ```json
    {
        "workflow":
            "calculation_result_ref": "include-resolved"
        }
    }
    ```

    By default, the targets of "resolved" references are added to the archive at
    their original hierarchy positions.
    This means, all references are still references, but they are resolvable within
    the returned data, since they targets are now part of the data. Another option
    is to add
    `"resolve-inplace": true` to the root of required. Here, the reference targets will
    replace the references:
    ```json
    {
        "resolve-inplace": true,
        "workflow":
            "calculation_result_ref": "include-resolved"
        }
    }
    ``` """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.entries_archive_response_query_type_6 import (
            EntriesArchiveResponseQueryType6,
        )
        from ..models.entries_archive_response_required_type_1 import (
            EntriesArchiveResponseRequiredType1,
        )
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        data: list[dict[str, Any]] | None | Unset
        if isinstance(self.data, Unset):
            data = UNSET
        elif isinstance(self.data, list):
            data = []
            for data_type_0_item_data in self.data:
                data_type_0_item = data_type_0_item_data.to_dict()
                data.append(data_type_0_item)

        else:
            data = self.data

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
        elif isinstance(self.query, EntriesArchiveResponseQueryType6):
            query = self.query.to_dict()
        else:
            query = self.query

        required: dict[str, Any] | None | str | Unset
        if isinstance(self.required, Unset):
            required = UNSET
        elif isinstance(self.required, EntriesArchiveResponseRequiredType1):
            required = self.required.to_dict()
        else:
            required = self.required

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if data is not UNSET:
            field_dict["data"] = data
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
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.entries_archive_response_query_type_6 import (
            EntriesArchiveResponseQueryType6,
        )
        from ..models.entries_archive_response_required_type_1 import (
            EntriesArchiveResponseRequiredType1,
        )
        from ..models.entry_archive import EntryArchive
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or
        from ..models.pagination_response import PaginationResponse

        d = dict(src_dict)

        def _parse_data(data: object) -> list[EntryArchive] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                data_type_0 = []
                _data_type_0 = data
                for data_type_0_item_data in _data_type_0:
                    data_type_0_item = EntryArchive.from_dict(data_type_0_item_data)

                    data_type_0.append(data_type_0_item)

                return data_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryArchive] | None | Unset, data)

        data = _parse_data(d.pop("data", UNSET))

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
            | EntriesArchiveResponseQueryType6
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
                query_type_6 = EntriesArchiveResponseQueryType6.from_dict(data)

                return query_type_6
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                And
                | Criteria
                | Empty
                | EntriesArchiveResponseQueryType6
                | Nested
                | None
                | Not
                | Or
                | Unset,
                data,
            )

        query = _parse_query(d.pop("query", UNSET))

        def _parse_required(
            data: object,
        ) -> EntriesArchiveResponseRequiredType1 | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                required_type_1 = EntriesArchiveResponseRequiredType1.from_dict(data)

                return required_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntriesArchiveResponseRequiredType1 | None | str | Unset, data)

        required = _parse_required(d.pop("required", UNSET))

        entries_archive_response = cls(
            data=data,
            owner=owner,
            pagination=pagination,
            query=query,
            required=required,
        )

        entries_archive_response.additional_properties = d
        return entries_archive_response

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
