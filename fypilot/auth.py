"""Authentication, session store and role guard (login.js + main.js session helpers)."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass

from . import validators

ROLES = {
    "student": "Student",
    "supervisor": "Supervisor",
    "panelist": "Panelist",
    "coordinator": "Coordinator",
    "library": "Library Staff",
}

#: Demo profile every login resolves to (login.js PROFILES)
PROFILES = {
    "student": {"name": "M. Waqas", "roll": "23F-3041"},
    "supervisor": {"name": "Dr. Tahir", "roll": "Supervisor · Faculty"},
    "panelist": {"name": "Panelist A", "roll": "Panel · Faculty"},
    "coordinator": {"name": "FYP Coordinator", "roll": "Coordinator · CS Dept"},
    "library": {"name": "Library Officer", "roll": "Library Staff"},
}

#: Role -> home page (login.js ROUTE and main.js ROLE_HOMES)
ROLE_HOMES = {
    "student": "dashboard.html",
    "supervisor": "supervisor.html",
    "panelist": "roles.html",
    "coordinator": "roles.html",
    "library": "roles.html",
}

SESSION_KEY = "fypilot_session"


class AuthError(Exception):
    """Base class for authentication failures."""


class InvalidCredentialsError(AuthError):
    pass


class UnknownRoleError(AuthError):
    pass


class BotCheckFailedError(AuthError):
    pass


class SessionStoreError(AuthError):
    """FYP-SESSION-STORE: the session could not be written and read back."""


class AccessDenied(Exception):
    """Raised by the role guard; carries where the user should be redirected."""

    def __init__(self, redirect_to: str, message: str = "Access denied"):
        super().__init__(message)
        self.redirect_to = redirect_to


@dataclass(frozen=True)
class Session:
    name: str
    roll: str
    role: str
    email: str


class SessionStore:
    """Key-value session storage (sessionStorage in the browser).

    `backend` is any dict-like object, which lets tests inject a failing store.
    """

    def __init__(self, backend=None):
        self.backend = {} if backend is None else backend

    def save(self, session: Session) -> None:
        """Write the session and read it back (Activity 4 health check)."""
        raw = json.dumps(asdict(session))
        try:
            self.backend[SESSION_KEY] = raw
            ok = self.backend.get(SESSION_KEY) == raw
        except Exception as exc:  # storage blocked / quota / private mode
            raise SessionStoreError("FYP-SESSION-STORE: browser is blocking session storage") from exc
        if not ok:
            raise SessionStoreError("FYP-SESSION-STORE: session read-back mismatch")

    def get(self):
        try:
            raw = self.backend.get(SESSION_KEY)
            return Session(**json.loads(raw)) if raw else None
        except Exception:
            return None

    def clear(self) -> None:
        try:
            self.backend.pop(SESSION_KEY, None)
        except Exception:
            pass


def role_home(role: str) -> str:
    return ROLE_HOMES.get(role, "login.html")


class AuthService:
    """Simulated authentication exactly as the prototype performs it."""

    def __init__(self, store: SessionStore, bot_check=None):
        self.store = store
        # bot_check() -> bool ; None means Turnstile is off (demo mode)
        self.bot_check = bot_check

    def login(self, email: str, password: str, role: str) -> tuple[Session, str]:
        """Validate, run the bot check, persist the session; return (session, route)."""
        email = (email or "").strip()
        if not validators.is_university_email(email):
            raise InvalidCredentialsError("Use your university email — e.g. l123456@lhr.nu.edu.pk")
        if not validators.is_valid_password(password):
            raise InvalidCredentialsError("Password must be at least 8 characters.")
        if role not in ROLES:
            raise UnknownRoleError(f"Unknown role: {role!r}")
        if self.bot_check is not None and not self.bot_check():
            raise BotCheckFailedError("Security verification failed.")

        profile = PROFILES[role]
        session = Session(name=profile["name"], roll=profile["roll"], role=role, email=email)
        self.store.save(session)
        return session, role_home(role)

    def logout(self) -> str:
        self.store.clear()
        return "login.html"


def require_role(store: SessionStore, allowed=None) -> Session:
    """Page guard (FYP.requireRole): no session -> login; wrong role -> own home."""
    session = store.get()
    if session is None:
        raise AccessDenied("login.html", "No active session")
    if allowed and session.role not in allowed:
        raise AccessDenied(role_home(session.role), f"Role {session.role!r} not allowed")
    return session
