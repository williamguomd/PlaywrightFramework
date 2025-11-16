"""API utility functions for common operations."""
import json
from typing import Any, Dict, Optional

import httpx

from utils.api_client import APIClient, APIResponse
from utils.logger_utils import setup_logger

logger = setup_logger()


class APIUtils:
    """Utility class for API operations."""

    def __init__(self, client: Optional[APIClient] = None):
        """Initialize API utilities.

        Args:
            client: Optional API client instance
        """
        self.client = client or APIClient()

    def get_json_response(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Get JSON response from GET request.

        Args:
            endpoint: API endpoint
            **kwargs: Additional arguments for GET request

        Returns:
            JSON response data
        """
        response = self.client.get(endpoint, **kwargs)
        return APIResponse(response).json

    def post_json(self, endpoint: str, data: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Post JSON data and get JSON response.

        Args:
            endpoint: API endpoint
            data: JSON data to post
            **kwargs: Additional arguments for POST request

        Returns:
            JSON response data
        """
        response = self.client.post(endpoint, json_data=data, **kwargs)
        return APIResponse(response).json

    def put_json(self, endpoint: str, data: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Put JSON data and get JSON response.

        Args:
            endpoint: API endpoint
            data: JSON data to put
            **kwargs: Additional arguments for PUT request

        Returns:
            JSON response data
        """
        response = self.client.put(endpoint, json_data=data, **kwargs)
        return APIResponse(response).json

    def delete_resource(self, endpoint: str, **kwargs) -> APIResponse:
        """Delete a resource.

        Args:
            endpoint: API endpoint
            **kwargs: Additional arguments for DELETE request

        Returns:
            API response wrapper
        """
        response = self.client.delete(endpoint, **kwargs)
        return APIResponse(response)

    def health_check(self, endpoint: str = "/health") -> bool:
        """Check API health.

        Args:
            endpoint: Health check endpoint

        Returns:
            True if healthy, False otherwise
        """
        try:
            response = self.client.get(endpoint)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

    def authenticate(
        self, endpoint: str, username: str, password: str, token_field: str = "token"
    ) -> Optional[str]:
        """Authenticate and get token.

        Args:
            endpoint: Authentication endpoint
            username: Username
            password: Password
            token_field: Field name for token in response

        Returns:
            Authentication token or None
        """
        try:
            data = {"username": username, "password": password}
            response = self.client.post(endpoint, json_data=data)
            api_response = APIResponse(response)
            api_response.assert_status_code(200)
            return api_response.json.get(token_field)
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return None

    def set_auth_token(self, token: str, header_name: str = "Authorization") -> None:
        """Set authentication token in default headers.

        Args:
            token: Authentication token
            header_name: Header name for token
        """
        self.client.default_headers[header_name] = f"Bearer {token}"

    def clear_auth_token(self, header_name: str = "Authorization") -> None:
        """Clear authentication token from headers.

        Args:
            header_name: Header name to clear
        """
        self.client.default_headers.pop(header_name, None)

    def batch_request(
        self, requests: list[Dict[str, Any]], parallel: bool = False
    ) -> list[APIResponse]:
        """Execute multiple requests.

        Args:
            requests: List of request dictionaries with method, endpoint, and optional data
            parallel: Whether to execute requests in parallel

        Returns:
            List of API responses
        """
        responses = []
        if parallel:
            # Use httpx async client for parallel requests
            import asyncio

            async def make_async_request(req: Dict[str, Any]) -> httpx.Response:
                async with httpx.AsyncClient(
                    base_url=self.client.base_url,
                    timeout=self.client.timeout,
                    verify=self.client.verify,
                    headers=self.client.default_headers,
                ) as async_client:
                    method = req.get("method", "GET").upper()
                    endpoint = req.get("endpoint", "")
                    kwargs = {k: v for k, v in req.items() if k not in ["method", "endpoint"]}
                    return await async_client.request(method, endpoint, **kwargs)

            async def run_parallel():
                tasks = [make_async_request(req) for req in requests]
                return await asyncio.gather(*tasks)

            async_responses = asyncio.run(run_parallel())
            responses = [APIResponse(resp) for resp in async_responses]
        else:
            for req in requests:
                method = req.get("method", "GET").upper()
                endpoint = req.get("endpoint", "")
                kwargs = {k: v for k, v in req.items() if k not in ["method", "endpoint"]}
                response = self.client._make_request(method, endpoint, **kwargs)
                responses.append(APIResponse(response))

        return responses

