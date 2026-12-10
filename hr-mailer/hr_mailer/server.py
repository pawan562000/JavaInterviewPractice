"""Local HTTP server and JSON API for the HR Mailer web UI."""

import base64
from functools import partial
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import smtplib
from typing import Any, Callable, Dict, Optional, Tuple

from hr_mailer.mailer import (
    load_sent_history,
    render_body,
    results_to_dicts,
    send_campaign,
)
from hr_mailer.name_extractor import (
    Recipient,
    infer_name_from_email,
    load_name_overrides,
    parse_recipients,
    save_name_overrides,
)
from hr_mailer.template_config import (
    DEFAULT_SENDER_EMAIL,
    DEFAULT_SUBJECT,
    ENV_PATH,
    MailConfig,
    OVERRIDES_PATH,
    PROJECT_ROOT,
    SENT_HISTORY_PATH,
    SENT_LOG_CSV_PATH,
    STATIC_DIR,
    build_default_body,
    parse_env_file,
    resolve_default_resume_path,
    write_env_file,
)


def _resolve_credentials(
    body: Dict[str, Any],
    env_path: Path,
) -> Tuple[str, str]:
    """Resolve sender email and app password from request, env vars, or .env."""
    env_values = parse_env_file(env_path)
    sender = (
        str(body.get("sender_email") or "").strip()
        or os.environ.get("GMAIL_SENDER_EMAIL", "").strip()
        or env_values.get("GMAIL_SENDER_EMAIL", "").strip()
        or DEFAULT_SENDER_EMAIL
    )
    password = (
        str(body.get("app_password") or "").strip()
        or os.environ.get("GMAIL_APP_PASSWORD", "").strip()
        or env_values.get("GMAIL_APP_PASSWORD", "").strip()
    )
    return sender, password


class HRMailerHandler(BaseHTTPRequestHandler):
    """HTTP request handler serving static UI and JSON API endpoints."""

    def __init__(
        self,
        *args: Any,
        static_dir: Path = STATIC_DIR,
        env_path: Path = ENV_PATH,
        overrides_path: Path = OVERRIDES_PATH,
        history_path: Path = SENT_HISTORY_PATH,
        csv_path: Path = SENT_LOG_CSV_PATH,
        default_resume_path: Optional[Path] = None,
        smtp_factory: Optional[Callable[[], smtplib.SMTP_SSL]] = None,
        delay_seconds: float = 1.2,
        **kwargs: Any,
    ) -> None:
        self.static_dir = static_dir
        self.env_path = env_path
        self.overrides_path = overrides_path
        self.history_path = history_path
        self.csv_path = csv_path
        self.default_resume_path = default_resume_path
        self.smtp_factory = smtp_factory
        self.delay_seconds = delay_seconds
        super().__init__(*args, **kwargs)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        """Silence noisy default stderr request logging during tests/UI runs."""
        return

    def _send_json(self, payload: Dict[str, Any], status: int = HTTPStatus.OK) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object.")
        return data

    def do_GET(self) -> None:  # noqa: N802
        if self.path in ("/", "/index.html"):
            index_file = self.static_dir / "index.html"
            if not index_file.exists():
                self._send_json({"error": "UI file missing"}, HTTPStatus.NOT_FOUND)
                return
            content = index_file.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        if self.path == "/api/defaults":
            env_values = parse_env_file(self.env_path)
            sender = (
                os.environ.get("GMAIL_SENDER_EMAIL", "").strip()
                or env_values.get("GMAIL_SENDER_EMAIL", "").strip()
                or DEFAULT_SENDER_EMAIL
            )
            has_password = bool(
                os.environ.get("GMAIL_APP_PASSWORD", "").strip()
                or env_values.get("GMAIL_APP_PASSWORD", "").strip()
            )
            history = load_sent_history(self.history_path)
            resolved_resume = (
                self.default_resume_path
                if self.default_resume_path is not None and self.default_resume_path.exists()
                else resolve_default_resume_path(PROJECT_ROOT, env_values)
            )
            resume_name = resolved_resume.name if resolved_resume else None
            sample_file = PROJECT_ROOT / "sample_emails.txt"
            self._send_json(
                {
                    "sender_email": sender,
                    "has_saved_password": has_password,
                    "subject": env_values.get("DEFAULT_SUBJECT", "").strip() or DEFAULT_SUBJECT,
                    "body_template": build_default_body(env_values),
                    "default_resume_name": resume_name,
                    "has_sample_emails": sample_file.exists(),
                    "sent_count": len(history),
                }
            )
            return

        if self.path == "/api/sample-emails":
            sample_file = PROJECT_ROOT / "sample_emails.txt"
            text = sample_file.read_text(encoding="utf-8") if sample_file.exists() else ""
            self._send_json({"emails_text": text})
            return

        self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:  # noqa: N802
        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json({"error": f"Invalid JSON request: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        if self.path == "/api/parse":
            self._handle_parse(body)
        elif self.path == "/api/preview":
            self._handle_preview(body)
        elif self.path == "/api/send":
            self._handle_send(body)
        elif self.path == "/api/clear-history":
            if self.history_path.exists():
                self.history_path.unlink()
            self._send_json({"ok": True, "sent_count": 0})
        else:
            self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def _handle_parse(self, body: Dict[str, Any]) -> None:
        raw_text = str(body.get("emails_text") or "")
        overrides = load_name_overrides(self.overrides_path)
        history = load_sent_history(self.history_path)
        recipients, invalid_tokens = parse_recipients(raw_text, overrides=overrides)
        rows = []
        for rec in recipients:
            sent_info = history.get(rec.email.lower())
            rows.append(
                {
                    "email": rec.email,
                    "name": rec.name,
                    "is_generic": rec.is_generic,
                    "already_sent": sent_info is not None,
                    "sent_at": sent_info.get("sent_at", "") if sent_info else "",
                }
            )
        self._send_json({"recipients": rows, "invalid_tokens": invalid_tokens})

    def _handle_preview(self, body: Dict[str, Any]) -> None:
        env_values = parse_env_file(self.env_path)
        name = str(body.get("name") or "Hiring Team")
        subject = str(body.get("subject") or DEFAULT_SUBJECT)
        template = str(body.get("body_template") or build_default_body(env_values))
        self._send_json(
            {
                "subject": subject,
                "rendered_body": render_body(template, name),
            }
        )

    def _handle_send(self, body: Dict[str, Any]) -> None:
        test_only = bool(body.get("test_only", False))
        raw_recipients = body.get("recipients") or []
        if not isinstance(raw_recipients, list) or (not raw_recipients and not test_only):
            self._send_json(
                {"error": "Please add at least one valid HR email address."},
                HTTPStatus.BAD_REQUEST,
            )
            return

        recipients = []
        for item in raw_recipients:
            if not isinstance(item, dict):
                continue
            email = str(item.get("email") or "").strip()
            name = str(item.get("name") or "").strip() or "Hiring Team"
            if email:
                recipients.append(Recipient(email=email, name=name, is_generic=False))

        if not recipients and not test_only:
            self._send_json(
                {"error": "No valid recipients provided."},
                HTTPStatus.BAD_REQUEST,
            )
            return

        sender_email, app_password = _resolve_credentials(body, self.env_path)
        dry_run = bool(body.get("dry_run", False))
        skip_already_sent = bool(body.get("skip_already_sent", True))
        attach_resume = bool(body.get("attach_resume", True))

        # Persist any manual salutation edits so future runs remember them automatically.
        overrides = load_name_overrides(self.overrides_path)
        overrides_changed = False
        for rec in recipients:
            default_name, _ = infer_name_from_email(rec.email)
            if rec.name != default_name:
                overrides[rec.email.lower()] = rec.name
                overrides_changed = True
        if overrides_changed:
            save_name_overrides(self.overrides_path, overrides)

        attachment_bytes: Optional[bytes] = None
        attachment_filename: Optional[str] = None
        resume_path: Optional[Path] = None

        if attach_resume:
            uploaded = body.get("attachment")
            env_values = parse_env_file(self.env_path)
            fallback_resume = (
                self.default_resume_path
                if self.default_resume_path is not None and self.default_resume_path.exists()
                else resolve_default_resume_path(PROJECT_ROOT, env_values)
            )
            if isinstance(uploaded, dict) and uploaded.get("base64"):
                try:
                    attachment_bytes = base64.b64decode(str(uploaded["base64"]))
                except Exception as exc:
                    self._send_json(
                        {"error": f"Invalid attachment encoding: {exc}"},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                attachment_filename = str(uploaded.get("filename") or "Resume.pdf")
            elif fallback_resume is not None:
                resume_path = fallback_resume
            else:
                self._send_json(
                    {"error": "No resume PDF found. Please attach a PDF file."},
                    HTTPStatus.BAD_REQUEST,
                )
                return

        if test_only:
            sample_name = recipients[0].name if recipients else "Hiring Team"
            recipients = [Recipient(email=sender_email, name=sample_name, is_generic=False)]
            skip_already_sent = False

        env_values = parse_env_file(self.env_path)
        config = MailConfig(
            sender_email=sender_email,
            app_password=app_password,
            subject=str(body.get("subject") or DEFAULT_SUBJECT),
            body_template=str(body.get("body_template") or build_default_body(env_values)),
            resume_path=resume_path,
        )

        try:
            results = send_campaign(
                recipients,
                config,
                dry_run=dry_run,
                skip_already_sent=skip_already_sent,
                delay_seconds=0 if test_only else self.delay_seconds,
                attachment_bytes=attachment_bytes,
                attachment_filename=attachment_filename,
                history_path=self.history_path,
                csv_path=self.csv_path,
                smtp_factory=self.smtp_factory,
            )
        except smtplib.SMTPAuthenticationError:
            self._send_json(
                {
                    "error": (
                        "Gmail rejected the login. Regular Google passwords do not work — "
                        "create a 16-letter App Password at myaccount.google.com/apppasswords "
                        "(letters only, no numbers or symbols) and paste it into Box 3."
                    )
                },
                HTTPStatus.UNAUTHORIZED,
            )
            return
        except Exception as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return

        if not dry_run and body.get("save_credentials") and sender_email and app_password:
            write_env_file(sender_email, app_password, self.env_path)

        summary = {
            "sent": sum(1 for r in results if r.status == "SENT"),
            "skipped": sum(1 for r in results if r.status == "SKIPPED"),
            "failed": sum(1 for r in results if r.status == "FAILED"),
            "dry_run": sum(1 for r in results if r.status == "DRY_RUN"),
        }
        self._send_json(
            {
                "ok": True,
                "results": results_to_dicts(results),
                "summary": summary,
            }
        )


def create_app_server(
    host: str = "127.0.0.1",
    port: int = 8765,
    **handler_kwargs: Any,
) -> ThreadingHTTPServer:
    """Create a configured ThreadingHTTPServer instance."""
    handler_cls = partial(HRMailerHandler, **handler_kwargs)
    return ThreadingHTTPServer((host, port), handler_cls)
