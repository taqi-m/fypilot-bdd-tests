"""TC-T: Cloudflare Turnstile verification — network calls replaced by mocks."""
from unittest.mock import MagicMock, patch

import pytest
import requests

from fypilot import turnstile

pytestmark = [pytest.mark.unit, pytest.mark.security]

WORKER = "https://fypilot-turnstile-verify.example.workers.dev"


def fake_response(payload):
    resp = MagicMock()
    resp.json.return_value = payload
    return resp


# ---- monkeypatch: replace requests.post for the duration of one test ------- #
def test_valid_token_is_accepted(monkeypatch):
    calls = []

    def fake_post(url, json, timeout):
        calls.append((url, json))
        return fake_response({"success": True})

    monkeypatch.setattr(turnstile.requests, "post", fake_post)
    assert turnstile.verify_token("tok-123", WORKER, "fypilot.vercel.app") is True
    assert calls == [(WORKER, {"token": "tok-123", "hostname": "fypilot.vercel.app"})]


def test_rejected_token_fails(monkeypatch):
    monkeypatch.setattr(turnstile.requests, "post", lambda *a, **k: fake_response({"success": False}))
    assert turnstile.verify_token("bad", WORKER, "fypilot.vercel.app") is False


# ---- unittest.mock.patch: simulate network failures ------------------------ #
@pytest.mark.parametrize("error", [requests.ConnectionError, requests.Timeout])
def test_network_failure_fails_closed(error):
    with patch("fypilot.turnstile.requests.post", side_effect=error) as mock_post:
        assert turnstile.verify_token("tok", WORKER, "h") is False
    mock_post.assert_called_once()


def test_malformed_json_fails_closed():
    resp = MagicMock()
    resp.json.side_effect = ValueError("not json")
    with patch("fypilot.turnstile.requests.post", return_value=resp):
        assert turnstile.verify_token("tok", WORKER, "h") is False


def test_without_worker_url_no_network_call_is_made():
    with patch("fypilot.turnstile.requests.post") as mock_post:
        assert turnstile.verify_token("tok", "", "h") is True
    mock_post.assert_not_called()


# ---- Worker request rules (worker.js) -------------------------------------- #
OK = lambda token: {"success": True, "hostname": "fypilot.vercel.app"}      # noqa: E731


@pytest.mark.parametrize("method, origin, body, status, error", [
    ("GET", "", {"token": "t"}, 405, "method-not-allowed"),
    ("POST", "https://evil.example", {"token": "t"}, 403, "origin-not-allowed"),
    ("POST", "", "not-a-dict", 400, "invalid-json"),
    ("POST", "", {}, 400, "missing-token"),
    ("POST", "", {"token": "x" * 2049}, 400, "missing-token"),
    ("POST", "", {"token": "t", "hostname": "other.app"}, 400, "hostname-mismatch"),
], ids=["wrong-method", "foreign-origin", "bad-json", "no-token", "token-too-long", "hostname-mismatch"])
def test_worker_rejects_bad_requests(method, origin, body, status, error):
    code, payload = turnstile.worker_handle(method, origin, body, OK)
    assert (code, payload["error"]) == (status, error)


def test_worker_accepts_valid_request_from_allowed_origin():
    siteverify = MagicMock(side_effect=OK)
    code, payload = turnstile.worker_handle(
        "POST", "http://localhost:8080", {"token": "t", "hostname": "fypilot.vercel.app"}, siteverify)
    assert code == 200 and payload["success"] is True
    siteverify.assert_called_once_with("t")


def test_worker_reports_unreachable_cloudflare():
    def down(token):
        raise ConnectionError
    code, payload = turnstile.worker_handle("POST", "", {"response": "t"}, down)
    assert code == 502 and payload["error"] == "siteverify-unreachable"
