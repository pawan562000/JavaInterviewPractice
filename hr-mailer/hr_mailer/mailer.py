"""Build, preview, and send personalized emails via Gmail SMTP."""

import csv
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from email.message import EmailMessage
import json
import mimetypes
from pathlib import Path
import smtplib
import ssl
import time
from typing import Callable, Dict, Iterable, List, Optional

from hr_mailer.name_extractor import Recipient
from hr_mailer.template_config import MailConfig, SENT_HISTORY_PATH, SENT_LOG_CSV_PATH

GMAIL_SMTP_HOST = "smtp.gmail.com"
GMAIL_SMTP_PORT = 465


@dataclass
class SendResult:
    """Outcome for a single recipient in a campaign."""

    email: str
    name: str
    status: str  # SENT, SKIPPED, DRY_RUN, FAILED
    detail: str = ""
    rendered_body: str = ""


def render_body(template: str, name: str) -> str:
    """Substitute the recipient name placeholder into the email body template."""
    safe_name = (name or "Hiring Team").strip() or "Hiring Team"
    rendered = template.replace("{{name}}", safe_name).replace("{name}", safe_name)
    rendered = rendered.replace("@Name", safe_name)
    return rendered


def build_message(
    sender_email: str,
    recipient_email: str,
    subject: str,
    body: str,
    attachment_path: Optional[Path] = None,
    attachment_bytes: Optional[bytes] = None,
    attachment_filename: Optional[str] = None,
) -> EmailMessage:
    """Construct a UTF-8 EmailMessage with optional PDF/file attachment."""
    msg = EmailMessage()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.set_content(body, charset="utf-8")

    payload: Optional[bytes] = None
    filename: Optional[str] = attachment_filename

    if attachment_bytes is not None:
        payload = attachment_bytes
        filename = filename or "attachment.pdf"
    elif attachment_path is not None:
        payload = attachment_path.read_bytes()
        filename = filename or attachment_path.name

    if payload is not None and filename is not None:
        mime_type, _ = mimetypes.guess_type(filename)
        if mime_type and "/" in mime_type:
            maintype, subtype = mime_type.split("/", 1)
        else:
            maintype, subtype = "application", "octet-stream"
        msg.add_attachment(
            payload,
            maintype=maintype,
            subtype=subtype,
            filename=filename,
        )

    return msg


def load_sent_history(path: Path = SENT_HISTORY_PATH) -> Dict[str, dict]:
    """Load map of lowercase email -> latest sent metadata."""
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _record_sent_entry(
    email: str,
    name: str,
    subject: str,
    status: str,
    detail: str = "",
    history_path: Path = SENT_HISTORY_PATH,
    csv_path: Path = SENT_LOG_CSV_PATH,
) -> None:
    """Append send outcome to CSV log and update JSON sent history on success."""
    timestamp = datetime.now(timezone.utc).isoformat()
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if write_header:
            writer.writerow(["TimestampUTC", "Name", "Email", "Status", "Subject", "Detail"])
        writer.writerow([timestamp, name, email, status, subject, detail])

    if status == "SENT":
        history = load_sent_history(history_path)
        history[email.strip().lower()] = {
            "email": email.strip(),
            "name": name,
            "subject": subject,
            "sent_at": timestamp,
        }
        history_path.parent.mkdir(parents=True, exist_ok=True)
        history_path.write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")


def _default_smtp_factory() -> smtplib.SMTP_SSL:
    context = ssl.create_default_context()
    return smtplib.SMTP_SSL(GMAIL_SMTP_HOST, GMAIL_SMTP_PORT, context=context, timeout=30)


def send_campaign(
    recipients: Iterable[Recipient],
    config: MailConfig,
    *,
    dry_run: bool = False,
    skip_already_sent: bool = True,
    delay_seconds: float = 1.2,
    attachment_bytes: Optional[bytes] = None,
    attachment_filename: Optional[str] = None,
    history_path: Path = SENT_HISTORY_PATH,
    csv_path: Path = SENT_LOG_CSV_PATH,
    smtp_factory: Optional[Callable[[], smtplib.SMTP_SSL]] = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> List[SendResult]:
    """Send personalized emails individually to all recipients (or dry-run)."""
    recipient_list = list(recipients)
    history = load_sent_history(history_path) if skip_already_sent else {}
    results: List[SendResult] = []

    if config.resume_path is not None and attachment_bytes is None:
        if not config.resume_path.exists():
            raise FileNotFoundError(f"Resume file not found: {config.resume_path}")

    if dry_run:
        for rec in recipient_list:
            key = rec.email.strip().lower()
            body = render_body(config.body_template, rec.name)
            if skip_already_sent and key in history:
                results.append(
                    SendResult(
                        email=rec.email,
                        name=rec.name,
                        status="SKIPPED",
                        detail=f"Already sent at {history[key].get('sent_at', '')}",
                        rendered_body=body,
                    )
                )
            else:
                results.append(
                    SendResult(
                        email=rec.email,
                        name=rec.name,
                        status="DRY_RUN",
                        detail="Ready to send",
                        rendered_body=body,
                    )
                )
        return results

    if not config.sender_email.strip():
        raise ValueError("Sender Gmail address is required.")
    if not config.app_password.strip():
        raise ValueError("Gmail App Password is required.")

    # Separate already-sent rows before opening SMTP connection
    pending: List[Recipient] = []
    for rec in recipient_list:
        key = rec.email.strip().lower()
        body = render_body(config.body_template, rec.name)
        if skip_already_sent and key in history:
            results.append(
                SendResult(
                    email=rec.email,
                    name=rec.name,
                    status="SKIPPED",
                    detail=f"Already sent at {history[key].get('sent_at', '')}",
                    rendered_body=body,
                )
            )
        else:
            pending.append(rec)

    if not pending:
        return results

    factory = smtp_factory or _default_smtp_factory
    clean_password = config.app_password.replace(" ", "").strip()

    with factory() as smtp:
        try:
            smtp.login(config.sender_email.strip(), clean_password)
        except smtplib.SMTPServerDisconnected as exc:
            # Gmail drops the socket on the follow-up AUTH attempt right after a 535 rejection.
            raise smtplib.SMTPAuthenticationError(
                535,
                b"Gmail rejected login and closed the connection. Use a 16-letter Gmail App Password.",
            ) from exc
        for idx, rec in enumerate(pending):
            body = render_body(config.body_template, rec.name)
            try:
                msg = build_message(
                    sender_email=config.sender_email.strip(),
                    recipient_email=rec.email.strip(),
                    subject=config.subject,
                    body=body,
                    attachment_path=config.resume_path,
                    attachment_bytes=attachment_bytes,
                    attachment_filename=attachment_filename,
                )
                smtp.send_message(msg)
                _record_sent_entry(
                    email=rec.email,
                    name=rec.name,
                    subject=config.subject,
                    status="SENT",
                    detail="Delivered to Gmail SMTP",
                    history_path=history_path,
                    csv_path=csv_path,
                )
                results.append(
                    SendResult(
                        email=rec.email,
                        name=rec.name,
                        status="SENT",
                        detail="Delivered to Gmail SMTP",
                        rendered_body=body,
                    )
                )
            except Exception as exc:
                detail = str(exc)
                _record_sent_entry(
                    email=rec.email,
                    name=rec.name,
                    subject=config.subject,
                    status="FAILED",
                    detail=detail,
                    history_path=history_path,
                    csv_path=csv_path,
                )
                results.append(
                    SendResult(
                        email=rec.email,
                        name=rec.name,
                        status="FAILED",
                        detail=detail,
                        rendered_body=body,
                    )
                )

            if delay_seconds > 0 and idx < len(pending) - 1:
                sleep_fn(delay_seconds)

    return results


def results_to_dicts(results: List[SendResult]) -> List[dict]:
    """Serialize SendResult list for JSON responses."""
    return [asdict(item) for item in results]
