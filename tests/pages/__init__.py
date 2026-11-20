"""Page Object Model for the FYPilot browser tests."""

from .base import BasePage
from .dashboard import DashboardPage
from .login import LoginPage
from .module1 import Module1Page
from .module2 import Module2Page
from .screenshot import ScreenshotPage
from .supervisor import SupervisorPage

__all__ = [
    "BasePage",
    "DashboardPage",
    "LoginPage",
    "Module1Page",
    "Module2Page",
    "ScreenshotPage",
    "SupervisorPage",
]
