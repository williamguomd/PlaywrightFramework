"""Pytest configuration and fixtures."""
import logging
from pathlib import Path
from typing import Generator

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright

from config import settings
from utils.api_client import APIClient
from utils.api_utils import APIUtils
from utils.logger_utils import setup_logger

# Set up logging
logger = setup_logger()
logger.info(f"Test configuration: browser={settings.browser}, headless={settings.headless}")


@pytest.fixture(scope="session")
def playwright() -> Generator[Playwright, None, None]:
    """Create a Playwright instance for the test session."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright_instance:
        yield playwright_instance


@pytest.fixture(scope="session")
def browser_type(playwright: Playwright):
    """Get browser type based on configuration.

    Args:
        playwright: Playwright instance

    Returns:
        Browser type instance
    """
    browser_map = {
        "chromium": playwright.chromium,
        "firefox": playwright.firefox,
        "webkit": playwright.webkit,
    }
    browser = browser_map.get(settings.browser, playwright.chromium)
    logger.info(f"Using browser: {settings.browser}")
    return browser


@pytest.fixture(scope="session")
def browser(playwright: Playwright, browser_type) -> Generator[Browser, None, None]:
    """Create a browser instance for the test session.

    Args:
        playwright: Playwright instance
        browser_type: Browser type instance

    Yields:
        Browser instance
    """
    browser_instance = browser_type.launch(
        headless=settings.headless,
        slow_mo=settings.slow_mo,
    )
    yield browser_instance
    browser_instance.close()


@pytest.fixture(scope="function")
def context(browser: Browser) -> Generator[BrowserContext, None, None]:
    """Create a browser context for each test.

    Args:
        browser: Browser instance

    Yields:
        Browser context instance
    """
    context_instance = browser.new_context(
        viewport={
            "width": settings.viewport_width,
            "height": settings.viewport_height,
        },
        record_video_dir=str(settings.video_dir) if settings.video_on_failure else None,
    )
    yield context_instance
    context_instance.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    """Create a page instance for each test.

    Args:
        context: Browser context instance

    Yields:
        Page instance
    """
    page_instance = context.new_page()
    page_instance.set_default_timeout(settings.timeout)
    yield page_instance
    page_instance.close()


@pytest.fixture(scope="function", autouse=True)
def setup_test_environment(page: Page):
    """Set up test environment before each test."""
    # Set default timeout
    page.set_default_timeout(settings.timeout)
    yield
    # Cleanup after test


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test results and take screenshots on failure."""
    outcome = yield
    rep = outcome.get_result()

    # Take screenshot on failure
    if rep.when == "call" and rep.failed and settings.screenshot_on_failure:
        if "page" in item.fixturenames:
            page = item.funcargs.get("page")
            if page:
                screenshot_dir = settings.screenshot_dir
                screenshot_dir.mkdir(parents=True, exist_ok=True)
                screenshot_path = screenshot_dir / f"{item.name}_failure.png"
                try:
                    page.screenshot(path=str(screenshot_path), full_page=True)
                    logger.info(f"Screenshot saved: {screenshot_path}")
                except Exception as e:
                    logger.error(f"Failed to take screenshot: {e}")


@pytest.fixture(scope="session", autouse=True)
def setup_directories():
    """Create necessary directories for test execution."""
    settings.screenshot_dir.mkdir(parents=True, exist_ok=True)
    settings.video_dir.mkdir(parents=True, exist_ok=True)
    Path("reports").mkdir(parents=True, exist_ok=True)
    yield


# Browser-specific fixtures for running tests on specific browsers
@pytest.fixture(scope="session")
def chromium_browser(playwright: Playwright) -> Generator[Browser, None, None]:
    """Create a Chromium browser instance."""
    browser_instance = playwright.chromium.launch(
        headless=settings.headless,
        slow_mo=settings.slow_mo,
    )
    yield browser_instance
    browser_instance.close()


@pytest.fixture(scope="session")
def firefox_browser(playwright: Playwright) -> Generator[Browser, None, None]:
    """Create a Firefox browser instance."""
    browser_instance = playwright.firefox.launch(
        headless=settings.headless,
        slow_mo=settings.slow_mo,
    )
    yield browser_instance
    browser_instance.close()


@pytest.fixture(scope="session")
def webkit_browser(playwright: Playwright) -> Generator[Browser, None, None]:
    """Create a WebKit browser instance."""
    browser_instance = playwright.webkit.launch(
        headless=settings.headless,
        slow_mo=settings.slow_mo,
    )
    yield browser_instance
    browser_instance.close()


# API Testing Fixtures
@pytest.fixture(scope="function")
def api_client() -> Generator[APIClient, None, None]:
    """Create an API client instance for each test.

    Yields:
        API client instance
    """
    client = APIClient()
    try:
        yield client
    finally:
        client.close()


@pytest.fixture(scope="function")
def api_utils(api_client: APIClient) -> APIUtils:
    """Create an API utils instance for each test.

    Args:
        api_client: API client instance

    Returns:
        API utils instance
    """
    return APIUtils(api_client)


@pytest.fixture(scope="function")
def authenticated_api_client(api_client: APIClient) -> Generator[APIClient, None, None]:
    """Create an authenticated API client.

    This fixture can be customized based on your authentication needs.

    Args:
        api_client: Base API client

    Yields:
        Authenticated API client
    """
    # Example: Get token from environment or config
    # token = os.getenv("API_TOKEN")
    # if token:
    #     api_client.set_auth_token(token)
    yield api_client

