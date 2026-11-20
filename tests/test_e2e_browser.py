"""TC-E: end-to-end tests using the FYPilot Page Object Model."""

import re
from pathlib import Path

import pytest
from playwright.sync_api import expect

from tests.pages import (
    DashboardPage,
    LoginPage,
    Module1Page,
    Module2Page,
    ScreenshotPage,
    SupervisorPage,
)

pytestmark = pytest.mark.e2e

DEMO_EMAIL, DEMO_PW = "w.saqib@student.nu.edu.pk", "12345678"


# ---- Login page ----------------------------------------------------------- #
def test_student_can_log_in_and_reach_dashboard(app_page):
    login = LoginPage(app_page).open()
    login.fill_credentials(DEMO_EMAIL, DEMO_PW)
    expect(login.submit_button).to_be_enabled(timeout=10_000)
    login.submit()
    login.wait_for_path("dashboard.html")
    expect(DashboardPage(app_page).welcome_name).to_have_text("M. Waqas")


@pytest.mark.parametrize("email, error_visible", [
    ("someone@gmail.com", True),
    ("w.saqib@student.nu.edu.pk", False),
])
def test_live_email_validation_message(app_page, email, error_visible):
    login = LoginPage(app_page).open()
    login.email.fill(email)
    assert login.email_error.is_visible() is error_visible
    if error_visible:
        expect(login.submit_button).to_be_disabled()


def test_show_hide_password_toggle(app_page):
    login = LoginPage(app_page).open()
    login.password.fill("12345678")
    expect(login.password).to_have_attribute("type", "password")
    login.toggle_password()
    expect(login.password).to_have_attribute("type", "text")


@pytest.mark.parametrize("role, page_name", [("supervisor", "supervisor.html"), ("library", "roles.html")])
def test_role_based_routing(app_page, role, page_name):
    login = LoginPage(app_page).open(role=role)
    login.fill_credentials(DEMO_EMAIL, DEMO_PW)
    expect(login.submit_button).to_be_enabled(timeout=10_000)
    login.submit()
    login.wait_for_path(page_name)


def test_blocked_session_storage_shows_safe_error(app_page):
    login = LoginPage(app_page).open(fault="storage")
    login.fill_credentials(DEMO_EMAIL, DEMO_PW)
    expect(login.submit_button).to_be_enabled(timeout=10_000)
    login.submit()
    expect(login.session_alert).to_be_visible()
    assert app_page.url.endswith("login.html?fault=storage")


# ---- Access control ------------------------------------------------------- #
@pytest.mark.security
@pytest.mark.parametrize("page_name", ["dashboard.html", "supervisor.html", "module1.html", "module2.html"])
def test_protected_pages_redirect_anonymous_users(app_page, page_name):
    DashboardPage(app_page).open(page_name)
    DashboardPage(app_page).wait_for_path("login.html")


@pytest.mark.security
def test_student_cannot_open_supervisor_dashboard(signed_in):
    page = signed_in("supervisor.html", role="student")
    DashboardPage(page).wait_for_path("dashboard.html")


# ---- Dashboard features ----------------------------------------------------- #
def test_upload_advances_milestone_tracker(signed_in, tmp_path):
    dashboard = DashboardPage(signed_in())
    expect(dashboard.upload_button).to_be_disabled()
    report = tmp_path / "mid-eval-report.pdf"
    report.write_bytes(b"%PDF-1.4 FYPilot test")
    dashboard.upload_report(report)
    expect(dashboard.stage_label).to_contain_text("Final Eval", timeout=10_000)


def test_access_denied_banner_hidden_until_needed(signed_in):
    dashboard = DashboardPage(signed_in())
    expect(dashboard.denied_banner).to_be_hidden()


def test_initial_progress_matches_tracker_rule(signed_in):
    from fypilot.milestones import MilestoneTracker

    dashboard = DashboardPage(signed_in())
    expected = f"{MilestoneTracker().percent}% complete"
    expect(dashboard.stage_label).to_contain_text(expected)


def test_notification_bell_clears_unread_badge(signed_in):
    dashboard = DashboardPage(signed_in())
    expect(dashboard.notification_badge).to_be_visible()
    dashboard.clear_notifications()
    expect(dashboard.notification_badge).to_be_hidden()


def test_access_denied_message_is_readable(signed_in):
    dashboard = DashboardPage(signed_in())
    dashboard.click_restricted_action("Approve funding requests")
    text = dashboard.denied_text.inner_text()
    assert "restricted to Supervisor" in text
    assert "Access Denied ?" not in text, f"encoding defect on screen: {text!r}"


# ---- Module 1 & 2 ----------------------------------------------------------- #
def test_module1_valid_request_appears_in_list(signed_in):
    module = Module1Page(signed_in("module1.html"))
    before = module.request_items.count()
    module.submit_request("FYPilot OCR pipeline", "25000", "OCR API credits for grade sheets")
    expect(module.request_items).to_have_count(before + 1)
    expect(module.request_list).to_contain_text("PKR 25,000")


def test_module1_rejects_zero_amount(signed_in):
    module = Module1Page(signed_in("module1.html"))
    before = module.request_items.count()
    module.submit_request("Zero rupee request", "0000", "Should never be accepted")
    expect(module.amount_error).to_be_visible()
    expect(module.request_items).to_have_count(before)


@pytest.mark.parametrize("query, category, shown", [
    ("", "all", "7 projects shown"),
    ("phishing", "all", "1 project shown"),
    ("", "web", "2 projects shown"),
    ("zzz", "all", "0 projects shown"),
])
def test_module2_archive_search(signed_in, query, category, shown):
    archive = Module2Page(signed_in("module2.html"))
    archive.search(query, category)
    expect(archive.total_label).to_have_text(shown)


# ---- Supervisor ------------------------------------------------------------- #
def test_supervisor_grade_updates_live(signed_in):
    supervisor = SupervisorPage(signed_in("supervisor.html", role="supervisor", name="Dr. Tahir", roll="Faculty"))
    expect(supervisor.grade_total).to_have_text("82")
    expect(supervisor.grade_pill).to_have_text("A")
    supervisor.set_rubric_scores("20", "20")
    expect(supervisor.grade_total).to_have_text("90")
    expect(supervisor.grade_pill).to_have_text("A+")


# ---- Visual evidence for the report ------------------------------------------ #
@pytest.mark.parametrize("path, role", [
    ("login.html", None), ("dashboard.html", "student"),
    ("supervisor.html", "supervisor"), ("status.html", None),
])
def test_capture_page_screenshot(app_page, signed_in, path, role, request):
    page = signed_in(path, role=role) if role else app_page
    if not role:
        page.goto(f"{page.base}/{path}")
    out = Path(request.config.rootpath) / "reports" / "screens"
    out.mkdir(parents=True, exist_ok=True)
    ScreenshotPage(page).capture(out / f"app_{path.replace('.html', '')}.png")
    assert re.search(r"FYPilot", page.title())
