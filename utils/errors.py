class TempailError(Exception):
    """Base application error."""


class BrowserStartupError(TempailError):
    """Browser failed to start."""


class PageLoadError(TempailError):
    """Page failed to load."""


class EmailNotFoundError(TempailError):
    """Requested email was not found."""


class InboxEmptyError(TempailError):
    """Inbox has no emails yet."""


class RefreshEmailError(TempailError):
    """Failed to refresh temp email."""

class InboxFetchError(TempailError):
    """Raised when inbox parsing fails."""

class EmailContentError(TempailError):
    """Raised when fetching or parsing email content fails."""