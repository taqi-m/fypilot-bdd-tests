"""TC-A: login, roles, session store and the role guard."""
import pytest

from fypilot import auth
from fypilot.auth import (AccessDenied, AuthService, BotCheckFailedError,
                          InvalidCredentialsError, SessionStoreError, UnknownRoleError,
                          require_role)

pytestmark = pytest.mark.unit


# ---- Happy path & routing -------------------------------------------------- #
@pytest.mark.parametrize("role, home", [
    ("student", "dashboard.html"),
    ("supervisor", "supervisor.html"),
    ("panelist", "roles.html"),
    ("coordinator", "roles.html"),
    ("library", "roles.html"),
])
def test_login_routes_each_role_to_its_own_home(auth, role, home):
    session, route = auth.login("w.saqib@student.nu.edu.pk", "12345678", role)
    assert route == home
    assert session.role == role


def test_successful_login_persists_session(auth, store):
    session, _ = auth.login("  w.saqib@student.nu.edu.pk ", "12345678", "student")
    assert store.get() == session
    assert session.email == "w.saqib@student.nu.edu.pk"     # trimmed
    assert session.name == "M. Waqas"


# ---- Exceptions with pytest.raises ---------------------------------------- #
def test_non_university_email_raises(auth):
    with pytest.raises(InvalidCredentialsError, match="university email"):
        auth.login("someone@gmail.com", "12345678", "student")


def test_short_password_raises(auth):
    with pytest.raises(InvalidCredentialsError, match="at least 8"):
        auth.login("w@student.nu.edu.pk", "short", "student")


def test_unknown_role_raises(auth):
    with pytest.raises(UnknownRoleError) as exc_info:
        auth.login("w@student.nu.edu.pk", "12345678", "admin")
    assert "admin" in str(exc_info.value)                   # inspect the exception object


def test_failed_bot_check_blocks_login(store):
    service = AuthService(store, bot_check=lambda: False)
    with pytest.raises(BotCheckFailedError):
        service.login("w@student.nu.edu.pk", "12345678", "student")
    assert store.get() is None                              # nothing was saved


# ---- monkeypatch: simulate a broken browser storage (Activity 4 scenario) - #
class BlockedStorage(dict):
    def __setitem__(self, key, value):
        raise PermissionError("storage blocked by browser")


class LossyStorage(dict):
    def get(self, key, default=None):
        return None                                         # write "succeeds" but read-back fails


@pytest.mark.parametrize("backend", [BlockedStorage(), LossyStorage()], ids=["blocked", "lossy"])
def test_session_store_failure_is_detected_not_silent(monkeypatch, auth, backend):
    monkeypatch.setattr(auth.store, "backend", backend)
    with pytest.raises(SessionStoreError, match="FYP-SESSION-STORE"):
        auth.login("w@student.nu.edu.pk", "12345678", "student")


def test_corrupted_session_data_is_treated_as_logged_out(store):
    store.backend[auth.SESSION_KEY] = "{not json"
    assert store.get() is None


# ---- Role guard ------------------------------------------------------------ #
def test_guard_without_session_redirects_to_login(store):
    with pytest.raises(AccessDenied) as exc_info:
        require_role(store, ["student"])
    assert exc_info.value.redirect_to == "login.html"


def test_guard_sends_wrong_role_to_its_own_home(auth, store):
    auth.login("tahir@faculty.nu.edu.pk", "12345678", "supervisor")
    with pytest.raises(AccessDenied) as exc_info:
        require_role(store, ["student"])                    # supervisor opens student page
    assert exc_info.value.redirect_to == "supervisor.html"


def test_guard_admits_any_signed_in_user_when_no_roles_given(auth, store):
    auth.login("w@student.nu.edu.pk", "12345678", "library")
    assert require_role(store).role == "library"


def test_logout_clears_session(auth, store):
    auth.login("w@student.nu.edu.pk", "12345678", "student")
    assert auth.logout() == "login.html"
    assert store.get() is None


def test_unknown_role_home_falls_back_to_login():
    assert auth.role_home("hacker") == "login.html"


# ---- Data-quality and security findings ----------------------------------- #
@pytest.mark.parametrize("role", list(auth.PROFILES))
def test_profile_text_has_no_encoding_corruption(role):
    """Profile labels are shown on screen; a '?' in place of '·' or '—' is a
    character-encoding defect visible to users."""
    assert " ? " not in auth.PROFILES[role]["roll"]


@pytest.mark.security
@pytest.mark.xfail(reason="Known prototype limitation: the role is self-declared on the "
                          "login form; a backend directory lookup is needed.", strict=True)
def test_student_email_cannot_sign_in_as_supervisor(auth):
    with pytest.raises(InvalidCredentialsError):
        auth.login("w.saqib@student.nu.edu.pk", "12345678", "supervisor")


# ---- Unconditional skip: feature not built yet ----------------------------- #
@pytest.mark.skip(reason="Password reset is a prototype placeholder — the e-mail backend "
                         "is planned for next semester")
def test_password_reset_email_is_delivered():
    ...
