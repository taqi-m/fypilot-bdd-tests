"""Page object for screenshot capture flows."""

from pathlib import Path

from .base import BasePage


class ScreenshotPage(BasePage):
    def capture(self, path: Path) -> None:
        self.page.set_viewport_size({"width": 1280, "height": 800})
        self.page.wait_for_timeout(600)
        self.page.screenshot(path=str(path))
