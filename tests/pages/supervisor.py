"""Page object for supervisor.html."""

from .base import BasePage


class SupervisorPage(BasePage):
    path = "supervisor.html"

    @property
    def grade_total(self):
        return self.page.locator("#gradeTotal")

    @property
    def grade_pill(self):
        return self.page.locator("#gradePill")

    def set_rubric_scores(self, first: str, second: str) -> None:
        self.page.locator("#r1").fill(first)
        self.page.locator("#r2").fill(second)
