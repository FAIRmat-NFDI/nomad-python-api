"""Generated from NOMAD 2.0.1 by tools/codegen/generate.py. Do not edit."""

# ruff: noqa
# fmt: off
from __future__ import annotations

from datetime import datetime
from typing import Any

from ...data._archive import ArchiveReference, Section, SectionList
from ...units import Quantity
from .._definitions import QuantityDefinition as Q
from .._definitions import SectionDefinition as D
from .._definitions import SubSectionDefinition as S


class ArchiveSection(Section):
    """Base class for sections in a NOMAD archive. Provides a framework for custom section normalization via the `normalize` function."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.data.ArchiveSection",
        {},
        {},
        "Base class for sections in a NOMAD archive. Provides a framework for custom section normalization via the `normalize` function.",
    )

ArchiveSection._m_definition.cls = ArchiveSection


class Author(Section):
    """A person that is author of data in NOMAD or references by NOMAD."""

    __slots__ = ()
    affiliation: str
    affiliation_address: str
    email: str
    first_name: Any
    last_name: Any
    name: str
    _m_definition = D(
        "nomad.datamodel.data.Author",
        {"affiliation": Q("affiliation", "str", description="The name of the company and institutes the user identifies with"),
        "affiliation_address": Q("affiliation_address", "str", description="The address of the given affiliation"),
        "email": Q("email", "str"),
        "first_name": Q("first_name", "other", description="The users first name (including all other given names)"),
        "last_name": Q("last_name", "other", description="The users last name"),
        "name": Q("name", "str")},
        {},
        "A person that is author of data in NOMAD or references by NOMAD.",
    )

Author._m_definition.cls = Author


class EntryData(ArchiveSection):
    """An empty base section definition. This can be used to add new top-level sections to an entry."""

    __slots__ = ()
    _m_definition = D(
        "nomad.datamodel.data.EntryData",
        {},
        {},
        "An empty base section definition. This can be used to add new top-level sections to an entry.",
    )

EntryData._m_definition.cls = EntryData


class User(Author):
    """A NOMAD user. Typically a NOMAD user has a NOMAD account. The user related data is managed by NOMAD keycloak user-management system. Users are used to denote authors, reviewers, and owners of datasets."""

    __slots__ = ()
    created: datetime
    is_admin: bool
    is_oasis_admin: bool
    repo_user_id: str
    user_id: str
    username: str
    _m_definition = D(
        "nomad.datamodel.data.User",
        {"created": Q("created", "datetime", description="The time the account was created"),
        "is_admin": Q("is_admin", "bool", description="Bool that indicated, if the user is the admin"),
        "is_oasis_admin": Q("is_oasis_admin", "bool"),
        "repo_user_id": Q("repo_user_id", "str", description="Optional, legacy user id from the old NOMAD CoE repository."),
        "user_id": Q("user_id", "str", description="The unique, persistent keycloak UUID"),
        "username": Q("username", "str", description="The unique, persistent, user chosen username")},
        {},
        "A NOMAD user. Typically a NOMAD user has a NOMAD account. The user related data is managed by NOMAD keycloak user-management system. Users are used to denote authors, reviewers, and owners of datasets.",
    )

User._m_definition.cls = User
