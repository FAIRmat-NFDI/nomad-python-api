from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="StatisticsModel")


@_attrs_define
class StatisticsModel:
    n_calculations: int | None | Unset = UNSET
    """ Accumulated number of calculations, e.g. total energy calculations in the Archive """
    n_entries: int | None | Unset = UNSET
    """ Number of entries in NOMAD """
    n_materials: int | None | Unset = UNSET
    """ Number of materials in NOMAD """
    n_quantities: int | None | Unset = UNSET
    """ Accumulated number of quantities over all entries in the Archive """
    n_uploads: int | None | Unset = UNSET
    """ Number of uploads in NOMAD """
    public_data_size: int | None | Unset = UNSET
    """ Total size of public data (in bytes) in NOMAD """
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        n_calculations: int | None | Unset
        if isinstance(self.n_calculations, Unset):
            n_calculations = UNSET
        else:
            n_calculations = self.n_calculations

        n_entries: int | None | Unset
        if isinstance(self.n_entries, Unset):
            n_entries = UNSET
        else:
            n_entries = self.n_entries

        n_materials: int | None | Unset
        if isinstance(self.n_materials, Unset):
            n_materials = UNSET
        else:
            n_materials = self.n_materials

        n_quantities: int | None | Unset
        if isinstance(self.n_quantities, Unset):
            n_quantities = UNSET
        else:
            n_quantities = self.n_quantities

        n_uploads: int | None | Unset
        if isinstance(self.n_uploads, Unset):
            n_uploads = UNSET
        else:
            n_uploads = self.n_uploads

        public_data_size: int | None | Unset
        if isinstance(self.public_data_size, Unset):
            public_data_size = UNSET
        else:
            public_data_size = self.public_data_size

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if n_calculations is not UNSET:
            field_dict["n_calculations"] = n_calculations
        if n_entries is not UNSET:
            field_dict["n_entries"] = n_entries
        if n_materials is not UNSET:
            field_dict["n_materials"] = n_materials
        if n_quantities is not UNSET:
            field_dict["n_quantities"] = n_quantities
        if n_uploads is not UNSET:
            field_dict["n_uploads"] = n_uploads
        if public_data_size is not UNSET:
            field_dict["public_data_size"] = public_data_size

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_n_calculations(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        n_calculations = _parse_n_calculations(d.pop("n_calculations", UNSET))

        def _parse_n_entries(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        n_entries = _parse_n_entries(d.pop("n_entries", UNSET))

        def _parse_n_materials(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        n_materials = _parse_n_materials(d.pop("n_materials", UNSET))

        def _parse_n_quantities(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        n_quantities = _parse_n_quantities(d.pop("n_quantities", UNSET))

        def _parse_n_uploads(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        n_uploads = _parse_n_uploads(d.pop("n_uploads", UNSET))

        def _parse_public_data_size(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        public_data_size = _parse_public_data_size(d.pop("public_data_size", UNSET))

        statistics_model = cls(
            n_calculations=n_calculations,
            n_entries=n_entries,
            n_materials=n_materials,
            n_quantities=n_quantities,
            n_uploads=n_uploads,
            public_data_size=public_data_size,
        )

        statistics_model.additional_properties = d
        return statistics_model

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
