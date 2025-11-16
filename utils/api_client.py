"""REST API client for API testing."""
import json
import logging
from typing import Any, Dict, Optional, Union

import httpx

from config import settings
from utils.logger_utils import setup_logger

logger = setup_logger()


class APIClient:
    """HTTP client for REST API testing."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: Optional[int] = None,
        headers: Optional[Dict[str, str]] = None,
        verify: Optional[bool] = None,
    ):
        """Initialize API client.

        Args:
            base_url: Base URL for API requests
            timeout: Request timeout in seconds
            headers: Default headers for all requests
            verify: Whether to verify SSL certificates
        """
        self.base_url = base_url or settings.api_base_url
        self.timeout = timeout or settings.api_timeout
        self.verify = verify if verify is not None else settings.api_verify_ssl
        self.default_headers = {**settings.api_default_headers, **(headers or {})}
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            verify=self.verify,
            headers=self.default_headers,
        )

    def _log_request(
        self, method: str, url: str, headers: Optional[Dict], data: Optional[Any]
    ) -> None:
        """Log API request details.

        Args:
            method: HTTP method
            url: Request URL
            headers: Request headers
            data: Request data
        """
        logger.info(f"API Request: {method} {url}")
        if headers:
            logger.debug(f"Headers: {headers}")
        if data:
            logger.debug(f"Request Body: {data}")

    def _log_response(self, response: httpx.Response) -> None:
        """Log API response details.

        Args:
            response: HTTP response object
        """
        logger.info(f"API Response: {response.status_code} {response.reason_phrase}")
        try:
            logger.debug(f"Response Body: {response.json()}")
        except Exception:
            logger.debug(f"Response Body: {response.text[:500]}")

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        data: Optional[Union[str, bytes, Dict]] = None,
        files: Optional[Dict] = None,
    ) -> httpx.Response:
        """Make HTTP request.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: API endpoint path
            params: Query parameters
            headers: Additional headers
            json_data: JSON request body
            data: Form data or raw data
            files: Files to upload

        Returns:
            HTTP response object
        """
        url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        request_headers = {**self.default_headers, **(headers or {})}

        self._log_request(method, url, request_headers, json_data or data)

        try:
            response = self.client.request(
                method=method.upper(),
                url=endpoint,
                params=params,
                headers=request_headers,
                json=json_data,
                data=data,
                files=files,
            )
            self._log_response(response)
            return response
        except httpx.RequestError as e:
            logger.error(f"Request failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise

    def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Send GET request.

        Args:
            endpoint: API endpoint path
            params: Query parameters
            headers: Additional headers

        Returns:
            HTTP response object
        """
        return self._make_request("GET", endpoint, params=params, headers=headers)

    def post(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        data: Optional[Union[str, bytes, Dict]] = None,
        headers: Optional[Dict[str, str]] = None,
        files: Optional[Dict] = None,
    ) -> httpx.Response:
        """Send POST request.

        Args:
            endpoint: API endpoint path
            json_data: JSON request body
            data: Form data or raw data
            headers: Additional headers
            files: Files to upload

        Returns:
            HTTP response object
        """
        return self._make_request(
            "POST", endpoint, json_data=json_data, data=data, headers=headers, files=files
        )

    def put(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        data: Optional[Union[str, bytes, Dict]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Send PUT request.

        Args:
            endpoint: API endpoint path
            json_data: JSON request body
            data: Form data or raw data
            headers: Additional headers

        Returns:
            HTTP response object
        """
        return self._make_request(
            "PUT", endpoint, json_data=json_data, data=data, headers=headers
        )

    def patch(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        data: Optional[Union[str, bytes, Dict]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Send PATCH request.

        Args:
            endpoint: API endpoint path
            json_data: JSON request body
            data: Form data or raw data
            headers: Additional headers

        Returns:
            HTTP response object
        """
        return self._make_request(
            "PATCH", endpoint, json_data=json_data, data=data, headers=headers
        )

    def delete(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Send DELETE request.

        Args:
            endpoint: API endpoint path
            params: Query parameters
            headers: Additional headers

        Returns:
            HTTP response object
        """
        return self._make_request("DELETE", endpoint, params=params, headers=headers)

    def head(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Send HEAD request.

        Args:
            endpoint: API endpoint path
            params: Query parameters
            headers: Additional headers

        Returns:
            HTTP response object
        """
        return self._make_request("HEAD", endpoint, params=params, headers=headers)

    def options(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Send OPTIONS request.

        Args:
            endpoint: API endpoint path
            params: Query parameters
            headers: Additional headers

        Returns:
            HTTP response object
        """
        return self._make_request("OPTIONS", endpoint, params=params, headers=headers)

    def set_auth_token(self, token: str, header_name: str = "Authorization") -> None:
        """Set authentication token in default headers.

        Args:
            token: Authentication token
            header_name: Header name for token
        """
        self.default_headers[header_name] = f"Bearer {token}"
        # Update client headers
        self.client.headers.update(self.default_headers)

    def clear_auth_token(self, header_name: str = "Authorization") -> None:
        """Clear authentication token from headers.

        Args:
            header_name: Header name to clear
        """
        self.default_headers.pop(header_name, None)
        # Update client headers
        self.client.headers.update(self.default_headers)

    def close(self) -> None:
        """Close the HTTP client."""
        self.client.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


class APIResponse:
    """Wrapper for API response with helper methods."""

    def __init__(self, response: httpx.Response):
        """Initialize API response wrapper.

        Args:
            response: HTTP response object
        """
        self.response = response
        self.status_code = response.status_code
        self.headers = dict(response.headers)
        self._json = None
        self._text = None

    @property
    def json(self) -> Dict[str, Any]:
        """Get response as JSON.

        Returns:
            Response JSON data

        Raises:
            ValueError: If response is not valid JSON
        """
        if self._json is None:
            try:
                self._json = self.response.json()
            except Exception as e:
                raise ValueError(f"Response is not valid JSON: {e}")
        return self._json

    @property
    def text(self) -> str:
        """Get response as text.

        Returns:
            Response text
        """
        if self._text is None:
            self._text = self.response.text
        return self._text

    @property
    def content(self) -> bytes:
        """Get response content as bytes.

        Returns:
            Response content
        """
        return self.response.content

    def assert_status_code(self, expected_status: int) -> "APIResponse":
        """Assert response status code.

        Args:
            expected_status: Expected status code

        Returns:
            Self for method chaining

        Raises:
            AssertionError: If status code doesn't match
        """
        assert (
            self.status_code == expected_status
        ), f"Expected status {expected_status}, got {self.status_code}"
        return self

    def assert_json_schema(self, schema: Dict[str, Any]) -> "APIResponse":
        """Assert response matches JSON schema.

        Args:
            schema: JSON schema to validate against

        Returns:
            Self for method chaining

        Raises:
            AssertionError: If response doesn't match schema
        """
        try:
            from jsonschema import validate

            validate(instance=self.json, schema=schema)
        except ImportError:
            logger.warning("jsonschema not available, skipping schema validation")
        except Exception as e:
            raise AssertionError(f"JSON schema validation failed: {e}")
        return self

    def assert_json_path(self, json_path: str, expected_value: Any) -> "APIResponse":
        """Assert value at JSON path.

        Args:
            json_path: JSON path (e.g., "data.user.name")
            expected_value: Expected value

        Returns:
            Self for method chaining

        Raises:
            AssertionError: If value doesn't match
        """
        data = self.json
        keys = json_path.split(".")
        for key in keys:
            if isinstance(data, dict):
                data = data.get(key)
            else:
                raise AssertionError(f"Path {json_path} not found in response")
        assert data == expected_value, f"Expected {expected_value} at {json_path}, got {data}"
        return self

    def assert_header(self, header_name: str, expected_value: str) -> "APIResponse":
        """Assert response header value.

        Args:
            header_name: Header name
            expected_value: Expected header value

        Returns:
            Self for method chaining

        Raises:
            AssertionError: If header doesn't match
        """
        actual_value = self.headers.get(header_name)
        assert (
            actual_value == expected_value
        ), f"Expected header {header_name}={expected_value}, got {actual_value}"
        return self

    def assert_contains(self, text: str) -> "APIResponse":
        """Assert response contains text.

        Args:
            text: Text to search for

        Returns:
            Self for method chaining

        Raises:
            AssertionError: If text not found
        """
        assert text in self.text, f"Response does not contain '{text}'"
        return self

