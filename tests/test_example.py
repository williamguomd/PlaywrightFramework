"""Example test cases demonstrating framework usage."""
import pytest
from playwright.sync_api import Page

from pages.example_page import ExamplePage


@pytest.mark.smoke
def test_example_navigation(page: Page):
    """Example test for page navigation."""
    example_page = ExamplePage(page)
    example_page.navigate()
    assert example_page.get_url() == example_page.base_url


@pytest.mark.regression
def test_example_search(page: Page):
    """Example test for search functionality."""
    example_page = ExamplePage(page)
    example_page.navigate()
    example_page.search("test query")
    assert example_page.is_search_results_visible()


@pytest.mark.browser("chromium")
def test_chromium_specific(page: Page):
    """Example test that runs only on Chromium."""
    example_page = ExamplePage(page)
    example_page.navigate()
    assert example_page.get_title() is not None


@pytest.mark.browser("firefox")
def test_firefox_specific(page: Page):
    """Example test that runs only on Firefox."""
    example_page = ExamplePage(page)
    example_page.navigate()
    assert example_page.get_title() is not None


@pytest.mark.browser("webkit")
def test_webkit_specific(page: Page):
    """Example test that runs only on WebKit."""
    example_page = ExamplePage(page)
    example_page.navigate()
    assert example_page.get_title() is not None


def test_browser_utilities(page: Page):
    """Example test demonstrating browser utilities."""
    from utils import BrowserUtils

    browser = BrowserUtils(page)
    browser.navigate_to("https://example.com")
    assert "Example" in browser.get_title()
    assert browser.is_visible("body")


def test_page_object_pattern(page: Page):
    """Example test demonstrating Page Object Model pattern."""
    example_page = ExamplePage(page)
    example_page.navigate()
    example_page.wait_for_page_load()
    assert example_page.get_url() == example_page.base_url

