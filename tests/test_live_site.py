"""TC-L: smoke tests against the deployed site https://fypilot.vercel.app.

These run only when the machine can reach the internet (skipif), so the suite
stays green on an offline lab PC and still checks production when online.
"""
import sys

import pytest
import requests

from conftest import LIVE_URL, internet_available

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(not internet_available(), reason="no internet connection to fypilot.vercel.app"),
]


@pytest.mark.parametrize("path", ["", "login.html", "dashboard.html", "module1.html", "module2.html", "status.html"])
def test_production_page_is_up(path):
    r = requests.get(f"{LIVE_URL}/{path}", timeout=10)
    assert r.status_code == 200
    assert "FYPilot" in r.text


def test_production_serves_https_only():
    r = requests.get(LIVE_URL.replace("https://", "http://"), timeout=10, allow_redirects=False)
    assert r.status_code in (301, 302, 307, 308)
    assert r.headers["location"].startswith("https://")


@pytest.mark.skipif(sys.platform == "win32", reason="uses a POSIX-only timing check")
def test_production_responds_quickly():
    r = requests.get(LIVE_URL, timeout=10)
    assert r.elapsed.total_seconds() < 3
