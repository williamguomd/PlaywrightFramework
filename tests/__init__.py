"""Tests package."""
from tests.base_test import BaseTest, PageTest, RestAPITest

# PageTest is now an alias for BaseTest for backward compatibility
__all__ = ["BaseTest", "PageTest", "RestAPITest"]

