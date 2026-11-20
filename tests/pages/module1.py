"""Page object for module1.html."""

from .base import BasePage


class Module1Page(BasePage):
    path = "module1.html"

    @property
    def request_items(self):
        return self.page.locator("#reqList .req-item")

    @property
    def request_list(self):
        return self.page.locator("#reqList")

    @property
    def amount_error(self):
        return self.page.locator("#m1AmtErr")

    def submit_request(self, title: str, amount: str, purpose: str) -> None:
        self.page.locator("#m1Title").fill(title)
        self.page.locator("#m1Amount").fill(amount)
        self.page.locator("#m1Purpose").fill(purpose)
        self.page.locator("#m1Submit").click()
