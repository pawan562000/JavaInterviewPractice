#!/usr/bin/env python3
"""CLI tool to send personalized HR emails from a raw list of email IDs."""

import argparse
import os
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from hr_mailer.mailer import send_campaign  # noqa: E402
from hr_mailer.name_extractor import load_name_overrides, parse_recipients  # noqa: E402
from hr_mailer.template_config import (  # noqa: E402
    DEFAULT_SENDER_EMAIL,
    DEFAULT_SUBJECT,
    MailConfig,
    OVERRIDES_PATH,
    build_default_body,
    parse_env_file,
    resolve_default_resume_path,
)


def main() -> int:
    env_values = parse_env_file()
    default_resume = resolve_default_resume_path(PROJECT_ROOT, env_values)

    parser = argparse.ArgumentParser(
        description="Parse HR email IDs, infer salutation names, and mail individually."
    )
    parser.add_argument("--emails", help="Raw comma/newline-separated email IDs")
    parser.add_argument("--file", type=Path, help="Text file containing raw email IDs")
    parser.add_argument("--resume", type=Path, default=default_resume, help="Path to resume PDF")
    parser.add_argument(
        "--sender",
        help="Sender Gmail address (defaults to .env or your.email@gmail.com)",
    )
    parser.add_argument("--subject", default=DEFAULT_SUBJECT, help="Email subject")
    parser.add_argument("--delay", type=float, default=1.2, help="Delay seconds between emails")
    parser.add_argument("--dry-run", action="store_true", help="Preview recipients & names without sending")
    parser.add_argument("--force", action="store_true", help="Send even if already in sent history")
    args = parser.parse_args()

    raw_text = ""
    if args.emails:
        raw_text += args.emails + "\n"
    if args.file:
        raw_text += args.file.read_text(encoding="utf-8")
    if not raw_text.strip():
        print("Paste HR email IDs (press Ctrl+D when done):", file=sys.stderr)
        raw_text = sys.stdin.read()

    overrides = load_name_overrides(OVERRIDES_PATH)
    recipients, invalid = parse_recipients(raw_text, overrides=overrides)
    if invalid:
        print(f"Ignored invalid tokens: {', '.join(invalid)}", file=sys.stderr)
    if not recipients:
        print("No valid email addresses found.", file=sys.stderr)
        return 1

    sender_email = (
        args.sender
        or os.environ.get("GMAIL_SENDER_EMAIL", "").strip()
        or env_values.get("GMAIL_SENDER_EMAIL", "").strip()
        or DEFAULT_SENDER_EMAIL
    )
    app_password = (
        os.environ.get("GMAIL_APP_PASSWORD", "").strip()
        or env_values.get("GMAIL_APP_PASSWORD", "").strip()
    )

    config = MailConfig(
        sender_email=sender_email,
        app_password=app_password,
        subject=args.subject,
        body_template=build_default_body(env_values),
        resume_path=args.resume,
    )

    results = send_campaign(
        recipients,
        config,
        dry_run=args.dry_run,
        skip_already_sent=not args.force,
        delay_seconds=args.delay,
    )
    for res in results:
        print(f"[{res.status}] Hi {res.name}, -> {res.email} ({res.detail})")
    return 1 if any(r.status == "FAILED" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
