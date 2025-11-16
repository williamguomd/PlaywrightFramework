"""Configuration settings for the test framework."""
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Browser Configuration
    browser: Literal["chromium", "firefox", "webkit"] = "chromium"
    headless: bool = True
    slow_mo: int = 0  # milliseconds
    timeout: int = 30000  # milliseconds
    viewport_width: int = 1920
    viewport_height: int = 1080

    # Test Configuration
    base_url: str = "https://example.com"
    screenshot_on_failure: bool = True
    video_on_failure: bool = False
    screenshot_path: str = "screenshots"
    video_path: str = "videos"

    # API Configuration
    api_base_url: str = "https://api.example.com"
    api_timeout: int = 30  # seconds
    api_verify_ssl: bool = True
    api_default_headers: dict = {}

    # Parallel Execution
    workers: int = 1

    # Retry Configuration
    max_retries: int = 2
    retry_delay: int = 1  # seconds

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def screenshot_dir(self) -> Path:
        """Get screenshot directory path."""
        return Path(self.screenshot_path)

    @property
    def video_dir(self) -> Path:
        """Get video directory path."""
        return Path(self.video_path)


# Global settings instance
settings = Settings()

