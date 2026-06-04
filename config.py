from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Config:
    BASE_URL: str
    HEADLESS: bool
    BROWSER_TIMEOUT_MS: int
    APP_HOST: str
    APP_PORT: int
    DEBUG: bool
    BROWSER_CHANNEL: str | None
    BROWSER_PROFILE_DIR: str
    USE_BROWSER_PROFILE: bool
    SLOW_MO_MS: int


def get_config() -> Config:
    browser_channel = os.getenv("BROWSER_CHANNEL", "").strip() or None

    profile_dir = os.getenv("BROWSER_PROFILE_DIR", ".browser-profile")
    profile_path = str((Path.cwd() / profile_dir).resolve())

    return Config(
        BASE_URL=os.getenv("BASE_URL", "https://tempail.com/ua/"),
        HEADLESS=os.getenv("HEADLESS", "true").lower() == "true",
        BROWSER_TIMEOUT_MS=int(os.getenv("BROWSER_TIMEOUT_MS", "15000")),
        APP_HOST=os.getenv("APP_HOST", "127.0.0.1"),
        APP_PORT=int(os.getenv("APP_PORT", "5000")),
        DEBUG=os.getenv("DEBUG", "true").lower() == "true",
        BROWSER_CHANNEL=browser_channel,
        BROWSER_PROFILE_DIR=profile_path,
        USE_BROWSER_PROFILE=os.getenv("USE_BROWSER_PROFILE", "false").lower() == "true",
        SLOW_MO_MS=int(os.getenv("SLOW_MO_MS", "0")),
    )