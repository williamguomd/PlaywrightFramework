"""Base test classes for test organization and common initialization."""
import logging
from abc import ABC
from typing import Optional

import pytest
from playwright.sync_api import Page

from config import settings
from utils.logger_utils import setup_logger

logger = setup_logger()


class BaseTest(ABC):
    """Base test class with common test initialization and utilities."""

    @pytest.fixture(autouse=True)
    def setup_test(self, request):
        """Automatic setup before each test.

        Args:
            request: Pytest request object
        """
        self.test_name = request.node.name
        self.test_class = request.cls.__name__ if request.cls else None
        logger.info(f"Starting test: {self.test_class}.{self.test_name}" if self.test_class else f"Starting test: {self.test_name}")
        yield
        logger.info(f"Completed test: {self.test_class}.{self.test_name}" if self.test_class else f"Completed test: {self.test_name}")

    @pytest.fixture(autouse=True)
    def setup_directories(self):
        """Ensure test directories exist."""
        settings.screenshot_dir.mkdir(parents=True, exist_ok=True)
        settings.video_dir.mkdir(parents=True, exist_ok=True)
        yield

    def log_test_step(self, step: str) -> None:
        """Log a test step.

        Args:
            step: Description of the test step
        """
        logger.info(f"Test Step: {step}")

    def take_screenshot(self, filename: Optional[str] = None, full_page: bool = False) -> str:
        """Take a screenshot (to be implemented by subclasses).

        Args:
            filename: Optional filename for screenshot
            full_page: Whether to capture full page

        Returns:
            Path to screenshot file
        """
        raise NotImplementedError("Subclasses must implement take_screenshot")

    def get_test_data(self, file_path: str, key: Optional[str] = None):
        """Load test data from file.

        Args:
            file_path: Path to test data file
            key: Optional key to extract specific data

        Returns:
            Test data
        """
        from utils import load_test_data
        return load_test_data(file_path, key)


class PageTest(BaseTest):
    """Base test class for UI/Page tests with Playwright page support."""

    @pytest.fixture(autouse=True)
    def setup_page_test(self, page: Page):
        """Setup page test with Playwright page.

        Args:
            page: Playwright page instance
        """
        self.page = page
        self.browser = None  # Will be initialized by subclasses if needed
        yield
        # Cleanup if needed

    def take_screenshot(self, filename: Optional[str] = None, full_page: bool = False) -> str:
        """Take a screenshot of the current page.

        Args:
            filename: Optional filename for screenshot
            full_page: Whether to capture full page

        Returns:
            Path to screenshot file
        """
        if filename is None:
            filename = f"{self.test_name}_screenshot.png"
        
        screenshot_path = settings.screenshot_dir / filename
        settings.screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        self.page.screenshot(path=str(screenshot_path), full_page=full_page)
        logger.info(f"Screenshot saved: {screenshot_path}")
        return str(screenshot_path)

    def navigate_to(self, url: str, wait_until: str = "networkidle") -> None:
        """Navigate to a URL.

        Args:
            url: URL to navigate to
            wait_until: Wait condition
        """
        self.log_test_step(f"Navigating to: {url}")
        self.page.goto(url, wait_until=wait_until)

    def wait_for_page_load(self, timeout: Optional[int] = None) -> None:
        """Wait for page to load completely.

        Args:
            timeout: Maximum time in milliseconds
        """
        self.page.wait_for_load_state("networkidle", timeout=timeout or settings.timeout)

    def get_page_title(self) -> str:
        """Get page title.

        Returns:
            Page title
        """
        return self.page.title()

    def get_page_url(self) -> str:
        """Get current page URL.

        Returns:
            Current URL
        """
        return self.page.url

    def reload_page(self, wait_until: str = "networkidle") -> None:
        """Reload the current page.

        Args:
            wait_until: Wait condition
        """
        self.log_test_step("Reloading page")
        self.page.reload(wait_until=wait_until)


class RestAPITest(BaseTest):
    """Base test class for REST API tests with API client support."""

    @pytest.fixture(autouse=True)
    def setup_api_test(self, api_client):
        """Setup API test with API client.

        Args:
            api_client: API client instance
        """
        self.api_client = api_client
        self.api_utils = None  # Can be initialized by subclasses if needed
        yield
        # Cleanup if needed

    def take_screenshot(self, filename: Optional[str] = None, full_page: bool = False) -> str:
        """API tests don't take screenshots, but log request/response instead.

        Args:
            filename: Not used for API tests
            full_page: Not used for API tests

        Returns:
            Empty string (no screenshot for API tests)
        """
        logger.info("Screenshot not applicable for API tests - check logs for request/response details")
        return ""

    def make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        headers: Optional[dict] = None,
        json_data: Optional[dict] = None,
        data: Optional[dict] = None,
    ):
        """Make an API request and return APIResponse.

        Args:
            method: HTTP method
            endpoint: API endpoint
            params: Query parameters
            headers: Request headers
            json_data: JSON request body
            data: Form data

        Returns:
            APIResponse object
        """
        from utils import APIResponse
        
        self.log_test_step(f"Making {method} request to {endpoint}")
        
        response = self.api_client._make_request(
            method=method,
            endpoint=endpoint,
            params=params,
            headers=headers,
            json_data=json_data,
            data=data,
        )
        
        return APIResponse(response)

    def get(self, endpoint: str, params: Optional[dict] = None, headers: Optional[dict] = None):
        """Make GET request.

        Args:
            endpoint: API endpoint
            params: Query parameters
            headers: Request headers

        Returns:
            APIResponse object
        """
        from utils import APIResponse
        response = self.api_client.get(endpoint, params=params, headers=headers)
        return APIResponse(response)

    def post(
        self,
        endpoint: str,
        json_data: Optional[dict] = None,
        data: Optional[dict] = None,
        headers: Optional[dict] = None,
    ):
        """Make POST request.

        Args:
            endpoint: API endpoint
            json_data: JSON request body
            data: Form data
            headers: Request headers

        Returns:
            APIResponse object
        """
        from utils import APIResponse
        response = self.api_client.post(
            endpoint, json_data=json_data, data=data, headers=headers
        )
        return APIResponse(response)

    def put(
        self,
        endpoint: str,
        json_data: Optional[dict] = None,
        data: Optional[dict] = None,
        headers: Optional[dict] = None,
    ):
        """Make PUT request.

        Args:
            endpoint: API endpoint
            json_data: JSON request body
            data: Form data
            headers: Request headers

        Returns:
            APIResponse object
        """
        from utils import APIResponse
        response = self.api_client.put(
            endpoint, json_data=json_data, data=data, headers=headers
        )
        return APIResponse(response)

    def patch(
        self,
        endpoint: str,
        json_data: Optional[dict] = None,
        data: Optional[dict] = None,
        headers: Optional[dict] = None,
    ):
        """Make PATCH request.

        Args:
            endpoint: API endpoint
            json_data: JSON request body
            data: Form data
            headers: Request headers

        Returns:
            APIResponse object
        """
        from utils import APIResponse
        response = self.api_client.patch(
            endpoint, json_data=json_data, data=data, headers=headers
        )
        return APIResponse(response)

    def delete(self, endpoint: str, params: Optional[dict] = None, headers: Optional[dict] = None):
        """Make DELETE request.

        Args:
            endpoint: API endpoint
            params: Query parameters
            headers: Request headers

        Returns:
            APIResponse object
        """
        from utils import APIResponse
        response = self.api_client.delete(endpoint, params=params, headers=headers)
        return APIResponse(response)

    def set_auth_token(self, token: str, header_name: str = "Authorization") -> None:
        """Set authentication token.

        Args:
            token: Authentication token
            header_name: Header name for token
        """
        self.api_client.set_auth_token(token, header_name)
        self.log_test_step(f"Authentication token set in {header_name} header")

    def clear_auth_token(self, header_name: str = "Authorization") -> None:
        """Clear authentication token.

        Args:
            header_name: Header name to clear
        """
        self.api_client.clear_auth_token(header_name)
        self.log_test_step(f"Authentication token cleared from {header_name} header")

