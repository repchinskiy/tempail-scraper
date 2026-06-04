from pathlib import Path

from playwright.sync_api import sync_playwright, Playwright, Browser, BrowserContext, Page
from playwright_stealth import Stealth

from config import get_config
from utils.errors import BrowserStartupError
from utils.logger import setup_logger


class BrowserManager:
    def __init__(self):
        self.config = get_config()
        self.logger = setup_logger("tempail.browser")
        self.playwright: Playwright | None = None
        self.browser: Browser | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None
        self.stealth = Stealth()

    def start(self) -> Page:
        if self.page is not None:
            return self.page

        try:
            self.logger.info("Starting Playwright browser")
            self.playwright = sync_playwright().start()

            launch_kwargs = {
                "headless": self.config.HEADLESS,
                "slow_mo": self.config.SLOW_MO_MS,
            }

            if self.config.BROWSER_CHANNEL:
                launch_kwargs["channel"] = self.config.BROWSER_CHANNEL
                self.logger.info("Using browser channel: %s", self.config.BROWSER_CHANNEL)

            if self.config.USE_BROWSER_PROFILE:
                profile_dir = Path(self.config.BROWSER_PROFILE_DIR)
                profile_dir.mkdir(parents=True, exist_ok=True)

                self.logger.info("Using persistent profile: %s", profile_dir)

                self.context = self.playwright.chromium.launch_persistent_context(
                    user_data_dir=str(profile_dir),
                    **launch_kwargs,
                )
                pages = self.context.pages
                self.page = pages[0] if pages else self.context.new_page()
            else:
                self.browser = self.playwright.chromium.launch(**launch_kwargs)
                self.context = self.browser.new_context()
                self.page = self.context.new_page()

            self.page.set_default_timeout(self.config.BROWSER_TIMEOUT_MS)
            self.stealth.apply_stealth_sync(self.page)

            return self.page

        except Exception as exc:
            self.logger.exception("Failed to start browser")
            self.stop()
            raise BrowserStartupError(str(exc)) from exc

    def get_page(self) -> Page:
        if self.page is None:
            return self.start()
        return self.page

    def stop(self):
        if self.page is not None:
            # self.page.close()
            self.page = None

        if self.context is not None:
            self.context.close()
            self.context = None

        if self.browser is not None:
            self.browser.close()
            self.browser = None

        if self.playwright is not None:
            self.playwright.stop()
            self.playwright = None