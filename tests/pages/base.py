"""Shared navigation helpers for FYPilot page objects."""

from playwright.sync_api import Page


class BasePage:
    """Base page object with the local app's URL and browser page."""

    def __init__(self, page: Page):
        self.page = page

    @property
    def base_url(self) -> str:
        return self.page.base

    def open(self, path: str) -> "BasePage":
        self.page.goto(f"{self.base_url}/{path}")
        return self

    def wait_for_path(self, path: str) -> None:
        self.page.wait_for_url(f"**/{path}")
