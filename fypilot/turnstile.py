"""Cloudflare Turnstile bot check: client verifier (login.js) + Worker rules (worker.js)."""
from __future__ import annotations

import requests

SITEVERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
ALLOWED_ORIGINS = (
    "https://fypilot-prototype.vercel.app",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
)


def verify_token(token: str, verify_url: str, hostname: str, timeout: float = 5.0) -> bool:
    """Ask the verification Worker whether a Turnstile token is valid.

    Mirrors verifyTurnstileToken(): no verify_url -> client-only mode (True);
    any network error or malformed reply -> False (fail closed).
    """
    if not verify_url:
        return True
    try:
        resp = requests.post(verify_url, json={"token": token, "hostname": hostname}, timeout=timeout)
        data = resp.json()
        return bool(data and data.get("success"))
    except (requests.RequestException, ValueError):
        return False


def worker_handle(method: str, origin: str, body, siteverify) -> tuple[int, dict]:
    """Pure-Python version of the Worker's request handling.

    `siteverify(token) -> dict` performs the call to Cloudflare (injected so it can be mocked).
    Returns (HTTP status, JSON payload).
    """
    if method != "POST":
        return 405, {"success": False, "error": "method-not-allowed"}
    if origin and origin not in ALLOWED_ORIGINS:
        return 403, {"success": False, "error": "origin-not-allowed"}
    if not isinstance(body, dict):
        return 400, {"success": False, "error": "invalid-json"}
    token = body.get("token") or body.get("response")
    if not token or not isinstance(token, str) or len(token) > 2048:
        return 400, {"success": False, "error": "missing-token"}
    try:
        data = siteverify(token)
    except Exception:
        return 502, {"success": False, "error": "siteverify-unreachable"}
    if data.get("success") and body.get("hostname") and data.get("hostname") != body["hostname"]:
        return 400, {"success": False, "error": "hostname-mismatch"}
    return 200, {"success": data.get("success") is True, "error-codes": data.get("error-codes", [])}
