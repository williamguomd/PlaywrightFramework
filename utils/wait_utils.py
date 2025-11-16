"""Wait utility functions."""
import time
from typing import Any, Callable, Optional


def wait_for_condition(
    condition: Callable[[], bool],
    timeout: float = 10.0,
    poll_interval: float = 0.5,
    error_message: Optional[str] = None,
) -> bool:
    """Wait for a condition to become true.

    Args:
        condition: Callable that returns True when condition is met
        timeout: Maximum time to wait in seconds
        poll_interval: Time between checks in seconds
        error_message: Custom error message if timeout occurs

    Returns:
        True if condition is met, False if timeout

    Raises:
        TimeoutError: If condition is not met within timeout
    """
    start_time = time.time()
    while time.time() - start_time < timeout:
        if condition():
            return True
        time.sleep(poll_interval)

    error_msg = error_message or f"Condition not met within {timeout} seconds"
    raise TimeoutError(error_msg)


def wait_for_function(
    func: Callable,
    timeout: float = 10.0,
    poll_interval: float = 0.5,
    expected_result: Optional[Any] = None,
) -> Any:
    """Wait for a function to return a specific result.

    Args:
        func: Function to call
        timeout: Maximum time to wait in seconds
        poll_interval: Time between checks in seconds
        expected_result: Expected result (None means any truthy value)

    Returns:
        Function result

    Raises:
        TimeoutError: If function doesn't return expected result within timeout
    """
    start_time = time.time()
    while time.time() - start_time < timeout:
        result = func()
        if expected_result is None:
            if result:
                return result
        elif result == expected_result:
            return result
        time.sleep(poll_interval)

    raise TimeoutError(f"Function did not return expected result within {timeout} seconds")

