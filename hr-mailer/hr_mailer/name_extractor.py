"""Extract clean salutation names from raw recruiter email lists."""

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Dict, List, Optional, Tuple

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
DISPLAY_EMAIL_REGEX = re.compile(r"^(?P<display>[^<>]*?)\s*<(?P<email>[^<>]+)>\s*$")

GENERIC_PREFIXES = frozenset({
    "admin",
    "apply",
    "career",
    "careers",
    "connect",
    "contact",
    "cv",
    "hello",
    "hi",
    "hire",
    "hiring",
    "hr",
    "hrd",
    "info",
    "job",
    "jobs",
    "opportunities",
    "people",
    "recruit",
    "recruiting",
    "recruitment",
    "resume",
    "resumes",
    "staffing",
    "support",
    "ta",
    "talent",
    "talents",
    "team",
})


@dataclass(frozen=True)
class Recipient:
    """Represents a parsed recipient email and salutation name."""

    email: str
    name: str
    is_generic: bool


def load_name_overrides(path: Path) -> Dict[str, str]:
    """Load saved lowercase-email -> preferred-name overrides from JSON."""
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {
        str(k).strip().lower(): str(v).strip()
        for k, v in data.items()
        if str(k).strip() and str(v).strip()
    }


def save_name_overrides(path: Path, overrides: Dict[str, str]) -> None:
    """Persist lowercase-email -> preferred-name overrides to JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = {
        str(k).strip().lower(): str(v).strip()
        for k, v in sorted(overrides.items())
        if str(k).strip() and str(v).strip()
    }
    path.write_text(json.dumps(cleaned, indent=2) + "\n", encoding="utf-8")


def _extract_first_alpha_token(raw: str) -> str:
    """Return the leading alphabetic word from a token, splitting camelCase and digits."""
    stripped = re.sub(r"\d+$", "", raw.strip())
    if not stripped:
        return ""
    # Split camelCase like vamsiKrishna -> vamsi Krishna
    camel_parts = re.sub(r"([a-z])([A-Z])", r"\1 \2", stripped).split()
    first = re.sub(r"[^A-Za-z]", "", camel_parts[0]) if camel_parts else ""
    return first


def infer_name_from_email(
    email: str,
    display_name: Optional[str] = None,
    overrides: Optional[Dict[str, str]] = None,
) -> Tuple[str, bool]:
    """Infer a friendly salutation name and whether the address looks generic."""
    normalized = email.strip().lower()
    if overrides and normalized in overrides:
        return overrides[normalized], False

    if display_name:
        cleaned_display = display_name.strip().strip("\"'")
        if cleaned_display:
            first_word = re.split(r"[\s,]+", cleaned_display)[0]
            alpha = re.sub(r"[^A-Za-z]", "", first_word)
            if alpha and alpha.lower() not in GENERIC_PREFIXES:
                return alpha.capitalize(), False

    raw_local_part = email.strip().split("@", 1)[0]
    tokens = [tok for tok in re.split(r"[._\-+]+", raw_local_part) if tok]
    if not tokens:
        return "Hiring Team", True

    first_raw = tokens[0]
    first_clean = _extract_first_alpha_token(first_raw)
    if not first_clean or first_clean.lower() in GENERIC_PREFIXES:
        return "Hiring Team", True

    # Handle single-letter initial first like "r.suprita@..." -> check second token
    if len(first_clean) == 1 and len(tokens) > 1:
        second_clean = _extract_first_alpha_token(tokens[1])
        if second_clean and second_clean.lower() not in GENERIC_PREFIXES:
            return second_clean.capitalize(), False

    return first_clean.capitalize(), False


def _split_raw_entries(raw_text: str) -> List[str]:
    """Split raw input into candidate email entries, keeping 'Name <email>' together."""
    if not raw_text.strip():
        return []
    # First split on newlines, commas, and semicolons
    coarse = re.split(r"[\n,;]+", raw_text)
    entries: List[str] = []
    for chunk in coarse:
        item = chunk.strip()
        if not item:
            continue
        if "<" in item and ">" in item:
            entries.append(item)
        else:
            # Handle whitespace-separated emails on the same line
            entries.extend(part.strip() for part in item.split() if part.strip())
    return entries


def parse_recipients(
    raw_text: str,
    overrides: Optional[Dict[str, str]] = None,
) -> Tuple[List[Recipient], List[str]]:
    """Parse raw email text into deduplicated Recipients and invalid token list."""
    recipients: List[Recipient] = []
    invalid_tokens: List[str] = []
    seen = set()

    for entry in _split_raw_entries(raw_text):
        display_name: Optional[str] = None
        candidate = entry.strip().strip("\"'")

        match = DISPLAY_EMAIL_REGEX.match(candidate)
        if match:
            display_name = match.group("display").strip()
            candidate = match.group("email").strip()

        if not EMAIL_REGEX.match(candidate):
            invalid_tokens.append(entry)
            continue

        key = candidate.lower()
        if key in seen:
            continue
        seen.add(key)

        name, is_generic = infer_name_from_email(
            candidate,
            display_name=display_name,
            overrides=overrides,
        )
        recipients.append(Recipient(email=candidate, name=name, is_generic=is_generic))

    return recipients, invalid_tokens
