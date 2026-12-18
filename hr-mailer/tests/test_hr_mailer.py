"""Unit and integration tests for HR Mailer."""

import base64
import io
import json
from pathlib import Path
import smtplib
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from hr_mailer.mailer import build_message, load_sent_history, render_body, send_campaign
from hr_mailer.name_extractor import (
    Recipient,
    load_name_overrides,
    parse_recipients,
    save_name_overrides,
)
from hr_mailer.server import HRMailerHandler
from hr_mailer.template_config import (
    DEFAULT_BODY_TEMPLATE,
    DEFAULT_SUBJECT,
    MailConfig,
    build_default_body,
)

SAMPLE_EMAILS = (
    "alice.r@company.example, mohit@company.example, avinash.g@enterprise.example, "
    "ramya.k@group.example, prasanna.d@studio.example, sriram.selvakumar@corp.example, "
    "hire@hiring.example, sivasahithya.p@tech.example, connect@agency.example, "
    "roopali.s@solutions.example, saiteja.a@tech.example, shivani.dwivedi@firm.example, "
    "pranji.sonkar@software.example, jobs@startup.example, peddollu.d@solutions.example, "
    "Naresh@sys.example, akanksha.soni@ventures.example, Prerna.jha@systems.example, "
    "srivalli.a@talent.example, aashish.tomar@systems.example, rashmi.baviskar@recruit.example, "
    "harikanavyasri.g@tech.example, vamsikrishna.p@tech.example, "
    "manikanta.vantipally@tech.example, gayatri.d@solutions.example, "
    "amrutha4@mail.example, megha.goyal@labs.example"
)


class FakeSMTP:
    """In-memory SMTP_SSL stand-in for testing campaign delivery."""

    def __init__(
        self,
        *,
        fail_auth: bool = False,
        disconnect_on_auth: bool = False,
        fail_recipient: str = "",
    ) -> None:
        self.fail_auth = fail_auth
        self.disconnect_on_auth = disconnect_on_auth
        self.fail_recipient = fail_recipient.lower()
        self.logged_in_as = None
        self.sent_messages = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def login(self, user: str, password: str) -> None:
        if self.disconnect_on_auth:
            raise smtplib.SMTPServerDisconnected("Connection unexpectedly closed")
        if self.fail_auth:
            raise smtplib.SMTPAuthenticationError(535, b"Invalid credentials")
        self.logged_in_as = (user, password)

    def send_message(self, msg) -> None:
        to_addr = str(msg["To"]).lower()
        if self.fail_recipient and to_addr == self.fail_recipient:
            raise RuntimeError("Simulated recipient rejection")
        self.sent_messages.append(msg)


class NameExtractorTests(unittest.TestCase):
    def test_parses_batch_of_27_recruiters_and_generic_inboxes(self):
        recipients, invalid = parse_recipients(SAMPLE_EMAILS)
        self.assertEqual(invalid, [])
        self.assertEqual(len(recipients), 27)

        by_email = {r.email.lower(): r for r in recipients}
        self.assertEqual(by_email["alice.r@company.example"].name, "Alice")
        self.assertFalse(by_email["alice.r@company.example"].is_generic)
        self.assertEqual(by_email["naresh@sys.example"].name, "Naresh")
        self.assertEqual(by_email["prerna.jha@systems.example"].name, "Prerna")
        self.assertEqual(by_email["hire@hiring.example"].name, "Hiring Team")
        self.assertTrue(by_email["hire@hiring.example"].is_generic)
        self.assertEqual(by_email["connect@agency.example"].name, "Hiring Team")
        self.assertEqual(by_email["jobs@startup.example"].name, "Hiring Team")
        self.assertEqual(by_email["amrutha4@mail.example"].name, "Amrutha")

    def test_handles_display_names_initials_camelcase_dupes_and_invalid(self):
        raw = (
            '"Harika G" <harikanavyasri.g@tech.example>\n'
            "r.alice@company.example; vamsiKrishna@company.example; "
            "ALICE.R@company.example; alice.r@company.example; not-an-email"
        )
        recipients, invalid = parse_recipients(raw)
        self.assertEqual(invalid, ["not-an-email"])
        self.assertEqual(len(recipients), 4)
        self.assertEqual(recipients[0].name, "Harika")
        self.assertEqual(recipients[1].name, "Alice")
        self.assertEqual(recipients[2].name, "Vamsi")
        self.assertEqual(recipients[3].name, "Alice")

    def test_overrides_persist_and_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "overrides.json"
            save_name_overrides(path, {"harikanavyasri.g@tech.example": "Harika"})
            loaded = load_name_overrides(path)
            recipients, _ = parse_recipients("harikanavyasri.g@tech.example", overrides=loaded)
            self.assertEqual(recipients[0].name, "Harika")
            self.assertFalse(recipients[0].is_generic)


class MailerTests(unittest.TestCase):
    def test_render_body_and_build_message_with_pdf(self):
        template = build_default_body({"SENDER_NAME": "Alex Dev", "SENDER_PHONE": "5550100"})
        body = render_body(template, "Alice")
        self.assertTrue(body.startswith("Hi Alice,\n"))
        self.assertIn("Alex Dev", body)
        self.assertIn("5550100", body)

        msg = build_message(
            sender_email="sender@example.com",
            recipient_email="alice.r@company.example",
            subject=DEFAULT_SUBJECT,
            body=body,
            attachment_bytes=b"%PDF-1.4 fake",
            attachment_filename="sample_resume.pdf",
        )
        self.assertEqual(msg["To"], "alice.r@company.example")
        self.assertEqual(msg["Subject"], DEFAULT_SUBJECT)
        attachments = list(msg.iter_attachments())
        self.assertEqual(len(attachments), 1)
        self.assertEqual(attachments[0].get_filename(), "sample_resume.pdf")
        self.assertEqual(attachments[0].get_content_type(), "application/pdf")

    def test_dry_run_and_deduplication_with_fake_smtp(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            resume_file = tmp_dir / "sample_resume.pdf"
            resume_file.write_bytes(b"%PDF-1.4 test")
            history_path = tmp_dir / "sent_history.json"
            csv_path = tmp_dir / "sent_log.csv"

            config = MailConfig(
                sender_email="sender@example.com",
                app_password="abcd efgh ijkl mnop",
                subject=DEFAULT_SUBJECT,
                body_template=DEFAULT_BODY_TEMPLATE,
                resume_path=resume_file,
            )
            recipients = [
                Recipient(email="alice.r@company.example", name="Alice", is_generic=False),
                Recipient(email="hire@hiring.example", name="Hiring Team", is_generic=True),
            ]

            dry_results = send_campaign(
                recipients,
                config,
                dry_run=True,
                history_path=history_path,
                csv_path=csv_path,
                smtp_factory=lambda: self.fail("SMTP must not be opened during dry-run"),
            )
            self.assertEqual([r.status for r in dry_results], ["DRY_RUN", "DRY_RUN"])

            fake_smtp = FakeSMTP()
            sent_results = send_campaign(
                recipients,
                config,
                delay_seconds=0,
                history_path=history_path,
                csv_path=csv_path,
                smtp_factory=lambda: fake_smtp,
            )
            self.assertEqual([r.status for r in sent_results], ["SENT", "SENT"])
            self.assertEqual(fake_smtp.logged_in_as, ("sender@example.com", "abcdefghijklmnop"))
            self.assertEqual(len(fake_smtp.sent_messages), 2)
            self.assertIn("Hi Alice,", fake_smtp.sent_messages[0].get_body().get_content())
            self.assertIn("Hi Hiring Team,", fake_smtp.sent_messages[1].get_body().get_content())

            history = load_sent_history(history_path)
            self.assertIn("alice.r@company.example", history)
            self.assertTrue(csv_path.exists())

            second_run = send_campaign(
                recipients,
                config,
                delay_seconds=0,
                history_path=history_path,
                csv_path=csv_path,
                smtp_factory=lambda: self.fail("Should skip all already-sent rows"),
            )
            self.assertEqual([r.status for r in second_run], ["SKIPPED", "SKIPPED"])

    def test_partial_failure_and_auth_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            config = MailConfig(
                sender_email="sender@example.com",
                app_password="abcd",
                subject="Test",
                body_template="Hi {name},",
            )
            recipients = [
                Recipient(email="a@example.com", name="A", is_generic=False),
                Recipient(email="b@example.com", name="B", is_generic=False),
            ]
            partial_smtp = FakeSMTP(fail_recipient="a@example.com")
            res = send_campaign(
                recipients,
                config,
                delay_seconds=0,
                history_path=tmp_dir / "h.json",
                csv_path=tmp_dir / "l.csv",
                smtp_factory=lambda: partial_smtp,
            )
            self.assertEqual([r.status for r in res], ["FAILED", "SENT"])

            with self.assertRaises(smtplib.SMTPAuthenticationError):
                send_campaign(
                    recipients,
                    config,
                    delay_seconds=0,
                    skip_already_sent=False,
                    history_path=tmp_dir / "h2.json",
                    csv_path=tmp_dir / "l2.csv",
                    smtp_factory=lambda: FakeSMTP(fail_auth=True),
                )

            with self.assertRaises(smtplib.SMTPAuthenticationError):
                send_campaign(
                    recipients,
                    config,
                    delay_seconds=0,
                    skip_already_sent=False,
                    history_path=tmp_dir / "h3.json",
                    csv_path=tmp_dir / "l3.csv",
                    smtp_factory=lambda: FakeSMTP(disconnect_on_auth=True),
                )


class _InMemorySocket:
    """In-memory socket stand-in for invoking BaseHTTPRequestHandler without TCP."""

    def __init__(self, raw_request: bytes) -> None:
        self._rbuf = io.BytesIO(raw_request)
        self._wbuf = io.BytesIO()

    def makefile(self, mode: str, *args, **kwargs):
        return self._rbuf if "r" in mode else self._wbuf

    def sendall(self, data: bytes) -> None:
        self._wbuf.write(data)

    def response_bytes(self) -> bytes:
        return self._wbuf.getvalue()


class _DummyServer:
    server_name = "localhost"
    server_port = 8765


def _dispatch_http(method: str, path: str, payload: dict = None, **handler_kwargs):
    body_bytes = json.dumps(payload).encode("utf-8") if payload is not None else b""
    headers = [f"{method} {path} HTTP/1.1", "Host: localhost"]
    if payload is not None:
        headers.append("Content-Type: application/json")
        headers.append(f"Content-Length: {len(body_bytes)}")
    raw_req = ("\r\n".join(headers) + "\r\n\r\n").encode("utf-8") + body_bytes

    sock = _InMemorySocket(raw_req)
    HRMailerHandler(sock, ("127.0.0.1", 0), _DummyServer(), **handler_kwargs)
    raw_resp = sock.response_bytes()
    head, body = raw_resp.split(b"\r\n\r\n", 1)
    status_line = head.split(b"\r\n", 1)[0].decode("ascii")
    status_code = int(status_line.split()[1])
    return status_code, body


class ServerTests(unittest.TestCase):
    def test_http_endpoints_parse_preview_and_send(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            resume = tmp_dir / "sample_resume.pdf"
            resume.write_bytes(b"%PDF-1.4 resume")
            fake_smtp = FakeSMTP()

            handler_opts = {
                "static_dir": PROJECT_ROOT / "static",
                "env_path": tmp_dir / ".env",
                "overrides_path": tmp_dir / "overrides.json",
                "history_path": tmp_dir / "sent_history.json",
                "csv_path": tmp_dir / "sent_log.csv",
                "default_resume_path": resume,
                "smtp_factory": lambda: fake_smtp,
                "delay_seconds": 0,
            }

            status, body = _dispatch_http("GET", "/", **handler_opts)
            self.assertEqual(status, 200)
            self.assertIn(b"HR Mailer", body)

            status, body = _dispatch_http("GET", "/api/defaults", **handler_opts)
            self.assertEqual(status, 200)
            defaults = json.loads(body.decode("utf-8"))
            self.assertEqual(defaults["sender_email"], "your.email@gmail.com")
            self.assertEqual(defaults["default_resume_name"], "sample_resume.pdf")

            parse_payload = {"emails_text": "harikanavyasri.g@tech.example, hire@hiring.example"}
            status, body = _dispatch_http("POST", "/api/parse", parse_payload, **handler_opts)
            self.assertEqual(status, 200)
            parsed = json.loads(body.decode("utf-8"))
            self.assertEqual(len(parsed["recipients"]), 2)
            self.assertEqual(parsed["recipients"][1]["name"], "Hiring Team")

            send_payload = {
                "recipients": [
                    {"email": "harikanavyasri.g@tech.example", "name": "Harika"}
                ],
                "sender_email": "sender@example.com",
                "app_password": "xxxx yyyy zzzz wwww",
                "save_credentials": True,
                "subject": DEFAULT_SUBJECT,
                "body_template": DEFAULT_BODY_TEMPLATE,
                "attachment": {
                    "filename": "Custom_Resume.pdf",
                    "base64": base64.b64encode(b"%PDF-1.4 custom").decode("ascii"),
                },
            }
            status, body = _dispatch_http("POST", "/api/send", send_payload, **handler_opts)
            self.assertEqual(status, 200)
            send_data = json.loads(body.decode("utf-8"))
            self.assertTrue(send_data["ok"])
            self.assertEqual(send_data["summary"]["sent"], 1)
            self.assertEqual(len(fake_smtp.sent_messages), 1)
            self.assertIn("Hi Harika,", fake_smtp.sent_messages[0].get_body().get_content())

            # Re-parsing remembers override ("Harika") and already_sent=True
            status, body = _dispatch_http("POST", "/api/parse", parse_payload, **handler_opts)
            self.assertEqual(status, 200)
            reparsed = json.loads(body.decode("utf-8"))
            self.assertEqual(reparsed["recipients"][0]["name"], "Harika")
            self.assertTrue(reparsed["recipients"][0]["already_sent"])

            # Send Test to Myself works even with empty recipients list
            test_payload = {
                "recipients": [],
                "sender_email": "sender@example.com",
                "app_password": "xxxx yyyy zzzz wwww",
                "test_only": True,
                "subject": DEFAULT_SUBJECT,
                "body_template": DEFAULT_BODY_TEMPLATE,
            }
            status, body = _dispatch_http("POST", "/api/send", test_payload, **handler_opts)
            self.assertEqual(status, 200)
            test_data = json.loads(body.decode("utf-8"))
            self.assertEqual(test_data["summary"]["sent"], 1)
            self.assertEqual(fake_smtp.sent_messages[-1]["To"], "sender@example.com")

            status, body = _dispatch_http("GET", "/api/sample-emails", **handler_opts)
            self.assertEqual(status, 200)
            self.assertIn("emails_text", json.loads(body.decode("utf-8")))


if __name__ == "__main__":
    unittest.main()
