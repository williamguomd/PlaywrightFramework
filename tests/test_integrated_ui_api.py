"""Integrated tests combining UI and API testing."""
import pytest
from playwright.sync_api import Page

from utils import APIClient, APIResponse, BrowserUtils


@pytest.mark.ui
@pytest.mark.api
def test_create_user_via_api_verify_in_ui(page: Page, api_client: APIClient):
    """Example integrated test: Create user via API, verify in UI."""
    browser = BrowserUtils(page)
    
    # Create user via API
    user_data = {
        "name": "API Created User",
        "email": "apiuser@example.com",
        "role": "user"
    }
    
    response = api_client.post("/users", json_data=user_data)
    api_response = APIResponse(response)
    api_response.assert_status_code(201)
    user_id = api_response.json.get("id")
    
    # Verify user in UI
    browser.navigate_to("https://example.com/users")
    browser.wait_for_element(f"#user-{user_id}")
    assert browser.is_visible(f"#user-{user_id}")
    
    # Verify user details in UI
    user_name = browser.get_text(f"#user-{user_id} .name")
    assert user_data["name"] in user_name


@pytest.mark.ui
@pytest.mark.api
def test_ui_action_api_verification(page: Page, api_client: APIClient):
    """Example integrated test: Perform action in UI, verify via API."""
    browser = BrowserUtils(page)
    
    # Perform action in UI
    browser.navigate_to("https://example.com/users/new")
    browser.fill("#name", "UI Created User")
    browser.fill("#email", "uiuser@example.com")
    browser.click("#submit")
    browser.wait_for_element("#success-message")
    
    # Get user ID from UI
    user_id_element = browser.get_text("#user-id")
    user_id = int(user_id_element)
    
    # Verify via API
    response = api_client.get(f"/users/{user_id}")
    api_response = APIResponse(response)
    api_response.assert_status_code(200)
    assert api_response.json.get("name") == "UI Created User"
    assert api_response.json.get("email") == "uiuser@example.com"


@pytest.mark.ui
@pytest.mark.api
def test_api_setup_ui_verification(page: Page, api_client: APIClient):
    """Example integrated test: Setup data via API, verify in UI."""
    browser = BrowserUtils(page)
    
    # Setup test data via API
    test_users = [
        {"name": "User 1", "email": "user1@example.com"},
        {"name": "User 2", "email": "user2@example.com"},
        {"name": "User 3", "email": "user3@example.com"},
    ]
    
    created_users = []
    for user_data in test_users:
        response = api_client.post("/users", json_data=user_data)
        api_response = APIResponse(response)
        api_response.assert_status_code(201)
        created_users.append(api_response.json.get("id"))
    
    # Verify all users appear in UI
    browser.navigate_to("https://example.com/users")
    for user_id in created_users:
        browser.wait_for_element(f"#user-{user_id}")
        assert browser.is_visible(f"#user-{user_id}")
    
    # Cleanup via API
    for user_id in created_users:
        api_client.delete(f"/users/{user_id}")

