"""Page object for login.html."""

from .base import BasePage


class LoginPage(BasePage):
    path = "login.html"

    @property
    def email(self):
        return self.page.locator("#loginEmail")

    @property
    def password(self):
        return self.page.locator("#loginPassword")

    @property
    def submit_button(self):
        return self.page.locator("#loginSubmit")

    @property
    def email_error(self):
        return self.page.locator("#emailErr")

    @property
    def session_alert(self):
        return self.page.locator("#sessionAlert")

    def open(self, role: str | None = None, fault: str | None = None) -> "LoginPage":
        query = []
        if role:
            query.append(f"role={role}")
        if fault:
            query.append(f"fault={fault}")
        suffix = f"?{'&'.join(query)}" if query else ""
        self.page.goto(f"{self.base_url}/{self.path}{suffix}")
        return self

    def fill_credentials(self, email: str, password: str) -> None:
        self.email.fill(email)
        self.password.fill(password)

    def submit(self) -> None:
        self.submit_button.click()

    def toggle_password(self) -> None:
        self.page.locator("#togglePassword").click()

    def login(self, email: str, password: str) -> None:
        self.fill_credentials(email, password)
        self.submit_button.click()
