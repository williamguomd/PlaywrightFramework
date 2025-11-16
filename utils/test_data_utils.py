"""Test data utility functions."""
import json
import random
import string
from pathlib import Path
from typing import Any, Dict, Optional


def generate_random_string(length: int = 10, prefix: str = "") -> str:
    """Generate a random string.

    Args:
        length: Length of the random string
        prefix: Optional prefix to add

    Returns:
        Random string
    """
    random_str = "".join(random.choices(string.ascii_letters + string.digits, k=length))
    return f"{prefix}{random_str}" if prefix else random_str


def generate_random_email(domain: str = "example.com") -> str:
    """Generate a random email address.

    Args:
        domain: Email domain

    Returns:
        Random email address
    """
    username = generate_random_string(8)
    return f"{username}@{domain}"


def generate_random_number(min_value: int = 0, max_value: int = 1000) -> int:
    """Generate a random number.

    Args:
        min_value: Minimum value
        max_value: Maximum value

    Returns:
        Random number
    """
    return random.randint(min_value, max_value)


def load_test_data(file_path: str, key: Optional[str] = None) -> Any:
    """Load test data from JSON file.

    Args:
        file_path: Path to JSON file
        key: Optional key to extract specific data

    Returns:
        Test data (dict or specific value if key provided)
    """
    data_path = Path("test_data") / file_path
    if not data_path.exists():
        raise FileNotFoundError(f"Test data file not found: {data_path}")

    with open(data_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data.get(key) if key else data


def get_test_data_path(file_name: str) -> Path:
    """Get path to test data file.

    Args:
        file_name: Test data file name

    Returns:
        Path to test data file
    """
    return Path("test_data") / file_name

