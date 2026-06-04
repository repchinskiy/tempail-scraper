# Tempail Scraper

A simple Python Flask REST API that automates interaction with [tempail.com](https://tempail.com/ua/).

The application can:
- generate a temporary email,
- retrieve inbox messages,
- retrieve email content by id,
- refresh the current temporary email.

Repository: [github.com/repchinskiy/tempail-scraper](https://github.com/repchinskiy/tempail-scraper)

## Tech stack

- Python
- Flask
- Playwright
- Docker
- Docker Compose
- Gunicorn

## Project structure

```text
tempail-scraper/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── scraper/
│   ├── browser.py
│   ├── schemas.py
│   └── tempail_client.py
├── scripts/
│   └── api_tester.py
└── utils/
    ├── errors.py
    └── logger.py
```

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/api/email` | Get current temporary email |
| GET | `/api/inbox` | Get inbox messages |
| GET | `/api/email/<message_id>` | Get email content by id |
| POST | `/api/email/refresh` | Refresh temporary email |

## Requirements

Before running the project locally, make sure you have:
- Python 3.11+
- pip
- Docker
- Docker Compose

## Environment variables

Create a `.env` file in the project root.
You can use `.env.example` as a template.

Important for Docker:

```env
APP_HOST=0.0.0.0
APP_PORT=5000
DEBUG=false
```

## Local run

1. Clone the repository:

```bash
git clone https://github.com/repchinskiy/tempail-scraper.git
cd tempail-scraper
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
playwright install --with-deps chromium
```

4. Create `.env` from `.env.example` and update values if needed.

5. Run the application:

```bash
python app.py
```

## Run with Docker Compose

1. Build and start the service:

```bash
docker compose up --build -d
```

2. Check logs:

```bash
docker compose logs -f
```

3. Stop the service:

```bash
docker compose down
```

## Run with Docker only

Build the image:

```bash
docker build -t tempail-scraper .
```

Run the container:

```bash
docker run --rm -p 5000:5000 --env-file .env tempail-scraper
```

## Test the API

### Using curl

Health check:

```bash
curl http://127.0.0.1:5000/
```

Get current email:

```bash
curl http://127.0.0.1:5000/api/email
```

Get inbox:

```bash
curl http://127.0.0.1:5000/api/inbox
```

Refresh email:

```bash
curl -X POST http://127.0.0.1:5000/api/email/refresh
```

Get email by id:

```bash
curl http://127.0.0.1:5000/api/email/mail_3911547011
```

### Using the API tester

The project includes a small CLI tester in `scripts/api_tester.py`.

Examples:

```bash
python scripts/api_tester.py health
python scripts/api_tester.py get-email
python scripts/api_tester.py refresh-email
python scripts/api_tester.py inbox
python scripts/api_tester.py email-by-id --id mail_3911547011
```

## Notes

- Email message ids are used in their original format, for example `mail_3911547011`.
- The same id format is used consistently across inbox and email-by-id endpoints.
- The application uses a single stateful Tempail client instance during runtime.
- Gunicorn is used in Docker instead of the Flask development server.

## Example workflow

1. Start the API.
2. Request the current temporary email.
3. Use that email for registration or testing.
4. Check the inbox.
5. Open a specific message by id.
6. Refresh the email when needed.

## License

This project is provided for test task / educational purposes.
