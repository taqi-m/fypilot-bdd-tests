"""Page object for dashboard.html."""

from pathlib import Path

from .base import BasePage


class DashboardPage(BasePage):
    path = "dashboard.html"

    @property
    def welcome_name(self):
        return self.page.locator("#welcomeName")

    @property
    def upload_button(self):
        return self.page.locator("#uploadBtn")

    @property
    def file_input(self):
        return self.page.locator("#fileInput")

    @property
    def stage_label(self):
        return self.page.locator("#stageLabelText")

    @property
    def denied_banner(self):
        return self.page.locator("#deniedBanner")

    @property
    def denied_text(self):
        return self.page.locator("#deniedText")

    @property
    def notification_badge(self):
        return self.page.locator("#notifBadge")

    def upload_report(self, report: Path) -> None:
        self.file_input.set_input_files(str(report))
        self.upload_button.click()

    def click_restricted_action(self, action: str) -> None:
        self.page.locator(f"[data-restricted='{action}']").click()

    def clear_notifications(self) -> None:
        self.page.locator("#bellBtn").click()
