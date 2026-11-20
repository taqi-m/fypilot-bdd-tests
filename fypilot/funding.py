"""Funding requests (module1.js / dashboard.js) and supervisor approval (supervisor.js)."""
from __future__ import annotations

from dataclasses import dataclass

from . import validators
from .auth import Session


class ValidationError(ValueError):
    def __init__(self, errors: dict):
        super().__init__("; ".join(errors.values()))
        self.errors = errors


class PermissionDenied(PermissionError):
    """Restricted function used by the wrong role (Activity 2 Part 7)."""


class AlreadyProcessed(Exception):
    pass


@dataclass
class FundingRequest:
    id: int
    title: str
    amount: int
    purpose: str
    status: str = "Pending"


class FundingLedger:
    """In-memory store, like the JS array in module1.js (resets on refresh)."""

    def __init__(self, notifier=None):
        self._items: list[FundingRequest] = []
        self._next_id = 1
        self.notifier = notifier  # callable(event, request) — e.g. e-mail/toast service

    def __len__(self):
        return len(self._items)

    @property
    def items(self):
        return list(self._items)

    def submit(self, title: str, amount: str, purpose: str) -> FundingRequest:
        errors = validators.validate_proposal(title, amount, purpose)
        if errors:
            raise ValidationError(errors)
        req = FundingRequest(self._next_id, title.strip(), int(amount), purpose.strip())
        self._next_id += 1
        self._items.append(req)
        self._notify("submitted", req)
        return req

    def get(self, req_id: int) -> FundingRequest:
        for r in self._items:
            if r.id == req_id:
                return r
        raise KeyError(req_id)

    def _decide(self, user: Session, req_id: int, status: str) -> FundingRequest:
        if user.role != "supervisor":
            raise PermissionDenied("Funding approval requires Supervisor privileges.")
        req = self.get(req_id)
        if req.status != "Pending":
            raise AlreadyProcessed(f"Request {req_id} is already {req.status}")
        req.status = status
        self._notify(status.lower(), req)
        return req

    def approve(self, user: Session, req_id: int) -> FundingRequest:
        return self._decide(user, req_id, "Approved")

    def reject(self, user: Session, req_id: int) -> FundingRequest:
        return self._decide(user, req_id, "Rejected")

    def total_pending(self) -> int:
        return sum(r.amount for r in self._items if r.status == "Pending")

    def _notify(self, event, req):
        if self.notifier:
            self.notifier(event, req)
