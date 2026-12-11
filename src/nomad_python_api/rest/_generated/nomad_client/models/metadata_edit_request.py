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
    from ..models.metadata_edit_actions import MetadataEditActions
    from ..models.metadata_edit_request_entries_type_0 import (
        MetadataEditRequestEntriesType0,
    )
    from ..models.metadata_edit_request_query_type_6 import (
        MetadataEditRequestQueryType6,
    )
    from ..models.nested import Nested
    from ..models.not_ import Not
    from ..models.or_ import Or


T = TypeVar("T", bound="MetadataEditRequest")


@_attrs_define
class MetadataEditRequest:
    """Defines a request to edit metadata."""

    entries: MetadataEditRequestEntriesType0 | None | Unset = UNSET
    """ An optional dictionary, specifying metadata to set on individual entries. The field
    `entries_metadata_key` defines which type of key is used in the dictionary to identify
    the entries. Note, only quantities defined on the entry level can be set using this method. """
    entries_key: None | str | Unset = "entry_id"
    """ Defines which type of key is used in `entries_metadata`. Default is `entry_id`. """
    metadata: MetadataEditActions | None | Unset = UNSET
    """ Metadata to set, on the upload and/or selected entries. """
    owner: None | Owner | Unset = "public"
    query: (
        And
        | Criteria
        | Empty
        | MetadataEditRequestQueryType6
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
    verify_only: bool | None | Unset = False
    """ Do not execute the request, just verifies it and provides detailed feedback on
    encountered errors etc. """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.metadata_edit_actions import MetadataEditActions
        from ..models.metadata_edit_request_entries_type_0 import (
            MetadataEditRequestEntriesType0,
        )
        from ..models.metadata_edit_request_query_type_6 import (
            MetadataEditRequestQueryType6,
        )
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        entries: dict[str, Any] | None | Unset
        if isinstance(self.entries, Unset):
            entries = UNSET
        elif isinstance(self.entries, MetadataEditRequestEntriesType0):
            entries = self.entries.to_dict()
        else:
            entries = self.entries

        entries_key: None | str | Unset
        if isinstance(self.entries_key, Unset):
            entries_key = UNSET
        else:
            entries_key = self.entries_key

        metadata: dict[str, Any] | None | Unset
        if isinstance(self.metadata, Unset):
            metadata = UNSET
        elif isinstance(self.metadata, MetadataEditActions):
            metadata = self.metadata.to_dict()
        else:
            metadata = self.metadata

        owner: None | str | Unset
        if isinstance(self.owner, Unset):
            owner = UNSET
        elif isinstance(self.owner, str):
            owner = self.owner
        else:
            owner = self.owner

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
        elif isinstance(self.query, MetadataEditRequestQueryType6):
            query = self.query.to_dict()
        else:
            query = self.query

        verify_only: bool | None | Unset
        if isinstance(self.verify_only, Unset):
            verify_only = UNSET
        else:
            verify_only = self.verify_only

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if entries is not UNSET:
            field_dict["entries"] = entries
        if entries_key is not UNSET:
            field_dict["entries_key"] = entries_key
        if metadata is not UNSET:
            field_dict["metadata"] = metadata
        if owner is not UNSET:
            field_dict["owner"] = owner
        if query is not UNSET:
            field_dict["query"] = query
        if verify_only is not UNSET:
            field_dict["verify_only"] = verify_only

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.and_ import And
        from ..models.criteria import Criteria
        from ..models.empty import Empty
        from ..models.metadata_edit_actions import MetadataEditActions
        from ..models.metadata_edit_request_entries_type_0 import (
            MetadataEditRequestEntriesType0,
        )
        from ..models.metadata_edit_request_query_type_6 import (
            MetadataEditRequestQueryType6,
        )
        from ..models.nested import Nested
        from ..models.not_ import Not
        from ..models.or_ import Or

        d = dict(src_dict)

        def _parse_entries(
            data: object,
        ) -> MetadataEditRequestEntriesType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                entries_type_0 = MetadataEditRequestEntriesType0.from_dict(data)

                return entries_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MetadataEditRequestEntriesType0 | None | Unset, data)

        entries = _parse_entries(d.pop("entries", UNSET))

        def _parse_entries_key(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        entries_key = _parse_entries_key(d.pop("entries_key", UNSET))

        def _parse_metadata(data: object) -> MetadataEditActions | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                metadata_type_0 = MetadataEditActions.from_dict(data)

                return metadata_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MetadataEditActions | None | Unset, data)

        metadata = _parse_metadata(d.pop("metadata", UNSET))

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

        def _parse_query(
            data: object,
        ) -> (
            And
            | Criteria
            | Empty
            | MetadataEditRequestQueryType6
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
                query_type_6 = MetadataEditRequestQueryType6.from_dict(data)

                return query_type_6
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                And
                | Criteria
                | Empty
                | MetadataEditRequestQueryType6
                | Nested
                | None
                | Not
                | Or
                | Unset,
                data,
            )

        query = _parse_query(d.pop("query", UNSET))

        def _parse_verify_only(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        verify_only = _parse_verify_only(d.pop("verify_only", UNSET))

        metadata_edit_request = cls(
            entries=entries,
            entries_key=entries_key,
            metadata=metadata,
            owner=owner,
            query=query,
            verify_only=verify_only,
        )

        metadata_edit_request.additional_properties = d
        return metadata_edit_request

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
