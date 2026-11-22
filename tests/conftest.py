"""
Shared fixtures, markers and hooks for the FYPilot test-suite.

conftest.py is discovered automatically by Pytest: every fixture defined here is
available to every test file without an import.
"""
from __future__ import annotations

import csv
import functools
import http.server
import socket
import threading
from pathlib import Path

import pytest

from fypilot.auth import AuthService, Session, SessionStore
from fypilot.funding import FundingLedger

ROOT = Path(__file__).resolve().parent.parent
APP_DIR = ROOT / "app"                      # the real FYPilot web app (cloned from GitHub)
LIVE_URL = "https://fypilot.vercel.app"     # the deployed production site
SHOTS = ROOT / "reports" / "screens"


# --------------------------------------------------------------------------- #
#  Custom markers — registered so `pytest --strict-markers` accepts them       #
# --------------------------------------------------------------------------- #
def pytest_configure(config):
    for name, desc in {
        "unit": "fast, isolated tests of the Python core",
        "static": "tests that inspect the real HTML/JS source files",
        "e2e": "end-to-end tests that drive the real web app in Chromium",
        "live": "tests against the deployed site (need internet)",
        "security": "tests for security-relevant behaviour",
        "bdd": "behaviour-driven development tests written in Gherkin",
    }.items():
        config.addinivalue_line("markers", f"{name}: {desc}")


def internet_available(host: str = "fypilot.vercel.app", port: int = 443) -> bool:
    """Used by @pytest.mark.skipif to skip live tests when offline."""
    try:
        with socket.create_connection((host, port), timeout=3):
            return True
    except OSError:
        return False


# --------------------------------------------------------------------------- #
#  Unit-test fixtures                                                         #
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="session")
def test_data() -> dict[str, dict[str, str]]:
    """Load externalized test data rows keyed by 'case' from tests/data/test_data.csv."""
    csv_path = ROOT / "tests" / "data" / "test_data.csv"
    with csv_path.open(newline="", encoding="utf-8") as f:
        return {row["case"]: row for row in csv.DictReader(f)}


@pytest.fixture
def store():
    """A fresh, empty in-memory session store for every test (function scope)."""
    s = SessionStore()
    yield s
    s.clear()                               # teardown: never leak a session to the next test


@pytest.fixture
def auth(store):
    """AuthService with Turnstile switched off (demo mode). Depends on `store`."""
    return AuthService(store)


@pytest.fixture
def make_session():
    """Factory fixture: build a Session for any role in one line."""
    def _make(role="student", name="M. Waqas", roll="23F-3041", email=None):
        return Session(name=name, roll=roll, role=role, email=email or f"user@{role}.nu.edu.pk")
    return _make


@pytest.fixture
def student(make_session):
    return make_session("student")


@pytest.fixture
def supervisor(make_session):
    return make_session("supervisor", name="Dr. Tahir", roll="Faculty")


@pytest.fixture
def ledger():
    """Funding ledger pre-loaded with the prototype's sample request."""
    book = FundingLedger()
    book.submit("FYPilot — FYP lifecycle automation", "45000", "Cloud hosting + OCR API credits")
    yield book
    book._items.clear()                     # teardown


@pytest.fixture(scope="session")
def app_dir() -> Path:
    assert APP_DIR.is_dir(), "app/ folder (FYPilot source) is missing"
    return APP_DIR


# --------------------------------------------------------------------------- #
#  End-to-end fixtures                                                        #
# --------------------------------------------------------------------------- #
class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):           # keep test output clean
        pass


@pytest.fixture(scope="session")
def live_server(app_dir):
    """SETUP: start a local web server for the FYPilot app on a free port.
    TEARDOWN: shut it down after the LAST test of the session."""
    handler = functools.partial(_QuietHandler, directory=str(app_dir))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


BLOCKED_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com", "challenges.cloudflare.com")


@pytest.fixture
def app_page(page, live_server):
    """Playwright page with third-party hosts blocked (network mocking).

    Blocking Cloudflare Turnstile makes every run deterministic: the app takes its
    documented offline fallback instead of waiting for a human to solve a CAPTCHA.
    """
    page.route(
        "**/*",
        lambda route: route.abort()
        if any(h in route.request.url for h in BLOCKED_HOSTS)
        else route.continue_(),
    )
    page.base = live_server
    return page


@pytest.fixture
def signed_in(app_page):
    """Factory: open a protected page with a ready session (skips the login UI)."""
    def _open(path="dashboard.html", role="student", name="M. Waqas", roll="23F-3041"):
        app_page.goto(f"{app_page.base}/index.html")
        app_page.evaluate(
            """([role, name, roll]) => sessionStorage.setItem('fypilot_session',
                 JSON.stringify({name, roll, role, email: 'w.saqib@student.nu.edu.pk'}))""",
            [role, name, roll],
        )
        app_page.goto(f"{app_page.base}/{path}")
        return app_page
    return _open


# --------------------------------------------------------------------------- #
#  Hook: save a browser screenshot automatically when an e2e test fails        #
# --------------------------------------------------------------------------- #
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "app_page" in item.fixturenames:
        page = item.funcargs.get("app_page")
        if page is not None:
            SHOTS.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(SHOTS / f"FAILED_{item.name}.png"), full_page=False)
