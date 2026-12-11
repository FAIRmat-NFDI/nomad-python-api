from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.entry_metadata_edit_action_field import EntryMetadataEditActionField


T = TypeVar("T", bound="EntryMetadataEditActions")


@_attrs_define
class EntryMetadataEditActions:
    coauthor_groups: list[EntryMetadataEditActionField] | None | Unset = UNSET
    coauthors: list[EntryMetadataEditActionField] | None | Unset = UNSET
    comment: EntryMetadataEditActionField | None | Unset = UNSET
    datasets: list[EntryMetadataEditActionField] | None | Unset = UNSET
    description: EntryMetadataEditActionField | None | Unset = UNSET
    embargo_length: EntryMetadataEditActionField | None | Unset = UNSET
    entry_create_time: EntryMetadataEditActionField | None | Unset = UNSET
    external_db: EntryMetadataEditActionField | None | Unset = UNSET
    external_id: EntryMetadataEditActionField | None | Unset = UNSET
    license_: EntryMetadataEditActionField | None | Unset = UNSET
    main_author: EntryMetadataEditActionField | None | Unset = UNSET
    publish_time: EntryMetadataEditActionField | None | Unset = UNSET
    references: list[EntryMetadataEditActionField] | None | Unset = UNSET
    reviewer_groups: list[EntryMetadataEditActionField] | None | Unset = UNSET
    reviewers: list[EntryMetadataEditActionField] | None | Unset = UNSET
    upload_create_time: EntryMetadataEditActionField | None | Unset = UNSET
    upload_name: EntryMetadataEditActionField | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.entry_metadata_edit_action_field import (
            EntryMetadataEditActionField,
        )

        coauthor_groups: list[dict[str, Any]] | None | Unset
        if isinstance(self.coauthor_groups, Unset):
            coauthor_groups = UNSET
        elif isinstance(self.coauthor_groups, list):
            coauthor_groups = []
            for coauthor_groups_type_0_item_data in self.coauthor_groups:
                coauthor_groups_type_0_item = coauthor_groups_type_0_item_data.to_dict()
                coauthor_groups.append(coauthor_groups_type_0_item)

        else:
            coauthor_groups = self.coauthor_groups

        coauthors: list[dict[str, Any]] | None | Unset
        if isinstance(self.coauthors, Unset):
            coauthors = UNSET
        elif isinstance(self.coauthors, list):
            coauthors = []
            for coauthors_type_0_item_data in self.coauthors:
                coauthors_type_0_item = coauthors_type_0_item_data.to_dict()
                coauthors.append(coauthors_type_0_item)

        else:
            coauthors = self.coauthors

        comment: dict[str, Any] | None | Unset
        if isinstance(self.comment, Unset):
            comment = UNSET
        elif isinstance(self.comment, EntryMetadataEditActionField):
            comment = self.comment.to_dict()
        else:
            comment = self.comment

        datasets: list[dict[str, Any]] | None | Unset
        if isinstance(self.datasets, Unset):
            datasets = UNSET
        elif isinstance(self.datasets, list):
            datasets = []
            for datasets_type_0_item_data in self.datasets:
                datasets_type_0_item = datasets_type_0_item_data.to_dict()
                datasets.append(datasets_type_0_item)

        else:
            datasets = self.datasets

        description: dict[str, Any] | None | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        elif isinstance(self.description, EntryMetadataEditActionField):
            description = self.description.to_dict()
        else:
            description = self.description

        embargo_length: dict[str, Any] | None | Unset
        if isinstance(self.embargo_length, Unset):
            embargo_length = UNSET
        elif isinstance(self.embargo_length, EntryMetadataEditActionField):
            embargo_length = self.embargo_length.to_dict()
        else:
            embargo_length = self.embargo_length

        entry_create_time: dict[str, Any] | None | Unset
        if isinstance(self.entry_create_time, Unset):
            entry_create_time = UNSET
        elif isinstance(self.entry_create_time, EntryMetadataEditActionField):
            entry_create_time = self.entry_create_time.to_dict()
        else:
            entry_create_time = self.entry_create_time

        external_db: dict[str, Any] | None | Unset
        if isinstance(self.external_db, Unset):
            external_db = UNSET
        elif isinstance(self.external_db, EntryMetadataEditActionField):
            external_db = self.external_db.to_dict()
        else:
            external_db = self.external_db

        external_id: dict[str, Any] | None | Unset
        if isinstance(self.external_id, Unset):
            external_id = UNSET
        elif isinstance(self.external_id, EntryMetadataEditActionField):
            external_id = self.external_id.to_dict()
        else:
            external_id = self.external_id

        license_: dict[str, Any] | None | Unset
        if isinstance(self.license_, Unset):
            license_ = UNSET
        elif isinstance(self.license_, EntryMetadataEditActionField):
            license_ = self.license_.to_dict()
        else:
            license_ = self.license_

        main_author: dict[str, Any] | None | Unset
        if isinstance(self.main_author, Unset):
            main_author = UNSET
        elif isinstance(self.main_author, EntryMetadataEditActionField):
            main_author = self.main_author.to_dict()
        else:
            main_author = self.main_author

        publish_time: dict[str, Any] | None | Unset
        if isinstance(self.publish_time, Unset):
            publish_time = UNSET
        elif isinstance(self.publish_time, EntryMetadataEditActionField):
            publish_time = self.publish_time.to_dict()
        else:
            publish_time = self.publish_time

        references: list[dict[str, Any]] | None | Unset
        if isinstance(self.references, Unset):
            references = UNSET
        elif isinstance(self.references, list):
            references = []
            for references_type_0_item_data in self.references:
                references_type_0_item = references_type_0_item_data.to_dict()
                references.append(references_type_0_item)

        else:
            references = self.references

        reviewer_groups: list[dict[str, Any]] | None | Unset
        if isinstance(self.reviewer_groups, Unset):
            reviewer_groups = UNSET
        elif isinstance(self.reviewer_groups, list):
            reviewer_groups = []
            for reviewer_groups_type_0_item_data in self.reviewer_groups:
                reviewer_groups_type_0_item = reviewer_groups_type_0_item_data.to_dict()
                reviewer_groups.append(reviewer_groups_type_0_item)

        else:
            reviewer_groups = self.reviewer_groups

        reviewers: list[dict[str, Any]] | None | Unset
        if isinstance(self.reviewers, Unset):
            reviewers = UNSET
        elif isinstance(self.reviewers, list):
            reviewers = []
            for reviewers_type_0_item_data in self.reviewers:
                reviewers_type_0_item = reviewers_type_0_item_data.to_dict()
                reviewers.append(reviewers_type_0_item)

        else:
            reviewers = self.reviewers

        upload_create_time: dict[str, Any] | None | Unset
        if isinstance(self.upload_create_time, Unset):
            upload_create_time = UNSET
        elif isinstance(self.upload_create_time, EntryMetadataEditActionField):
            upload_create_time = self.upload_create_time.to_dict()
        else:
            upload_create_time = self.upload_create_time

        upload_name: dict[str, Any] | None | Unset
        if isinstance(self.upload_name, Unset):
            upload_name = UNSET
        elif isinstance(self.upload_name, EntryMetadataEditActionField):
            upload_name = self.upload_name.to_dict()
        else:
            upload_name = self.upload_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if coauthor_groups is not UNSET:
            field_dict["coauthor_groups"] = coauthor_groups
        if coauthors is not UNSET:
            field_dict["coauthors"] = coauthors
        if comment is not UNSET:
            field_dict["comment"] = comment
        if datasets is not UNSET:
            field_dict["datasets"] = datasets
        if description is not UNSET:
            field_dict["description"] = description
        if embargo_length is not UNSET:
            field_dict["embargo_length"] = embargo_length
        if entry_create_time is not UNSET:
            field_dict["entry_create_time"] = entry_create_time
        if external_db is not UNSET:
            field_dict["external_db"] = external_db
        if external_id is not UNSET:
            field_dict["external_id"] = external_id
        if license_ is not UNSET:
            field_dict["license"] = license_
        if main_author is not UNSET:
            field_dict["main_author"] = main_author
        if publish_time is not UNSET:
            field_dict["publish_time"] = publish_time
        if references is not UNSET:
            field_dict["references"] = references
        if reviewer_groups is not UNSET:
            field_dict["reviewer_groups"] = reviewer_groups
        if reviewers is not UNSET:
            field_dict["reviewers"] = reviewers
        if upload_create_time is not UNSET:
            field_dict["upload_create_time"] = upload_create_time
        if upload_name is not UNSET:
            field_dict["upload_name"] = upload_name

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.entry_metadata_edit_action_field import (
            EntryMetadataEditActionField,
        )

        d = dict(src_dict)

        def _parse_coauthor_groups(
            data: object,
        ) -> list[EntryMetadataEditActionField] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                coauthor_groups_type_0 = []
                _coauthor_groups_type_0 = data
                for coauthor_groups_type_0_item_data in _coauthor_groups_type_0:
                    coauthor_groups_type_0_item = (
                        EntryMetadataEditActionField.from_dict(
                            coauthor_groups_type_0_item_data
                        )
                    )

                    coauthor_groups_type_0.append(coauthor_groups_type_0_item)

                return coauthor_groups_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryMetadataEditActionField] | None | Unset, data)

        coauthor_groups = _parse_coauthor_groups(d.pop("coauthor_groups", UNSET))

        def _parse_coauthors(
            data: object,
        ) -> list[EntryMetadataEditActionField] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                coauthors_type_0 = []
                _coauthors_type_0 = data
                for coauthors_type_0_item_data in _coauthors_type_0:
                    coauthors_type_0_item = EntryMetadataEditActionField.from_dict(
                        coauthors_type_0_item_data
                    )

                    coauthors_type_0.append(coauthors_type_0_item)

                return coauthors_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryMetadataEditActionField] | None | Unset, data)

        coauthors = _parse_coauthors(d.pop("coauthors", UNSET))

        def _parse_comment(data: object) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                comment_type_0 = EntryMetadataEditActionField.from_dict(data)

                return comment_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        comment = _parse_comment(d.pop("comment", UNSET))

        def _parse_datasets(
            data: object,
        ) -> list[EntryMetadataEditActionField] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                datasets_type_0 = []
                _datasets_type_0 = data
                for datasets_type_0_item_data in _datasets_type_0:
                    datasets_type_0_item = EntryMetadataEditActionField.from_dict(
                        datasets_type_0_item_data
                    )

                    datasets_type_0.append(datasets_type_0_item)

                return datasets_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryMetadataEditActionField] | None | Unset, data)

        datasets = _parse_datasets(d.pop("datasets", UNSET))

        def _parse_description(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                description_type_0 = EntryMetadataEditActionField.from_dict(data)

                return description_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_embargo_length(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                embargo_length_type_0 = EntryMetadataEditActionField.from_dict(data)

                return embargo_length_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        embargo_length = _parse_embargo_length(d.pop("embargo_length", UNSET))

        def _parse_entry_create_time(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                entry_create_time_type_0 = EntryMetadataEditActionField.from_dict(data)

                return entry_create_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        entry_create_time = _parse_entry_create_time(d.pop("entry_create_time", UNSET))

        def _parse_external_db(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                external_db_type_0 = EntryMetadataEditActionField.from_dict(data)

                return external_db_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        external_db = _parse_external_db(d.pop("external_db", UNSET))

        def _parse_external_id(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                external_id_type_0 = EntryMetadataEditActionField.from_dict(data)

                return external_id_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        external_id = _parse_external_id(d.pop("external_id", UNSET))

        def _parse_license_(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                license_type_0 = EntryMetadataEditActionField.from_dict(data)

                return license_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        license_ = _parse_license_(d.pop("license", UNSET))

        def _parse_main_author(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                main_author_type_0 = EntryMetadataEditActionField.from_dict(data)

                return main_author_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        main_author = _parse_main_author(d.pop("main_author", UNSET))

        def _parse_publish_time(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                publish_time_type_0 = EntryMetadataEditActionField.from_dict(data)

                return publish_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        publish_time = _parse_publish_time(d.pop("publish_time", UNSET))

        def _parse_references(
            data: object,
        ) -> list[EntryMetadataEditActionField] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                references_type_0 = []
                _references_type_0 = data
                for references_type_0_item_data in _references_type_0:
                    references_type_0_item = EntryMetadataEditActionField.from_dict(
                        references_type_0_item_data
                    )

                    references_type_0.append(references_type_0_item)

                return references_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryMetadataEditActionField] | None | Unset, data)

        references = _parse_references(d.pop("references", UNSET))

        def _parse_reviewer_groups(
            data: object,
        ) -> list[EntryMetadataEditActionField] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                reviewer_groups_type_0 = []
                _reviewer_groups_type_0 = data
                for reviewer_groups_type_0_item_data in _reviewer_groups_type_0:
                    reviewer_groups_type_0_item = (
                        EntryMetadataEditActionField.from_dict(
                            reviewer_groups_type_0_item_data
                        )
                    )

                    reviewer_groups_type_0.append(reviewer_groups_type_0_item)

                return reviewer_groups_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryMetadataEditActionField] | None | Unset, data)

        reviewer_groups = _parse_reviewer_groups(d.pop("reviewer_groups", UNSET))

        def _parse_reviewers(
            data: object,
        ) -> list[EntryMetadataEditActionField] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                reviewers_type_0 = []
                _reviewers_type_0 = data
                for reviewers_type_0_item_data in _reviewers_type_0:
                    reviewers_type_0_item = EntryMetadataEditActionField.from_dict(
                        reviewers_type_0_item_data
                    )

                    reviewers_type_0.append(reviewers_type_0_item)

                return reviewers_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EntryMetadataEditActionField] | None | Unset, data)

        reviewers = _parse_reviewers(d.pop("reviewers", UNSET))

        def _parse_upload_create_time(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                upload_create_time_type_0 = EntryMetadataEditActionField.from_dict(data)

                return upload_create_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        upload_create_time = _parse_upload_create_time(
            d.pop("upload_create_time", UNSET)
        )

        def _parse_upload_name(
            data: object,
        ) -> EntryMetadataEditActionField | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                upload_name_type_0 = EntryMetadataEditActionField.from_dict(data)

                return upload_name_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EntryMetadataEditActionField | None | Unset, data)

        upload_name = _parse_upload_name(d.pop("upload_name", UNSET))

        entry_metadata_edit_actions = cls(
            coauthor_groups=coauthor_groups,
            coauthors=coauthors,
            comment=comment,
            datasets=datasets,
            description=description,
            embargo_length=embargo_length,
            entry_create_time=entry_create_time,
            external_db=external_db,
            external_id=external_id,
            license_=license_,
            main_author=main_author,
            publish_time=publish_time,
            references=references,
            reviewer_groups=reviewer_groups,
            reviewers=reviewers,
            upload_create_time=upload_create_time,
            upload_name=upload_name,
        )

        entry_metadata_edit_actions.additional_properties = d
        return entry_metadata_edit_actions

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
