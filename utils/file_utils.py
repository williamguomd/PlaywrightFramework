"""File utility functions."""
import json
from pathlib import Path
from typing import Any, Dict

try:
    import yaml
except ImportError:
    yaml = None


def read_json(file_path: str) -> Dict[str, Any]:
    """Read JSON file.

    Args:
        file_path: Path to JSON file

    Returns:
        Dictionary with JSON data
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(file_path: str, data: Dict[str, Any]) -> None:
    """Write data to JSON file.

    Args:
        file_path: Path to JSON file
        data: Data to write
    """
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def read_yaml(file_path: str) -> Dict[str, Any]:
    """Read YAML file.

    Args:
        file_path: Path to YAML file

    Returns:
        Dictionary with YAML data

    Raises:
        ImportError: If PyYAML is not installed
    """
    if yaml is None:
        raise ImportError("PyYAML is required for YAML operations. Install it with: uv add pyyaml")
    with open(file_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def write_yaml(file_path: str, data: Dict[str, Any]) -> None:
    """Write data to YAML file.

    Args:
        file_path: Path to YAML file
        data: Data to write

    Raises:
        ImportError: If PyYAML is not installed
    """
    if yaml is None:
        raise ImportError("PyYAML is required for YAML operations. Install it with: uv add pyyaml")
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, default_flow_style=False, allow_unicode=True)


def ensure_directory(path: str) -> Path:
    """Ensure directory exists, create if it doesn't.

    Args:
        path: Directory path

    Returns:
        Path object
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path

