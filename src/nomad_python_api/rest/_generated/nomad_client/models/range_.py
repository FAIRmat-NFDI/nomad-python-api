from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from dateutil.parser import isoparse

from ..types import UNSET, Unset

T = TypeVar("T", bound="Range")


@_attrs_define
class Range:
    """Represents a finite range which can have open or closed ends. Supports
    several datatypes that have a well-defined comparison operator.

    """

    gt: datetime.datetime | float | int | None | str | Unset = UNSET
    gte: datetime.datetime | float | int | None | str | Unset = UNSET
    lt: datetime.datetime | float | int | None | str | Unset = UNSET
    lte: datetime.datetime | float | int | None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        gt: float | int | None | str | Unset
        if isinstance(self.gt, Unset):
            gt = UNSET
        elif isinstance(self.gt, datetime.datetime):
            gt = self.gt.isoformat()
        else:
            gt = self.gt

        gte: float | int | None | str | Unset
        if isinstance(self.gte, Unset):
            gte = UNSET
        elif isinstance(self.gte, datetime.datetime):
            gte = self.gte.isoformat()
        else:
            gte = self.gte

        lt: float | int | None | str | Unset
        if isinstance(self.lt, Unset):
            lt = UNSET
        elif isinstance(self.lt, datetime.datetime):
            lt = self.lt.isoformat()
        else:
            lt = self.lt

        lte: float | int | None | str | Unset
        if isinstance(self.lte, Unset):
            lte = UNSET
        elif isinstance(self.lte, datetime.datetime):
            lte = self.lte.isoformat()
        else:
            lte = self.lte

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if gt is not UNSET:
            field_dict["gt"] = gt
        if gte is not UNSET:
            field_dict["gte"] = gte
        if lt is not UNSET:
            field_dict["lt"] = lt
        if lte is not UNSET:
            field_dict["lte"] = lte

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_gt(
            data: object,
        ) -> datetime.datetime | float | int | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                gt_type_3 = isoparse(data)

                return gt_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | float | int | None | str | Unset, data)

        gt = _parse_gt(d.pop("gt", UNSET))

        def _parse_gte(
            data: object,
        ) -> datetime.datetime | float | int | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                gte_type_3 = isoparse(data)

                return gte_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | float | int | None | str | Unset, data)

        gte = _parse_gte(d.pop("gte", UNSET))

        def _parse_lt(
            data: object,
        ) -> datetime.datetime | float | int | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                lt_type_3 = isoparse(data)

                return lt_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | float | int | None | str | Unset, data)

        lt = _parse_lt(d.pop("lt", UNSET))

        def _parse_lte(
            data: object,
        ) -> datetime.datetime | float | int | None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                lte_type_3 = isoparse(data)

                return lte_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | float | int | None | str | Unset, data)

        lte = _parse_lte(d.pop("lte", UNSET))

        range_ = cls(
            gt=gt,
            gte=gte,
            lt=lt,
            lte=lte,
        )

        return range_
