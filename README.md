# Playwright Test Framework

A scalable, production-ready web UI and REST API automation test framework built with Playwright and Python, supporting multiple browsers with a comprehensive utility package for common operations.

## Features

- 🚀 **Multi-Browser Support**: Chromium, Firefox, and WebKit
- 🌐 **REST API Testing**: Full-featured HTTP client with request/response handling
- 🛠️ **Comprehensive Utilities**: Reusable browser operations, API operations, file handling, logging, and wait utilities
- 📦 **Page Object Model**: Clean, maintainable test structure
- ⚙️ **Configuration Management**: Environment-based configuration with Pydantic
- 📊 **Test Reporting**: HTML reports with screenshots on failure
- 🔄 **Parallel Execution**: Support for running tests in parallel
- 🔗 **Integrated Testing**: Combine UI and API tests in the same framework

## Project Structure

```
PlaywrightFramework/
├── config/                 # Configuration management
│   ├── __init__.py
│   └── settings.py        # Settings and environment variables
├── pages/                  # Page Object Model
│   ├── __init__.py
│   ├── base_page.py       # Base page class
│   └── example_page.py    # Example page object
├── tests/                  # Test cases
│   ├── __init__.py
│   ├── base_test.py       # Base test classes
│   ├── test_example.py    # UI example tests
│   ├── test_api_example.py # API example tests
│   ├── test_page_with_base.py # UI tests using PageTest
│   ├── test_api_with_base.py # API tests using RestAPITest
│   ├── test_integrated_ui_api.py # Integrated UI+API tests
│   └── test_integrated_with_base.py # Integrated tests with base classes
├── utils/                  # Utility package
│   ├── __init__.py
│   ├── api_client.py      # REST API client
│   ├── api_utils.py       # API utility functions
│   ├── browser_utils.py   # Browser operations
│   ├── file_utils.py      # File operations
│   ├── logger_utils.py    # Logging utilities
│   ├── test_data_utils.py # Test data utilities
│   └── wait_utils.py      # Wait utilities
├── conftest.py            # Pytest fixtures
├── pyproject.toml         # Project configuration (uv)
└── README.md              # This file
```

## Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) package manager

## Installation

1. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Install dependencies**:
   ```bash
   uv sync
   ```

3. **Install Playwright browsers**:
   ```bash
   uv run playwright install
   ```

## Configuration

Create a `.env` file in the project root (or copy from `.env.example`):

```env
# Browser Configuration
BROWSER=chromium
HEADLESS=true
SLOW_MO=0
TIMEOUT=30000

# Test Configuration
BASE_URL=https://example.com
SCREENSHOT_ON_FAILURE=true
VIDEO_ON_FAILURE=false

# API Configuration
API_BASE_URL=https://api.example.com
API_TIMEOUT=30
API_VERIFY_SSL=true

# Parallel Execution
WORKERS=1
```

### Browser Options

- `chromium` - Google Chrome/Chromium
- `firefox` - Mozilla Firefox
- `webkit` - Safari/WebKit

## Usage

### Running Tests

**Run all tests:**
```bash
uv run pytest
```

**Run tests in parallel:**
```bash
uv run pytest -n auto
```

**Run specific test file:**
```bash
uv run pytest tests/test_example.py
```

**Run tests with specific marker:**
```bash
uv run pytest -m smoke
uv run pytest -m regression
uv run pytest -m api      # Run only API tests
uv run pytest -m ui       # Run only UI tests
```

**Run tests on specific browser:**
```bash
# Set in .env file or override:
BROWSER=firefox uv run pytest
```

**Run tests in headed mode:**
```bash
HEADLESS=false uv run pytest
```

**Run with HTML report:**
```bash
uv run pytest --html=reports/report.html
```

### Using Browser Utilities

```python
from utils import BrowserUtils
from playwright.sync_api import Page

def test_example(page: Page):
    browser = BrowserUtils(page)
    browser.navigate_to("https://example.com")
    browser.fill("input[name='q']", "search query")
    browser.click("button[type='submit']")
    assert browser.is_visible("#results")
```

### Creating Page Objects

```python
from pages.base_page import BasePage
from playwright.sync_api import Page

class LoginPage(BasePage):
    USERNAME_INPUT = "#username"
    PASSWORD_INPUT = "#password"
    LOGIN_BUTTON = "button[type='submit']"
    
    def __init__(self, page: Page):
        super().__init__(page)
    
    def login(self, username: str, password: str):
        self.browser.fill(self.USERNAME_INPUT, username)
        self.browser.fill(self.PASSWORD_INPUT, password)
        self.browser.click(self.LOGIN_BUTTON)
        self.wait_for_page_load()
```

### Using Page Objects in Tests

```python
from pages.login_page import LoginPage
from playwright.sync_api import Page

def test_login(page: Page):
    login_page = LoginPage(page)
    login_page.navigate("login")
    login_page.login("user@example.com", "password")
    assert login_page.is_element_visible("#dashboard")
```

### Using Base Test Classes

The framework provides base test classes for better organization and common initialization:

**PageTest for UI Tests:**
```python
from tests.base_test import PageTest

class TestLogin(PageTest):
    def test_login_success(self):
        # self.page is automatically available
        self.navigate_to("https://example.com/login")
        self.wait_for_page_load()
        
        # Use page objects
        from pages.login_page import LoginPage
        login_page = LoginPage(self.page)
        login_page.login("user@example.com", "password")
        
        # Take screenshots
        self.take_screenshot("login_success.png")
        
        # Log test steps
        self.log_test_step("Login completed")
```

**RestAPITest for API Tests:**
```python
from tests.base_test import RestAPITest

class TestUserAPI(RestAPITest):
    def test_get_users(self):
        # self.api_client is automatically available
        response = self.get("/users")
        response.assert_status_code(200)
        assert len(response.json) > 0
        
        self.log_test_step("Users retrieved successfully")
    
    def test_create_user(self):
        user_data = {"name": "Test User", "email": "test@example.com"}
        response = self.post("/users", json_data=user_data)
        response.assert_status_code(201)
        response.assert_json_path("name", "Test User")
```

**Combined UI + API Tests:**
```python
from tests.base_test import PageTest, RestAPITest

class TestIntegrated(PageTest, RestAPITest):
    @pytest.fixture(autouse=True)
    def setup_integrated_test(self, page, api_client):
        self.page = page
        self.api_client = api_client
    
    def test_create_via_api_verify_in_ui(self):
        # Create via API
        response = self.post("/users", json_data={"name": "Test"})
        user_id = response.json.get("id")
        
        # Verify in UI
        self.navigate_to(f"https://example.com/users/{user_id}")
        assert self.get_page_title() is not None
```

## Utility Package

The framework includes a comprehensive utility package with frequently used operations:

### BrowserUtils

Common browser operations:
- Navigation (`navigate_to`, `reload`, `go_back`, `go_forward`)
- Element interactions (`click`, `fill`, `type_text`, `hover`, `double_click`)
- Element queries (`get_text`, `get_attribute`, `is_visible`, `is_enabled`)
- Waits (`wait_for_element`, `wait_for_url`)
- Assertions (`expect_element_visible`, `expect_text`, `expect_url`)
- Screenshots and more

### File Utils

File operations:
- `read_json` / `write_json` - JSON file operations
- `read_yaml` / `write_yaml` - YAML file operations
- `ensure_directory` - Directory creation

### Logger Utils

Logging utilities:
- `setup_logger` - Configure logging with console and file handlers

### Wait Utils

Wait utilities:
- `wait_for_condition` - Wait for a condition to become true
- `wait_for_function` - Wait for a function to return expected result

### API Client & Utils

REST API testing utilities:
- `APIClient` - HTTP client with support for GET, POST, PUT, DELETE, PATCH, HEAD, OPTIONS
- `APIResponse` - Response wrapper with assertion methods
- `APIUtils` - High-level API utility functions
- Authentication support
- JSON schema validation
- Batch request support

## API Testing

### Basic API Test

```python
import pytest
from utils import APIClient, APIResponse

@pytest.mark.api
def test_get_users(api_client: APIClient):
    response = api_client.get("/users")
    api_response = APIResponse(response)
    api_response.assert_status_code(200)
    assert len(api_response.json) > 0
```

### API Test with POST

```python
@pytest.mark.api
def test_create_user(api_client: APIClient):
    user_data = {
        "name": "Test User",
        "email": "test@example.com"
    }
    response = api_client.post("/users", json_data=user_data)
    api_response = APIResponse(response)
    api_response.assert_status_code(201)
    assert api_response.json.get("name") == user_data["name"]
```

### API Response Assertions

```python
@pytest.mark.api
def test_api_assertions(api_client: APIClient):
    response = api_client.get("/users/1")
    api_response = APIResponse(response)
    
    # Assert status code
    api_response.assert_status_code(200)
    
    # Assert JSON path
    api_response.assert_json_path("id", 1)
    
    # Assert header
    api_response.assert_header("Content-Type", "application/json")
    
    # Assert contains text
    api_response.assert_contains("name")
    
    # Assert JSON schema
    schema = {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "name": {"type": "string"}
        }
    }
    api_response.assert_json_schema(schema)
```

### API Authentication

```python
from utils import APIUtils

@pytest.mark.api
def test_authenticated_request(api_utils: APIUtils):
    # Authenticate and get token
    token = api_utils.authenticate(
        endpoint="/auth/login",
        username="user",
        password="pass"
    )
    
    # Set token for subsequent requests
    api_utils.set_auth_token(token)
    
    # Make authenticated request
    response = api_utils.get_json_response("/users/me")
    assert response is not None
```

### Integrated UI + API Tests

```python
@pytest.mark.ui
@pytest.mark.api
def test_create_via_api_verify_in_ui(page: Page, api_client: APIClient):
    from utils import BrowserUtils
    
    browser = BrowserUtils(page)
    
    # Create user via API
    user_data = {"name": "API User", "email": "api@example.com"}
    response = api_client.post("/users", json_data=user_data)
    user_id = APIResponse(response).json.get("id")
    
    # Verify in UI
    browser.navigate_to("https://example.com/users")
    assert browser.is_visible(f"#user-{user_id}")
```

## Test Markers

The framework supports pytest markers defined in `pytest.ini`:

- `@pytest.mark.smoke` - Smoke tests (fast, critical path tests)
- `@pytest.mark.regression` - Regression tests (comprehensive test suite)
- `@pytest.mark.browser("chromium")` - Browser-specific tests (chromium, firefox, webkit)
- `@pytest.mark.api` - API tests (REST API testing)
- `@pytest.mark.ui` - UI tests (browser/Playwright testing)
- `@pytest.mark.slow` - Slow running tests (may take longer to execute)
- `@pytest.mark.integration` - Integration tests (combines multiple components)
- `@pytest.mark.unit` - Unit tests (isolated component testing)

**Usage examples:**
```bash
# Run only smoke tests
uv run pytest -m smoke

# Run only API tests
uv run pytest -m api

# Run only UI tests
uv run pytest -m ui

# Run tests excluding slow ones
uv run pytest -m "not slow"

# Run integration tests
uv run pytest -m integration

# Combine markers
uv run pytest -m "smoke and api"
uv run pytest -m "ui or api"
```

All markers are defined in `pytest.ini` with descriptions. The `--strict-markers` option ensures only registered markers can be used.

## Screenshots and Videos

- Screenshots are automatically captured on test failure (if `SCREENSHOT_ON_FAILURE=true`)
- Videos can be recorded for failed tests (if `VIDEO_ON_FAILURE=true`)
- Outputs are saved in `screenshots/` and `videos/` directories

## Best Practices

1. **Use Page Object Model**: Keep page-specific logic in page objects
2. **Use Utilities**: Leverage the utility package for common operations
3. **Configuration**: Use environment variables for different environments
4. **Markers**: Use test markers to organize and filter tests
6. **Logging**: Use the logger for debugging and test execution tracking

## Development

**Format code:**
```bash
uv run black .
```

**Lint code:**
```bash
uv run ruff check .
```

**Run with coverage:**
```bash
uv run pytest --cov=. --cov-report=html
```

## Troubleshooting

**Browser not found:**
```bash
uv run playwright install
```

**Import errors:**
```bash
uv sync
```

**Tests timing out:**
- Increase `TIMEOUT` in `.env`
- Check network connectivity
- Verify selectors are correct

## Contributing

1. Follow the existing code structure
2. Add type hints to all functions
3. Write docstrings for public methods
4. Add tests for new utilities
5. Update README if adding new features

## License

This project is open source and available under the MIT License.

