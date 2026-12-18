"""Configuration and template defaults for HR Mailer."""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
STATIC_DIR = PROJECT_ROOT / "static"
ENV_PATH = PROJECT_ROOT / ".env"
OVERRIDES_PATH = DATA_DIR / "name_overrides.json"
SENT_HISTORY_PATH = DATA_DIR / "sent_history.json"
SENT_LOG_CSV_PATH = DATA_DIR / "sent_log.csv"

DEFAULT_SENDER_EMAIL = "your.email@gmail.com"
DEFAULT_SENDER_NAME = "Your Name"
DEFAULT_SENDER_PHONE = "Your Phone"
DEFAULT_SUBJECT = (
    "🚀 Java Backend Developer | 4.7 YOE | Immediate Joinee | "
    "Your Next Backend Problem-Solver"
)
DEFAULT_BODY_TEMPLATE = """Hi {name},

I hope you’re doing well.

I’m interested in the Java Backend Developer opportunity. I have 4 Years 7 months of experience in backend development, building scalable applications and working on real-world business challenges.

Please find my resume attached for your consideration. I’d be happy to discuss this opportunity further.

Looking forward to hearing from you.

Best regards,
{sender_name}
{sender_phone}"""


@dataclass
class MailConfig:
    """SMTP and template settings."""

    sender_email: str
    app_password: str
    subject: str
    body_template: str
    resume_path: Optional[Path] = None


def parse_env_file(path: Path = ENV_PATH) -> Dict[str, str]:
    """Read key=value pairs from a local .env file without external dependencies."""
    if not path.exists():
        return {}
    values: Dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip().strip("\"'")
    return values


def write_env_file(sender_email: str, app_password: str, path: Path = ENV_PATH) -> None:
    """Persist Gmail SMTP credentials locally to .env while keeping other keys."""
    existing = parse_env_file(path)
    existing["GMAIL_SENDER_EMAIL"] = sender_email.strip()
    existing["GMAIL_APP_PASSWORD"] = app_password.replace(" ", "").strip()

    lines = ["# Local HR Mailer settings and credentials (never commit this file)"]
    for key, val in existing.items():
        lines.append(f"{key}={val}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_default_body(env_values: Dict[str, str]) -> str:
    """Fill sender signature placeholders in the default template from local config."""
    sender_name = env_values.get("SENDER_NAME", "").strip() or DEFAULT_SENDER_NAME
    sender_phone = env_values.get("SENDER_PHONE", "").strip() or DEFAULT_SENDER_PHONE
    return (
        DEFAULT_BODY_TEMPLATE.replace("{sender_name}", sender_name).replace(
            "{sender_phone}", sender_phone
        )
    )


def resolve_default_resume_path(
    project_root: Path = PROJECT_ROOT,
    env_values: Optional[Dict[str, str]] = None,
) -> Optional[Path]:
    """Resolve the default local resume PDF from .env or first PDF in project root."""
    env = env_values if env_values is not None else parse_env_file(project_root / ".env")
    configured = env.get("RESUME_PATH", "").strip()
    if configured:
        candidate = Path(configured)
        if not candidate.is_absolute():
            candidate = project_root / candidate
        if candidate.exists():
            return candidate
    pdfs = sorted(project_root.glob("*.pdf"))
    return pdfs[0] if pdfs else None
