"""Page object for module2.html."""

from .base import BasePage


class Module2Page(BasePage):
    path = "module2.html"

    @property
    def total_label(self):
        return self.page.locator("#m2Total")

    def search(self, query: str, category: str) -> None:
        self.page.locator("#m2Filter").select_option(category)
        self.page.locator("#m2Search").fill(query)
