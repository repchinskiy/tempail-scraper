import argparse
import json

import requests

BASE_URL = "http://127.0.0.1:5000"


def print_response(resp: requests.Response, label: str) -> None:
    print(f"\n=== {label} ===")
    print(f"Status: {resp.status_code}")
    try:
        data = resp.json()
    except ValueError:
        print("Non-JSON response:")
        print(resp.text)
        return

    print(json.dumps(data, indent=2, ensure_ascii=False))


def test_health():
    resp = requests.get(f"{BASE_URL}/")
    print_response(resp, "GET /")


def test_get_current_email():
    resp = requests.get(f"{BASE_URL}/api/email")
    print_response(resp, "GET /api/email")


def test_refresh_email():
    resp = requests.post(f"{BASE_URL}/api/email/refresh")
    print_response(resp, "POST /api/email/refresh")


def test_get_inbox():
    resp = requests.get(f"{BASE_URL}/api/inbox")
    print_response(resp, "GET /api/inbox")


def test_get_email_by_id(message_id: str):
    resp = requests.get(f"{BASE_URL}/api/email/{message_id}")
    print_response(resp, f"GET /api/email/{message_id}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Simple CLI tester for Tempail Flask API"
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("health", help="Call GET /")
    subparsers.add_parser("get-email", help="Call GET /api/email")
    subparsers.add_parser("refresh-email", help="Call POST /api/email/refresh")
    subparsers.add_parser("inbox", help="Call GET /api/inbox")

    email_parser = subparsers.add_parser(
        "email-by-id",
        help="Call GET /api/email/<id>",
    )
    email_parser.add_argument(
        "--id",
        required=True,
        help="Original email id, e.g. mail_3911547011",
    )

    return parser


def main():
    """
     CLI examples:
     python scripts/api_tester.py health
     python scripts/api_tester.py get-email
     python scripts/api_tester.py refresh-email
     python scripts/api_tester.py inbox
     python scripts/api_tester.py email-by-id --id mail_3911547011
    """

    parser = build_parser()
    args = parser.parse_args()

    if args.command == "health":
        test_health()
    elif args.command == "get-email":
        test_get_current_email()
    elif args.command == "refresh-email":
        test_refresh_email()
    elif args.command == "inbox":
        test_get_inbox()
    elif args.command == "email-by-id":
        test_get_email_by_id(args.id)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

    # Legacy manual mode examples:
    # test_health()
    # test_get_current_email()
    # test_refresh_email()
    # test_get_current_email()
    # test_get_inbox()
    # test_get_email_by_id("mail_3911547011")
    # test_get_email_by_id("mail_3911546982")