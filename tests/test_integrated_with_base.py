"""Integrated UI + API tests using base test classes."""
import pytest

from pages.example_page import ExamplePage
from tests.base_test import PageTest, RestAPITest


class TestIntegratedUIAPI(PageTest, RestAPITest):
    """Test class combining UI and API testing capabilities."""

    @pytest.fixture(autouse=True)
    def setup_integrated_test(self, page, api_client):
        """Setup for integrated tests with both page and API client."""
        self.page = page
        self.api_client = api_client
        yield

    @pytest.mark.ui
    @pytest.mark.api
    def test_create_user_via_api_verify_in_ui(self):
        """Create user via API, verify in UI."""
        from utils import BrowserUtils
        
        browser = BrowserUtils(self.page)
        
        # Create user via API
        user_data = {
            "name": "API Created User",
            "email": "apiuser@example.com",
            "role": "user"
        }
        
        self.log_test_step("Creating user via API")
        response = self.post("/users", json_data=user_data)
        response.assert_status_code(201)
        user_id = response.json.get("id")
        
        # Verify user in UI
        self.log_test_step("Verifying user in UI")
        browser.navigate_to("https://example.com/users")
        browser.wait_for_element(f"#user-{user_id}")
        assert browser.is_visible(f"#user-{user_id}")
        
        # Verify user details in UI
        user_name = browser.get_text(f"#user-{user_id} .name")
        assert user_data["name"] in user_name
        self.log_test_step("User verified in UI successfully")

    @pytest.mark.ui
    @pytest.mark.api
    def test_ui_action_api_verification(self):
        """Perform action in UI, verify via API."""
        from utils import BrowserUtils
        
        browser = BrowserUtils(self.page)
        
        # Perform action in UI
        self.log_test_step("Creating user via UI")
        browser.navigate_to("https://example.com/users/new")
        browser.fill("#name", "UI Created User")
        browser.fill("#email", "uiuser@example.com")
        browser.click("#submit")
        browser.wait_for_element("#success-message")
        
        # Get user ID from UI
        user_id_element = browser.get_text("#user-id")
        user_id = int(user_id_element)
        
        # Verify via API
        self.log_test_step("Verifying user via API")
        response = self.get(f"/users/{user_id}")
        response.assert_status_code(200)
        assert response.json.get("name") == "UI Created User"
        assert response.json.get("email") == "uiuser@example.com"
        self.log_test_step("User verified via API successfully")

    @pytest.mark.ui
    @pytest.mark.api
    def test_api_setup_ui_verification(self):
        """Setup data via API, verify in UI."""
        from utils import BrowserUtils
        
        browser = BrowserUtils(self.page)
        
        # Setup test data via API
        self.log_test_step("Setting up test data via API")
        test_users = [
            {"name": "User 1", "email": "user1@example.com"},
            {"name": "User 2", "email": "user2@example.com"},
            {"name": "User 3", "email": "user3@example.com"},
        ]
        
        created_users = []
        for user_data in test_users:
            response = self.post("/users", json_data=user_data)
            response.assert_status_code(201)
            created_users.append(response.json.get("id"))
        
        # Verify all users appear in UI
        self.log_test_step("Verifying users in UI")
        browser.navigate_to("https://example.com/users")
        for user_id in created_users:
            browser.wait_for_element(f"#user-{user_id}")
            assert browser.is_visible(f"#user-{user_id}")
        
        # Cleanup via API
        self.log_test_step("Cleaning up test data via API")
        for user_id in created_users:
            self.delete(f"/users/{user_id}")
        self.log_test_step("Integrated test completed successfully")

