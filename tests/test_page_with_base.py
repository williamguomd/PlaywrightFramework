"""Example UI tests using PageTest base class."""
import pytest

from pages.example_page import ExamplePage
from tests.base_test import PageTest


class TestExampleNavigation(PageTest):
    """Test class for navigation functionality."""

    @pytest.mark.smoke
    def test_example_navigation(self):
        """Example test for page navigation using PageTest."""
        example_page = ExamplePage(self.page)
        example_page.navigate()
        assert example_page.get_url() == example_page.base_url
        self.log_test_step("Navigation completed successfully")

    @pytest.mark.regression
    def test_example_search(self):
        """Example test for search functionality."""
        example_page = ExamplePage(self.page)
        example_page.navigate()
        example_page.search("test query")
        assert example_page.is_search_results_visible()
        self.log_test_step("Search completed successfully")

    def test_screenshot_capability(self):
        """Example test demonstrating screenshot capability."""
        self.navigate_to("https://example.com")
        self.wait_for_page_load()
        screenshot_path = self.take_screenshot("example_page.png")
        assert screenshot_path
        self.log_test_step(f"Screenshot saved to: {screenshot_path}")


class TestBrowserSpecific(PageTest):
    """Test class for browser-specific tests."""

    @pytest.mark.browser("chromium")
    def test_chromium_specific(self):
        """Example test that runs only on Chromium."""
        example_page = ExamplePage(self.page)
        example_page.navigate()
        assert self.get_page_title() is not None
        self.log_test_step("Chromium test completed")

    @pytest.mark.browser("firefox")
    def test_firefox_specific(self):
        """Example test that runs only on Firefox."""
        example_page = ExamplePage(self.page)
        example_page.navigate()
        assert self.get_page_title() is not None
        self.log_test_step("Firefox test completed")

    @pytest.mark.browser("webkit")
    def test_webkit_specific(self):
        """Example test that runs only on WebKit."""
        example_page = ExamplePage(self.page)
        example_page.navigate()
        assert self.get_page_title() is not None
        self.log_test_step("WebKit test completed")


class TestPageUtilities(PageTest):
    """Test class demonstrating page utilities."""

    def test_page_navigation_utilities(self):
        """Test page navigation utilities from base class."""
        self.navigate_to("https://example.com")
        self.wait_for_page_load()
        
        title = self.get_page_title()
        url = self.get_page_url()
        
        assert "Example" in title
        assert "example.com" in url
        
        self.log_test_step("Page utilities test completed")

    def test_page_reload(self):
        """Test page reload functionality."""
        self.navigate_to("https://example.com")
        self.wait_for_page_load()
        
        initial_url = self.get_page_url()
        self.reload_page()
        
        assert self.get_page_url() == initial_url
        self.log_test_step("Page reload test completed")

