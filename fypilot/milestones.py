"""Milestone tracker — dashboard.js advanceMilestone()."""
from __future__ import annotations

STAGES = ("Proposal", "Mid-Eval", "Final Eval", "Library Pledge")


class MilestonesComplete(Exception):
    """Raised when advancing after the last milestone."""


class MilestoneTracker:
    """Keeps which stage is active. The prototype starts with Proposal done and Mid-Eval active."""

    def __init__(self, active_index: int = 1):
        if not 0 <= active_index <= len(STAGES):
            raise ValueError("active_index out of range")
        self.active_index = active_index  # == len(STAGES) means all done

    @property
    def done(self) -> bool:
        return self.active_index >= len(STAGES)

    @property
    def percent(self) -> int:
        if self.done:
            return 100
        return round((self.active_index + 1) / len(STAGES) * 100)

    @property
    def label(self) -> str:
        if self.done:
            return "🎉 All milestones completed — congratulations!"
        return f"Current Stage: {STAGES[self.active_index]} (In Progress — {self.percent}% complete)"

    def status(self) -> list:
        """Per-stage status: 'done' | 'active' | 'pending'."""
        return [
            "done" if i < self.active_index else "active" if i == self.active_index else "pending"
            for i in range(len(STAGES))
        ]

    def advance(self) -> None:
        """Called after a successful deliverable upload."""
        if self.done:
            raise MilestonesComplete("All milestones are already complete")
        self.active_index += 1
