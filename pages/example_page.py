"""Example page object demonstrating the framework usage."""
from playwright.sync_api import Page

from pages.base_page import BasePage


class ExamplePage(BasePage):
    """Example page object for demonstration."""

    # Locators
    SEARCH_INPUT = "input[name='q']"
    SEARCH_BUTTON = "button[type='submit']"
    RESULTS = "#search-results"

    def __init__(self, page: Page):
        """Initialize example page.

        Args:
            page: Playwright page instance
        """
        super().__init__(page)

    def search(self, query: str) -> None:
        """Perform a search.

        Args:
            query: Search query
        """
        self.browser.fill(self.SEARCH_INPUT, query)
        self.browser.click(self.SEARCH_BUTTON)
        self.wait_for_page_load()

    def get_search_results(self) -> str:
        """Get search results text.

        Returns:
            Search results text
        """
        return self.browser.get_text(self.RESULTS)

    def is_search_results_visible(self) -> bool:
        """Check if search results are visible.

        Returns:
            True if visible, False otherwise
        """
        return self.is_element_visible(self.RESULTS)

