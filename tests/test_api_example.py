"""Example API test cases demonstrating framework usage."""
import pytest
from utils import APIClient, APIResponse, APIUtils


@pytest.mark.api
@pytest.mark.smoke
def test_api_get_request(api_client: APIClient):
    """Example test for GET request."""
    response = api_client.get("/users")
    api_response = APIResponse(response)
    
    api_response.assert_status_code(200)
    assert "users" in api_response.json or isinstance(api_response.json, list)


@pytest.mark.api
def test_api_post_request(api_client: APIClient):
    """Example test for POST request."""
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "age": 30
    }
    
    response = api_client.post("/users", json_data=user_data)
    api_response = APIResponse(response)
    
    api_response.assert_status_code(201)
    assert api_response.json.get("name") == user_data["name"]


@pytest.mark.api
def test_api_put_request(api_client: APIClient):
    """Example test for PUT request."""
    user_id = 1
    updated_data = {
        "name": "Updated User",
        "email": "updated@example.com"
    }
    
    response = api_client.put(f"/users/{user_id}", json_data=updated_data)
    api_response = APIResponse(response)
    
    api_response.assert_status_code(200)
    api_response.assert_json_path("name", "Updated User")


@pytest.mark.api
def test_api_delete_request(api_client: APIClient):
    """Example test for DELETE request."""
    user_id = 1
    
    response = api_client.delete(f"/users/{user_id}")
    api_response = APIResponse(response)
    
    api_response.assert_status_code(204)


@pytest.mark.api
def test_api_response_assertions(api_client: APIClient):
    """Example test demonstrating API response assertions."""
    response = api_client.get("/users/1")
    api_response = APIResponse(response)
    
    # Assert status code
    api_response.assert_status_code(200)
    
    # Assert JSON path
    api_response.assert_json_path("id", 1)
    
    # Assert header
    api_response.assert_header("Content-Type", "application/json")
    
    # Assert contains
    api_response.assert_contains("name")


@pytest.mark.api
def test_api_json_schema_validation(api_client: APIClient):
    """Example test for JSON schema validation."""
    schema = {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "name": {"type": "string"},
            "email": {"type": "string", "format": "email"}
        },
        "required": ["id", "name", "email"]
    }
    
    response = api_client.get("/users/1")
    api_response = APIResponse(response)
    api_response.assert_status_code(200)
    api_response.assert_json_schema(schema)


@pytest.mark.api
def test_api_utils_usage(api_utils: APIUtils):
    """Example test using API utilities."""
    # Get JSON response
    users = api_utils.get_json_response("/users")
    assert isinstance(users, (list, dict))
    
    # Post JSON data
    new_user = {
        "name": "New User",
        "email": "new@example.com"
    }
    result = api_utils.post_json("/users", new_user)
    assert result.get("name") == new_user["name"]


@pytest.mark.api
def test_api_authentication(api_utils: APIUtils):
    """Example test for API authentication."""
    # Authenticate and get token
    token = api_utils.authenticate(
        endpoint="/auth/login",
        username="testuser",
        password="testpass"
    )
    
    if token:
        # Set token for subsequent requests
        api_utils.set_auth_token(token)
        
        # Make authenticated request
        response = api_utils.get_json_response("/users/me")
        assert response is not None
        
        # Clear token
        api_utils.clear_auth_token()


@pytest.mark.api
def test_api_health_check(api_utils: APIUtils):
    """Example test for API health check."""
    is_healthy = api_utils.health_check("/health")
    assert is_healthy is True


@pytest.mark.api
def test_api_with_query_params(api_client: APIClient):
    """Example test with query parameters."""
    params = {
        "page": 1,
        "limit": 10,
        "sort": "name"
    }
    
    response = api_client.get("/users", params=params)
    api_response = APIResponse(response)
    api_response.assert_status_code(200)


@pytest.mark.api
def test_api_batch_requests(api_utils: APIUtils):
    """Example test for batch requests."""
    requests = [
        {"method": "GET", "endpoint": "/users/1"},
        {"method": "GET", "endpoint": "/users/2"},
        {"method": "GET", "endpoint": "/users/3"},
    ]
    
    responses = api_utils.batch_request(requests, parallel=False)
    assert len(responses) == 3
    for response in responses:
        response.assert_status_code(200)


@pytest.mark.api
def test_api_context_manager(api_client: APIClient):
    """Example test using API client as context manager."""
    with APIClient() as client:
        response = client.get("/users")
        api_response = APIResponse(response)
        api_response.assert_status_code(200)


@pytest.mark.api
@pytest.mark.regression
def test_api_error_handling(api_client: APIClient):
    """Example test for error handling."""
    # Test 404 error
    response = api_client.get("/users/99999")
    api_response = APIResponse(response)
    api_response.assert_status_code(404)
    
    # Test 400 error with invalid data
    invalid_data = {"invalid": "data"}
    response = api_client.post("/users", json_data=invalid_data)
    api_response = APIResponse(response)
    # Status code could be 400 or 422 depending on API
    assert api_response.status_code in [400, 422]

