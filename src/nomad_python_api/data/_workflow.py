"""Workflow graphs: follow ``workflow2.tasks`` across entries and projects, level by level."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Generic, TypeVar

from nomad.metainfo import MProxy

from ..exceptions import AuthorizationError, EntryNotFoundError, RawFileNotFoundError

if TYPE_CHECKING:
    from ._archive import ArchiveReference, Section
    from ._entry import Entry
    from ._project import Project

_UNREADABLE = (EntryNotFoundError, AuthorizationError, RawFileNotFoundError)
_TargetT = TypeVar("_TargetT")
_UNRESOLVED = object()


@dataclass
class WorkflowNode:
    """A workflow, or a task whose workflow could not be followed.

    ``state`` is ``"ok"``, ``"inaccessible"`` (the entry cannot be read), ``"truncated"``
    (deeper than ``max_depth``), ``"cycle"`` (the workflow contains itself), or
    ``"repeated"`` (already shown elsewhere in the graph, not expanded again).
    """

    key: str
    name: str
    kind: str
    entry_id: str | None
    depth: int
    state: str = "ok"
    section: Section | None = field(default=None, repr=False)
    children: list[WorkflowNode] = field(default_factory=list, repr=False)
    inputs: list[tuple[str, str]] = field(default_factory=list, repr=False)
    outputs: list[tuple[str, str]] = field(default_factory=list, repr=False)


@dataclass
class WorkflowGraph:
    """The tasks below a workflow. ``print(graph)`` shows a tree; ``to_mermaid()`` a diagram."""

    root: WorkflowNode
    nodes: dict[str, WorkflowNode]
    requests: int = 0
    truncated: bool = False

    def walk(self) -> list[WorkflowNode]:
        """Every node, depth first, as printed."""
        found: list[WorkflowNode] = []

        def visit(node: WorkflowNode) -> None:
            found.append(node)
            for child in node.children:
                visit(child)

        visit(self.root)
        return found

    @property
    def problems(self) -> list[WorkflowNode]:
        """Nodes that were not followed: inaccessible, truncated, cycles, and repeats."""
        return [node for node in self.walk() if node.state != "ok"]

    def __str__(self) -> str:
        lines = []
        for node in self.walk():
            note = "" if node.state == "ok" else f"  [{node.state}]"
            where = f", {node.entry_id}" if node.entry_id else ""
            lines.append("  " * node.depth + f"{node.name} ({node.kind}{where}){note}")
        return "\n".join(lines)

    def to_mermaid(self) -> str:
        """A Mermaid flowchart of the tasks and their inputs and outputs."""
        ids: dict[str, str] = {}

        def node_id(key: str) -> str:
            return ids.setdefault(key, f"n{len(ids)}")

        lines = ["flowchart LR"]
        for node in self.walk():
            label = f"{node.name}<br/>{node.kind}" + (f"<br/>[{node.state}]" if node.state != "ok" else "")
            lines.append(f'    {node_id(node.key)}["{_quote(label)}"]')
            for child in node.children:
                lines.append(f"    {node_id(node.key)} --> {node_id(child.key)}")
            for name, target in node.inputs:
                lines.append(f'    {node_id("data:" + target)}(["{_quote(name)}"]) -.-> {node_id(node.key)}')
            for name, target in node.outputs:
                lines.append(f'    {node_id(node.key)} -.-> {node_id("data:" + target)}(["{_quote(name)}"])')
        return "\n".join(dict.fromkeys(lines))

    def __repr__(self) -> str:
        suffix = ", truncated" if self.truncated else ""
        return f"<WorkflowGraph {self.root.name!r}: {len(self.walk())} nodes, {len(self.problems)} not followed{suffix}>"


class WorkflowOverview:
    """A bounded project-level overview using only metadata and ``workflow2``."""

    def __init__(self, project: Project, *, page_size: int = 20) -> None:
        if type(page_size) is not int or page_size < 1:
            raise ValueError("page_size must be a positive integer.")
        self.project = project
        self.page_size = page_size

    def lines(self) -> list[str]:
        lines: list[str] = []
        for entry in self.project.entries.prefetch("workflow2", page_size=self.page_size):
            try:
                workflow = entry.workflow2
            except AttributeError:
                continue
            if workflow is None:
                continue
            names = [task.name or "task" for task in getattr(workflow, "tasks", None) or []]
            lines.append(f"{workflow.name or entry.id}: " + " -> ".join(names) if names else workflow.name or entry.id)
        return lines

    def to_text(self) -> str:
        """Render one compact line per workflow without loading calculation data."""
        return "\n".join(self.lines())

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-safe summary without native archive payloads."""
        return {"project_id": self.project.id, "workflows": self.lines()}

    def to_mermaid(self) -> str:
        """Render the summary as a compact Mermaid flowchart."""
        lines = ["flowchart LR"]
        for index, text in enumerate(self.lines()):
            parts = [part.strip() for part in text.split(" -> ")]
            for position, part in enumerate(parts):
                lines.append(f'    n{index}_{position}["{_quote(part)}"]')
                if position:
                    lines.append(f"    n{index}_{position - 1} --> n{index}_{position}")
        return "\n".join(dict.fromkeys(lines))

    def __str__(self) -> str:
        return self.to_text()


class LinkView(Generic[_TargetT]):
    """Contextual view over a workflow link and its lazily resolvable target."""

    def __init__(self, entry: Entry, native: Any) -> None:
        self.entry = entry
        self.project = entry.project
        self.native = native
        self._resolved: Any = _UNRESOLVED

    @property
    def name(self) -> str:
        return getattr(self.native, "name", None) or "link"

    def resolve(self) -> _TargetT:
        """Resolve the link through NOMAD's native proxy context."""
        if self._resolved is not _UNRESOLVED:
            return self._resolved
        target = getattr(self.native, "section", None)
        resolver = getattr(target, "m_proxy_resolve", None)
        self._resolved = resolver() if callable(resolver) else target
        return self._resolved

    @property
    def target(self) -> _TargetT:
        """The lazily resolved native target; first access may perform I/O."""
        return self.resolve()


class TaskView:
    """Contextual view over one native workflow task; the native object stays authoritative."""

    def __init__(self, entry: Entry, native: Any, workflow: WorkflowView | None = None) -> None:
        self.entry = entry
        self.project = entry.project
        self.native = native
        self.workflow = workflow

    @property
    def name(self) -> str:
        return getattr(self.native, "name", None) or "task"

    @property
    def inputs(self) -> list[LinkView[Any]]:
        return [LinkView(self.entry, link) for link in getattr(self.native, "inputs", None) or []]

    @property
    def outputs(self) -> list[LinkView[Any]]:
        return [LinkView(self.entry, link) for link in getattr(self.native, "outputs", None) or []]

    @property
    def predecessors(self) -> list[TaskView]:
        return [] if self.workflow is None else self.workflow.predecessors(self)

    @property
    def successors(self) -> list[TaskView]:
        return [] if self.workflow is None else self.workflow.successors(self)


class WorkflowView:
    """Contextual OO facade over a native ``workflow2`` section."""

    def __init__(self, entry: Entry, native: Any) -> None:
        self.entry = entry
        self.project = entry.project
        self.native = native

    @property
    def name(self) -> str:
        return getattr(self.native, "name", None) or self.entry.id

    @property
    def tasks(self) -> list[TaskView]:
        return [TaskView(self.entry, task, self) for task in getattr(self.native, "tasks", None) or []]

    @staticmethod
    def _targets(task: TaskView, field: str) -> set[str]:
        targets = set()
        for link in getattr(task.native, field, None) or []:
            section = getattr(link, "section", None)
            value = getattr(section, "m_proxy_value", None)
            if isinstance(value, str):
                targets.add(value)
        return targets

    def predecessors(self, task: TaskView) -> list[TaskView]:
        inputs = self._targets(task, "inputs")
        return [candidate for candidate in self.tasks
                if candidate.native is not task.native and inputs & self._targets(candidate, "outputs")]

    def successors(self, task: TaskView) -> list[TaskView]:
        outputs = self._targets(task, "outputs")
        return [candidate for candidate in self.tasks
                if candidate.native is not task.native and outputs & self._targets(candidate, "inputs")]


def _quote(text: str) -> str:
    return text.replace('"', "'")


def _kind(section: Section) -> str:
    m_def = section.m_def
    return re.split(r"[./]", m_def)[-1] if isinstance(m_def, str) else type(section).__name__


def _key(section: Section) -> str:
    return f"{_entry(section).id}:{section.m_path()}"


def _entry(section: Section) -> Entry:
    context = section.m_root().m_context
    entry = getattr(context, "_entry", None)
    if entry is None:
        raise ValueError("The native workflow section is not bound to an SDK entry.")
    return entry


def _links(section: Section, name: str) -> list[tuple[str, str]]:
    links = []
    for item in getattr(section, name, None) or []:
        reference = getattr(item, "section", None)
        if reference is not None:
            links.append((item.name or name[:-1], _describe(reference, _entry(section))))
    return links


def _describe(reference: ArchiveReference, entry: Entry) -> str:
    """``<entry id or mainfile>:<path>`` for a reference, without reading the target."""
    text = getattr(reference, "m_proxy_value", str(reference))
    target, _, fragment = text.partition("#")
    where = entry.id if not target else target.rstrip("/").rsplit("/", 1)[-1]
    return f"{where}:{fragment}"


def build(entry: Entry, *, max_depth: int = 10, max_nodes: int = 1_000) -> WorkflowGraph:
    """The workflow graph below ``entry.workflow2``; referenced entries load one level at a time."""
    if type(max_depth) is not int or max_depth < 0:
        raise ValueError("max_depth must be a nonnegative whole number.")
    if type(max_nodes) is not int or max_nodes < 1:
        raise ValueError("max_nodes must be a positive whole number.")
    data = entry._data
    root_section = entry.workflow2
    root = _node(root_section, depth=0)
    nodes = {root.key: root}
    graph = WorkflowGraph(root, nodes)
    node_count = 1
    frontier: list[tuple[WorkflowNode, Section, frozenset[str]]] = [(root, root_section, frozenset({root.key}))]
    while frontier:
        # Find every task target of this level, then read their workflow2 sections together.
        pending: list[tuple[WorkflowNode, Any, Entry | None, Exception | None, frozenset[str]]] = []
        for parent, section, ancestors in frontier:
            for task in getattr(section, "tasks", None) or []:
                if node_count + len(pending) >= max_nodes:
                    graph.truncated = True
                    break
                reference = getattr(task, "section", None)
                if reference is None:
                    pending.append((parent, task, None, None, ancestors))
                    continue
                try:
                    text = getattr(reference, "m_proxy_value", str(reference))
                    target = text.partition("#")[0]
                    target_entry = data.entry(target.rstrip("/").rsplit("/", 1)[-1]) if target else _entry(section)
                    pending.append((parent, task, target_entry, None, ancestors))
                except _UNREADABLE as error:
                    pending.append((parent, task, None, error, ancestors))
            if graph.truncated:
                break
        graph.requests += _prefetch([t for p, _, t, _, _ in pending if t is not None and p.depth < max_depth])
        frontier = []
        for parent, task, target_entry, error, ancestors in pending:
            node_count += 1
            depth = parent.depth + 1
            name = task.name or "task"
            if target_entry is None:
                node = WorkflowNode(f"{parent.key}/{name}", name, _kind(task), None, depth,
                                    "inaccessible" if error else "ok", task)
                parent.children.append(node)
                continue
            if depth > max_depth:
                parent.children.append(WorkflowNode(f"{target_entry.id}:truncated", name, "…", target_entry.id,
                                                    depth, "truncated"))
                continue
            try:
                reference = task.section
                resolved = reference.m_proxy_resolve() if isinstance(reference, MProxy) else reference
            except _UNREADABLE:
                parent.children.append(WorkflowNode(f"{target_entry.id}:?", name, "?", target_entry.id, depth,
                                                    "inaccessible"))
                continue
            key = _key(resolved)
            if key in ancestors or key in nodes:
                state = "cycle" if key in ancestors else "repeated"
                parent.children.append(WorkflowNode(f"{key}#{state}", resolved.name or name, _kind(resolved),
                                                    _entry(resolved).id, depth, state, resolved))
                continue
            node = _node(resolved, depth=depth, name=name)
            nodes[key] = node
            parent.children.append(node)
            frontier.append((node, resolved, ancestors | {key}))
    return graph


def _node(section: Section, *, depth: int, name: str | None = None) -> WorkflowNode:
    return WorkflowNode(_key(section), section.name or name or "workflow", _kind(section), _entry(section).id, depth,
                        "ok", section, inputs=_links(section, "inputs"), outputs=_links(section, "outputs"))


def _prefetch(entries: list[Entry]) -> int:
    """Read ``workflow2`` of the entries that do not have it yet, in one archive query."""
    missing = {e.id: e for e in entries if "workflow2" not in e.archive._loaded and
               "workflow2" not in e.archive._absent}
    if not missing:
        return 0
    data = next(iter(missing.values()))._data
    records = data._client.entries.iter_archives(owner="visible", query={"entry_id": {"any": sorted(missing)}},
                                                 required={"workflow2": "*"}, page_size=max(len(missing), 1))
    for record in records:
        target = missing.get(record.entry_id)
        if target is not None:
            target._upload_id = record.upload_id
            target.archive._store(record.archive, wanted={"workflow2"}, complete=False)
    return 1
