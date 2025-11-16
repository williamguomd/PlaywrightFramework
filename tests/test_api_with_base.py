"""Example API tests using RestAPITest base class."""
import pytest

from tests.base_test import RestAPITest


class TestUserAPI(RestAPITest):
    """Test class for User API endpoints."""

    @pytest.mark.api
    @pytest.mark.smoke
    def test_get_users(self):
        """Test GET /users endpoint."""
        response = self.get("/users")
        response.assert_status_code(200)
        assert "users" in response.json or isinstance(response.json, list)
        self.log_test_step("GET users completed successfully")

    @pytest.mark.api
    def test_create_user(self):
        """Test POST /users endpoint."""
        user_data = {
            "name": "Test User",
            "email": "test@example.com",
            "age": 30
        }
        
        response = self.post("/users", json_data=user_data)
        response.assert_status_code(201)
        assert response.json.get("name") == user_data["name"]
        self.log_test_step("User created successfully")

    @pytest.mark.api
    def test_update_user(self):
        """Test PUT /users/{id} endpoint."""
        user_id = 1
        updated_data = {
            "name": "Updated User",
            "email": "updated@example.com"
        }
        
        response = self.put(f"/users/{user_id}", json_data=updated_data)
        response.assert_status_code(200)
        response.assert_json_path("name", "Updated User")
        self.log_test_step("User updated successfully")

    @pytest.mark.api
    def test_delete_user(self):
        """Test DELETE /users/{id} endpoint."""
        user_id = 1
        
        response = self.delete(f"/users/{user_id}")
        response.assert_status_code(204)
        self.log_test_step("User deleted successfully")


class TestAPIAssertions(RestAPITest):
    """Test class demonstrating API response assertions."""

    @pytest.mark.api
    def test_response_assertions(self):
        """Test various response assertion methods."""
        response = self.get("/users/1")
        
        # Assert status code
        response.assert_status_code(200)
        
        # Assert JSON path
        response.assert_json_path("id", 1)
        
        # Assert header
        response.assert_header("Content-Type", "application/json")
        
        # Assert contains
        response.assert_contains("name")
        
        self.log_test_step("All assertions passed")

    @pytest.mark.api
    def test_json_schema_validation(self):
        """Test JSON schema validation."""
        schema = {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "name": {"type": "string"},
                "email": {"type": "string", "format": "email"}
            },
            "required": ["id", "name", "email"]
        }
        
        response = self.get("/users/1")
        response.assert_status_code(200)
        response.assert_json_schema(schema)
        self.log_test_step("Schema validation passed")


class TestAPIAuthentication(RestAPITest):
    """Test class for API authentication."""

    @pytest.mark.api
    def test_authentication_flow(self):
        """Test authentication and token management."""
        # Authenticate and get token
        from utils import APIUtils
        
        api_utils = APIUtils(self.api_client)
        token = api_utils.authenticate(
            endpoint="/auth/login",
            username="testuser",
            password="testpass"
        )
        
        if token:
            # Set token for subsequent requests
            self.set_auth_token(token)
            
            # Make authenticated request
            response = self.get("/users/me")
            response.assert_status_code(200)
            assert response.json is not None
            
            # Clear token
            self.clear_auth_token()
            self.log_test_step("Authentication flow completed")


class TestAPIUtilities(RestAPITest):
    """Test class demonstrating API utility methods."""

    @pytest.mark.api
    def test_make_request_method(self):
        """Test the make_request utility method."""
        response = self.make_request("GET", "/users", params={"page": 1, "limit": 10})
        response.assert_status_code(200)
        self.log_test_step("Custom request method works")

    @pytest.mark.api
    def test_query_parameters(self):
        """Test API calls with query parameters."""
        params = {
            "page": 1,
            "limit": 10,
            "sort": "name"
        }
        
        response = self.get("/users", params=params)
        response.assert_status_code(200)
        self.log_test_step("Query parameters test completed")

    @pytest.mark.api
    def test_error_handling(self):
        """Test error handling for API calls."""
        # Test 404 error
        response = self.get("/users/99999")
        response.assert_status_code(404)
        
        # Test 400 error with invalid data
        invalid_data = {"invalid": "data"}
        response = self.post("/users", json_data=invalid_data)
        # Status code could be 400 or 422 depending on API
        assert response.status_code in [400, 422]
        self.log_test_step("Error handling test completed")


class TestAPIBatchOperations(RestAPITest):
    """Test class for batch API operations."""

    @pytest.mark.api
    def test_batch_requests(self):
        """Test batch request functionality."""
        from utils import APIUtils
        
        api_utils = APIUtils(self.api_client)
        requests = [
            {"method": "GET", "endpoint": "/users/1"},
            {"method": "GET", "endpoint": "/users/2"},
            {"method": "GET", "endpoint": "/users/3"},
        ]
        
        responses = api_utils.batch_request(requests, parallel=False)
        assert len(responses) == 3
        for response in responses:
            response.assert_status_code(200)
        
        self.log_test_step("Batch requests completed")

