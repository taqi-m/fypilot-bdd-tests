"""Activity 4 dependency model and failure-impact analysis (dependency-model.js + status.js)."""
from __future__ import annotations

from collections import deque

COMPONENTS = {
    "C1": "Landing Page",
    "C2": "Authentication Module",
    "C3": "Bot-Verification Service",
    "C4": "Shared UI Core",
    "C5": "Session & Access Control",
    "C6": "Student Dashboard",
    "C7": "Supervisor Dashboard",
    "C8": "Proposal & Funding Module",
    "C9": "FYP Archive Module",
}
IDS = list(COMPONENTS)

#: (from, to) — "from depends on to"
DEPS = [
    ("C1", "C4"), ("C2", "C3"), ("C2", "C4"), ("C5", "C2"),
    ("C6", "C4"), ("C6", "C5"), ("C7", "C4"), ("C7", "C5"),
    ("C8", "C4"), ("C8", "C5"), ("C9", "C4"), ("C9", "C5"),
]


def matrix(ids=IDS, deps=DEPS) -> list:
    """Dependency matrix: row depends on column (1) or not (0)."""
    index = {c: i for i, c in enumerate(ids)}
    m = [[0] * len(ids) for _ in ids]
    for a, b in deps:
        m[index[a]][index[b]] = 1
    return m


def fan_in(component: str, deps=DEPS) -> int:
    """How many components depend directly on `component` (column sum)."""
    return sum(1 for _, to in deps if to == component)


def impact(failed, deps=DEPS, ids=IDS) -> dict:
    """Reverse breadth-first search: who breaks when `failed` components fail?"""
    failed = list(failed)
    unknown = [c for c in failed if c not in ids]
    if unknown:
        raise KeyError(f"Unknown component(s): {unknown}")
    failed_set = set(failed)
    seen, direct, indirect = set(), [], []
    for frm, to in deps:
        if to in failed_set and frm not in failed_set and frm not in seen:
            seen.add(frm)
            direct.append(frm)
    queue = deque(direct)
    while queue:
        x = queue.popleft()
        for frm, to in deps:
            if to == x and frm not in failed_set and frm not in seen:
                seen.add(frm)
                indirect.append(frm)
                queue.append(frm)
    order = ids.index
    return {
        "failed": failed,
        "direct": sorted(direct, key=order),
        "indirect": sorted(indirect, key=order),
        "ok": [c for c in ids if c not in failed_set and c not in seen],
    }


def has_cycle(deps=DEPS) -> bool:
    """Detect circular dependencies with depth-first search."""
    graph = {}
    for a, b in deps:
        graph.setdefault(a, []).append(b)
    state = {}

    def visit(n):
        state[n] = 1
        for nxt in graph.get(n, []):
            if state.get(nxt) == 1 or (nxt not in state and visit(nxt)):
                return True
        state[n] = 2
        return False

    return any(n not in state and visit(n) for n in list(graph))
