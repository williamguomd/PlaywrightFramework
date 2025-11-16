"""Browser utility functions for common operations."""
import logging
from typing import Optional

from playwright.sync_api import Page, Locator, expect

logger = logging.getLogger(__name__)


class BrowserUtils:
    """Utility class for common browser operations."""

    def __init__(self, page: Page):
        """Initialize with a Playwright page object.

        Args:
            page: Playwright page instance
        """
        self.page = page

    def navigate_to(self, url: str, wait_until: str = "networkidle") -> None:
        """Navigate to a URL.

        Args:
            url: URL to navigate to
            wait_until: Wait condition (load, domcontentloaded, networkidle, commit)
        """
        logger.info(f"Navigating to: {url}")
        self.page.goto(url, wait_until=wait_until)

    def click(self, selector: str, timeout: Optional[int] = None) -> None:
        """Click an element.

        Args:
            selector: CSS selector or text to click
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Clicking element: {selector}")
        self.page.click(selector, timeout=timeout)

    def fill(self, selector: str, text: str, timeout: Optional[int] = None) -> None:
        """Fill an input field.

        Args:
            selector: CSS selector
            text: Text to fill
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Filling field {selector} with: {text}")
        self.page.fill(selector, text, timeout=timeout)

    def type_text(
        self, selector: str, text: str, delay: int = 0, timeout: Optional[int] = None
    ) -> None:
        """Type text character by character.

        Args:
            selector: CSS selector
            text: Text to type
            delay: Delay between keystrokes in milliseconds
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Typing text in {selector}: {text}")
        self.page.type(selector, text, delay=delay, timeout=timeout)

    def get_text(self, selector: str, timeout: Optional[int] = None) -> str:
        """Get text content of an element.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds

        Returns:
            Text content of the element
        """
        logger.debug(f"Getting text from: {selector}")
        return self.page.locator(selector).inner_text(timeout=timeout)

    def get_attribute(
        self, selector: str, attribute: str, timeout: Optional[int] = None
    ) -> Optional[str]:
        """Get attribute value of an element.

        Args:
            selector: CSS selector
            attribute: Attribute name
            timeout: Maximum time in milliseconds

        Returns:
            Attribute value or None
        """
        logger.debug(f"Getting attribute {attribute} from: {selector}")
        return self.page.locator(selector).get_attribute(attribute, timeout=timeout)

    def is_visible(self, selector: str, timeout: Optional[int] = None) -> bool:
        """Check if element is visible.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds

        Returns:
            True if visible, False otherwise
        """
        try:
            self.page.locator(selector).wait_for(state="visible", timeout=timeout or 5000)
            return True
        except Exception:
            return False

    def is_enabled(self, selector: str, timeout: Optional[int] = None) -> bool:
        """Check if element is enabled.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds

        Returns:
            True if enabled, False otherwise
        """
        try:
            locator = self.page.locator(selector)
            return locator.is_enabled(timeout=timeout)
        except Exception:
            return False

    def wait_for_element(
        self,
        selector: str,
        state: str = "visible",
        timeout: Optional[int] = None,
    ) -> Locator:
        """Wait for element to reach a specific state.

        Args:
            selector: CSS selector
            state: Element state (visible, hidden, attached, detached)
            timeout: Maximum time in milliseconds

        Returns:
            Locator object
        """
        logger.debug(f"Waiting for element {selector} to be {state}")
        return self.page.locator(selector).wait_for(state=state, timeout=timeout)

    def wait_for_url(
        self, url_pattern: str, timeout: Optional[int] = None
    ) -> None:
        """Wait for URL to match a pattern.

        Args:
            url_pattern: URL pattern (regex or string)
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Waiting for URL to match: {url_pattern}")
        self.page.wait_for_url(url_pattern, timeout=timeout)

    def select_option(
        self, selector: str, value: str, timeout: Optional[int] = None
    ) -> None:
        """Select an option from a dropdown.

        Args:
            selector: CSS selector for the select element
            value: Option value to select
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Selecting option {value} from {selector}")
        self.page.select_option(selector, value, timeout=timeout)

    def upload_file(self, selector: str, file_path: str, timeout: Optional[int] = None) -> None:
        """Upload a file.

        Args:
            selector: CSS selector for file input
            file_path: Path to the file to upload
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Uploading file {file_path} to {selector}")
        self.page.set_input_files(selector, file_path, timeout=timeout)

    def take_screenshot(
        self, path: str, full_page: bool = False
    ) -> None:
        """Take a screenshot.

        Args:
            path: Path to save the screenshot
            full_page: Whether to capture full page
        """
        logger.info(f"Taking screenshot: {path}")
        self.page.screenshot(path=path, full_page=full_page)

    def get_title(self) -> str:
        """Get page title.

        Returns:
            Page title
        """
        return self.page.title()

    def get_url(self) -> str:
        """Get current URL.

        Returns:
            Current URL
        """
        return self.page.url

    def reload(self, wait_until: str = "networkidle") -> None:
        """Reload the page.

        Args:
            wait_until: Wait condition
        """
        logger.info("Reloading page")
        self.page.reload(wait_until=wait_until)

    def go_back(self, wait_until: str = "networkidle") -> None:
        """Go back in browser history.

        Args:
            wait_until: Wait condition
        """
        logger.info("Going back in browser history")
        self.page.go_back(wait_until=wait_until)

    def go_forward(self, wait_until: str = "networkidle") -> None:
        """Go forward in browser history.

        Args:
            wait_until: Wait condition
        """
        logger.info("Going forward in browser history")
        self.page.go_forward(wait_until=wait_until)

    def press_key(self, key: str) -> None:
        """Press a keyboard key.

        Args:
            key: Key to press (e.g., 'Enter', 'Escape', 'Tab')
        """
        logger.debug(f"Pressing key: {key}")
        self.page.keyboard.press(key)

    def hover(self, selector: str, timeout: Optional[int] = None) -> None:
        """Hover over an element.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Hovering over: {selector}")
        self.page.hover(selector, timeout=timeout)

    def double_click(self, selector: str, timeout: Optional[int] = None) -> None:
        """Double click an element.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Double clicking: {selector}")
        self.page.dblclick(selector, timeout=timeout)

    def right_click(self, selector: str, timeout: Optional[int] = None) -> None:
        """Right click an element.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Right clicking: {selector}")
        self.page.click(selector, button="right", timeout=timeout)

    def scroll_to_element(self, selector: str, timeout: Optional[int] = None) -> None:
        """Scroll to an element.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds
        """
        logger.debug(f"Scrolling to: {selector}")
        self.page.locator(selector).scroll_into_view_if_needed(timeout=timeout)

    def scroll_to_bottom(self) -> None:
        """Scroll to the bottom of the page."""
        logger.debug("Scrolling to bottom of page")
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

    def scroll_to_top(self) -> None:
        """Scroll to the top of the page."""
        logger.debug("Scrolling to top of page")
        self.page.evaluate("window.scrollTo(0, 0)")

    def switch_to_frame(self, selector: str) -> None:
        """Switch to an iframe.

        Args:
            selector: CSS selector for the iframe
        """
        logger.debug(f"Switching to frame: {selector}")
        frame = self.page.frame_locator(selector)
        return frame

    def accept_dialog(self) -> None:
        """Accept a dialog (alert, confirm, prompt)."""
        logger.debug("Accepting dialog")
        self.page.on("dialog", lambda dialog: dialog.accept())

    def dismiss_dialog(self) -> None:
        """Dismiss a dialog (alert, confirm, prompt)."""
        logger.debug("Dismissing dialog")
        self.page.on("dialog", lambda dialog: dialog.dismiss())

    def expect_element_visible(self, selector: str, timeout: Optional[int] = None) -> None:
        """Assert that an element is visible.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds
        """
        expect(self.page.locator(selector)).to_be_visible(timeout=timeout)

    def expect_element_hidden(self, selector: str, timeout: Optional[int] = None) -> None:
        """Assert that an element is hidden.

        Args:
            selector: CSS selector
            timeout: Maximum time in milliseconds
        """
        expect(self.page.locator(selector)).to_be_hidden(timeout=timeout)

    def expect_text(self, selector: str, text: str, timeout: Optional[int] = None) -> None:
        """Assert that element contains text.

        Args:
            selector: CSS selector
            text: Expected text
            timeout: Maximum time in milliseconds
        """
        expect(self.page.locator(selector)).to_contain_text(text, timeout=timeout)

    def expect_url(self, url_pattern: str, timeout: Optional[int] = None) -> None:
        """Assert that URL matches pattern.

        Args:
            url_pattern: URL pattern (regex or string)
            timeout: Maximum time in milliseconds
        """
        expect(self.page).to_have_url(url_pattern, timeout=timeout)

