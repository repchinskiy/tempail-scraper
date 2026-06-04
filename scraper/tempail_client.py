from config import get_config
from scraper.browser import BrowserManager
from utils.errors import RefreshEmailError, PageLoadError, InboxFetchError, EmailContentError
from utils.logger import setup_logger


class TempailClient:
    def __init__(self):
        self.config = get_config()
        self.logger = setup_logger("tempail.client")
        self.browser_manager = BrowserManager()

    def open_page(self) -> None:
        """Debug-only helper: open Tempail and pause execution in Playwright Inspector."""
        try:
            page = self.browser_manager.get_page()
            self.logger.info("Opening Tempail page for debugging: %s", self.config.BASE_URL)
            page.goto(self.config.BASE_URL, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)
            self.logger.info("Pausing page for debugging")
            page.pause()
        except Exception as exc:
            self.logger.exception("Failed to open debug page")
            raise PageLoadError(str(exc)) from exc

    def get_current_email(self) -> str:
        """Return the current temporary email address from the page."""
        try:
            page = self.browser_manager.get_page()
            self.logger.info("Opening Tempail page: %s", self.config.BASE_URL)
            page.goto(self.config.BASE_URL, wait_until="domcontentloaded")
            page.wait_for_timeout(3_000)
            email_input = page.locator("#eposta_adres")
            email_input.wait_for(state="visible", timeout=self.config.BROWSER_TIMEOUT_MS)
            email = email_input.input_value().strip()
            if not email:
                raise PageLoadError("Email input is visible but value is empty")
            self.logger.info("Email found from #eposta_adres: %s", email)
            return email
        except Exception as exc:
            self.logger.exception("Failed to get current email")
            if isinstance(exc, PageLoadError):
                raise
            raise PageLoadError(str(exc)) from exc

    def refresh_email(self) -> str:
        """Refresh the temporary email address and return the new value."""
        try:
            page = self.browser_manager.get_page()

            self.logger.info("Opening Tempail page: %s", self.config.BASE_URL)
            page.goto(self.config.BASE_URL, wait_until="domcontentloaded")
            page.wait_for_timeout(3_000)
            email_input = page.locator("#eposta_adres")
            email_input.wait_for(state="visible", timeout=self.config.BROWSER_TIMEOUT_MS)

            old_email = email_input.input_value().strip()
            self.logger.info("Current temp email: %s", old_email)
            if not old_email:
                raise PageLoadError("Current temp email is empty before refresh")

            # refresh_button = page.locator("div.menu-dikey a.yenile-link")
            refresh_button = page.locator("div.menu-dikey a.yoket-link")
            # <a class="yoket-link"><i class="fa fa-trashcan"></i><em>Видалити</em></a>

            # body > section.tam-konteyner.yesil-bg.no-padding > div.ana-konteyner.gecici-mail > div > div.menu-dikey > a.yenile-link
            # /html/body/section[1]/div[2]/div/div[4]/a[2]
            # <a class="yenile-link"><i class="fa fa-reload"></i><em>оновлення</em></a>

            refresh_button.wait_for(state="visible", timeout=self.config.BROWSER_TIMEOUT_MS)
            self.logger.info("Refreshing clicking refresh button")
            refresh_button.click()
            # self.logger.info("Pausing page for debugging")
            # page.pause()
            # return old_email

            page.wait_for_function(
                """
                (old_email) => {
                    const input = document.querySelector('#eposta_adres');
                    return input &&
                        input.value &&
                        input.value.trim() !== '' &&
                        input.value !== old_email;
                }
                """,
                arg=old_email,
                timeout=self.config.BROWSER_TIMEOUT_MS,
            )

            new_email = email_input.input_value().strip()
            if not new_email or new_email == old_email:
                raise RefreshEmailError("Temp email did not change after refresh")
            self.logger.info("Email refreshed: %s -> %s", old_email, new_email)
            return new_email

        except Exception as exc:
            self.logger.exception("Failed to refresh temp email")
            if isinstance(exc, (RefreshEmailError, PageLoadError)):
                raise
            raise RefreshEmailError(str(exc)) from exc

    def get_inbox(self) -> list[dict[str, str]]:
        """Return a list of received emails from the inbox page."""
        try:
            page = self.browser_manager.get_page()
            self.logger.info("Opening Tempail page: %s", self.config.BASE_URL)
            page.goto(self.config.BASE_URL, wait_until="domcontentloaded")
            page.wait_for_timeout(3_000)
            inbox_container = page.locator("ul.mailler")
            inbox_container.wait_for(state="visible", timeout=self.config.BROWSER_TIMEOUT_MS)
            inbox_items = page.locator("ul.mailler li.mail")
            count = inbox_items.count()
            emails = []
            for index in range(count):
                item = inbox_items.nth(index)
                message_id = (item.get_attribute("id") or "").strip()
                sender = (item.locator("div.gonderen").text_content() or "").strip()
                subject = (item.locator("div.baslik").text_content() or "").strip()
                received_time = (item.locator("div.zaman").text_content() or "").strip()
                emails.append(
                    {
                        "id": message_id,
                        "sender": sender,
                        "subject": subject,
                        "time": received_time,
                    }
                )
            self.logger.info("Inbox fetched successfully: %s emails", len(emails))
            return emails
        except Exception as exc:
            self.logger.exception("Failed to fetch inbox")
            raise InboxFetchError(str(exc)) from exc

    def get_email_by_id(self, message_id: str) -> dict[str, str]:
        """Return full content of a specific email by id."""
        try:
            page = self.browser_manager.get_page()
            email_url = f"{self.config.BASE_URL}{message_id}/"
            self.logger.info("Opening email page: %s", email_url)
            page.goto(email_url, wait_until="domcontentloaded")
            iframe = page.locator("iframe#iframe")
            iframe.wait_for(state="visible", timeout=self.config.BROWSER_TIMEOUT_MS)
            iframe_src = iframe.get_attribute("src")
            if not iframe_src:
                raise EmailContentError("Email iframe src not found")
            iframe_src = iframe_src.strip()
            self.logger.info("Opening email iframe content: %s", iframe_src)
            page.goto(iframe_src, wait_until="domcontentloaded")
            body_locator = page.locator("div[dir='ltr']:not([class])").first
            body_locator.wait_for(state="visible", timeout=self.config.BROWSER_TIMEOUT_MS)
            body = (body_locator.text_content() or "").strip()
            if not body:
                raise EmailContentError("Email body is empty or not found")
            return {
                "id": message_id,
                "body": body,
            }
        except Exception as exc:
            self.logger.exception("Failed to fetch email content for id=%s", message_id)
            if isinstance(exc, EmailContentError):
                raise
            raise EmailContentError(str(exc)) from exc

    def close(self) -> None:
        """Release browser resources used by the client."""
        self.browser_manager.stop()


if __name__ == "__main__":
    client = TempailClient()

    try:
        # client.open_page()
        email = client.get_current_email()
        # refresh_email = client.refresh_email()
        # inbox = client.get_inbox()
        # print(inbox)
        # mail_content = client.get_email_by_id("mail_3911546224")
        # print(mail_content)
    finally:
        client.close()
