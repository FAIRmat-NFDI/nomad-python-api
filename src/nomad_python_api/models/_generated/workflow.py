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
from . import data as _data


class Task(_data.ArchiveSection):
    """Instances of Task are used to represent an activity that happened during workflow execution and that was acting on inputs to produce outputs."""

    __slots__ = ()
    name: str
    section: ArchiveReference
    inputs: SectionList
    outputs: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.workflow.Task",
        {"name": Q("name", "str", description="A name of the task. Will be used as a label for the input or output in workflow representations."),
        "section": Q("section", "reference", description="A reference to the section this task is composed of.")},
        {"inputs": S("inputs", "nomad.datamodel.metainfo.workflow.Link", True),
        "outputs": S("outputs", "nomad.datamodel.metainfo.workflow.Link", True)},
        "Instances of Task are used to represent an activity that happened during workflow execution and that was acting on inputs to produce outputs.",
    )

Task._m_definition.cls = Task


class Workflow(Task, _data.EntryData):
    """Instances of Workflow are used to represent a set of Tasks that connect input and output data objects to produce a provenance graph for those data."""

    __slots__ = ()
    tasks: SectionList
    _m_definition = D(
        "nomad.datamodel.metainfo.workflow.Workflow",
        {},
        {"tasks": S("tasks", "nomad.datamodel.metainfo.workflow.Task", True)},
        "Instances of Workflow are used to represent a set of Tasks that connect input and output data objects to produce a provenance graph for those data.",
    )

Workflow._m_definition.cls = Workflow


class Link(_data.ArchiveSection):
    """Instances of Link are used to represent either a single input or single output of a Task. Using a separate section for links allows to put additional information (e.g. a name) on an input or output."""

    __slots__ = ()
    name: str
    section: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.workflow.Link",
        {"name": Q("name", "str", description="Name of the link. Will be used as a label for the input or output in workflow representations."),
        "section": Q("section", "reference", description="A reference to the section that contains the actual input or output data.")},
        {},
        "Instances of Link are used to represent either a single input or single output of a Task. Using a separate section for links allows to put additional information (e.g. a name) on an input or output.",
    )

Link._m_definition.cls = Link


class TaskReference(Task):
    """A proxy section that can be used to compose a workflow of tasks that are contained in a different entry or workflow."""

    __slots__ = ()
    task: ArchiveReference
    _m_definition = D(
        "nomad.datamodel.metainfo.workflow.TaskReference",
        {"task": Q("task", "reference", description="A reference to the task that this section is a proxy for.")},
        {},
        "A proxy section that can be used to compose a workflow of tasks that are contained in a different entry or workflow.",
    )

TaskReference._m_definition.cls = TaskReference
