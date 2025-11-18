"""Base page class for Page Object Model pattern."""
from abc import ABC, abstractmethod
from typing import Optional

from playwright.sync_api import Page

from config import settings
from utils.browser_utils import BrowserUtils
from utils.logger_utils import setup_logger

logger = setup_logger()


class BasePage(ABC):
    """Base page class that all page objects should inherit from."""

    def __init__(self, page: Page):
        """Initialize base page.

        Args:
            page: Playwright page instance
        """
        self.page = page
        self.browser = BrowserUtils(page)
        self.base_url = settings.base_url

    def navigate(self, path: str = "") -> None:
        """Navigate to a page.

        Args:
            path: Path to append to base URL
        """
        url = f"{self.base_url}/{path.lstrip('/')}" if path else self.base_url
        self.browser.navigate_to(url)

    def get_title(self) -> str:
        """Get page title.

        Returns:
            Page title
        """
        return self.browser.get_title()

    def get_url(self) -> str:
        """Get current URL.

        Returns:
            Current URL
        """
        return self.browser.get_url()

    def take_screenshot(self, filename: str, full_page: bool = False) -> None:
        """Take a screenshot.

        Args:
            filename: Screenshot filename
            full_page: Whether to capture full page
        """
        screenshot_path = settings.screenshot_dir / filename
        settings.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.browser.take_screenshot(str(screenshot_path), full_page=full_page)
        logger.info(f"Screenshot saved: {screenshot_path}")

    def wait_for_page_load(self, timeout: Optional[int] = None) -> None:
        """Wait for page to load completely.

        Args:
            timeout: Maximum time in milliseconds
        """
        self.page.wait_for_load_state("networkidle", timeout=timeout or settings.timeout)

    def is_element_visible(self, selector: str, timeout: Optional[int] = None) -> bool:
        """Check if element is visible.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds

        Returns:
            True if visible, False otherwise
        """
        return self.browser.is_visible(selector, timeout)

    def wait_for_element(
        self,
        selector: str,
        state: str = "visible",
        timeout: Optional[int] = None,
    ):
        """Wait for element to reach a specific state.

        Args:
            selector: CSS selector
            state: Element state (visible, hidden, attached, detached)
            timeout: Maximum time in milliseconds

        Returns:
            Locator object
        """
        return self.browser.wait_for_element(selector, state, timeout)

