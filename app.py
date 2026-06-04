from flask import Flask

from config import get_config
from scraper.schemas import success_response, error_response
from scraper.tempail_client import TempailClient
from utils.errors import TempailError
from utils.logger import setup_logger

config = get_config()
logger = setup_logger("tempail.api")
app = Flask(__name__)
client = TempailClient()


@app.get("/")
def index():
    logger.info("Health endpoint called")
    return success_response(
        data={
            "service": "Tempail Scraper API",
            "version": "0.1.0",
            "routes": {
                "health": "GET /",
                "current_email": "GET /api/email",
                "inbox": "GET /api/inbox",
                "email_by_id": "GET /api/email/<message_id>",
                "refresh_email": "POST /api/email/refresh",
            },
        },
        message="API is running",
        status_code=200,
    )


@app.get("/api/email")
def get_current_email():
    try:
        email = client.get_current_email()
        return success_response(
            data={"email": email},
            message="Current temporary email fetched successfully",
            status_code=200,
        )
    except TempailError as exc:
        logger.exception("Failed to fetch current email")
        return error_response(
            message="Failed to fetch current temporary email",
            status_code=500,
            details={"reason": str(exc)},
        )


@app.get("/api/inbox")
def get_inbox():
    try:
        emails = client.get_inbox()
        return success_response(
            data={"emails": emails},
            message="Inbox fetched successfully",
            status_code=200,
        )
    except TempailError as exc:
        logger.exception("Failed to fetch inbox")
        return error_response(
            message="Failed to fetch inbox",
            status_code=500,
            details={"reason": str(exc)},
        )


# @app.get("/api/email/<message_id>")
# def get_email_by_id(message_id: str):
#     # TODO: implement fetching specific email content by id.
#     return success_response(
#         data={"id": message_id, "email": None},
#         message="Not implemented yet",
#         status_code=501,
#     )


@app.get("/api/email/<message_id>")
def get_email_by_id(message_id: str):
    try:
        email = client.get_email_by_id(message_id)
        return success_response(
            data=email,
            message="Email content fetched successfully",
            status_code=200,
        )
    except TempailError as exc:
        logger.exception("Failed to fetch email content for id=%s", message_id)
        return error_response(
            message="Failed to fetch email content",
            status_code=500,
            details={"reason": str(exc), "id": message_id},
        )

@app.post("/api/email/refresh")
def refresh_email():
    try:
        email = client.refresh_email()
        return success_response(
            data={"email": email},
            message="Temporary email refreshed successfully",
            status_code=200,
        )
    except TempailError as exc:
        logger.exception("Failed to refresh email")
        return error_response(
            message="Failed to refresh temporary email",
            status_code=500,
            details={"reason": str(exc)},
        )

if __name__ == "__main__":
    app.run(
        host=config.APP_HOST,
        port=config.APP_PORT,
        debug=config.DEBUG,
        use_reloader=False,
        threaded=False,
    )