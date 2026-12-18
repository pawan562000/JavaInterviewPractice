# HR Mailer

Send individualized recruiter emails with auto-extracted first names (`Hi <Name>,`) and your attached resume — just paste raw email IDs.

## Features

- **Paste email IDs only**: Comma, newline, or space separated (e.g. `recruiter.name@company.com, hire@company.com`).
- **Auto salutation extraction**: Extracts first names (`Alice`, `Mohit`, `Prerna`) and defaults generic inboxes (`hire@`, `jobs@`, `connect@`, `hr@`) to `Hiring Team`.
- **Inline name editing + memory**: Edit any extracted name in the web table and the tool remembers it for future runs in `data/name_overrides.json`.
- **Individual emails + resume PDF**: Sends separate emails via Gmail SMTP (`smtp.gmail.com:465`) with your resume PDF attached — no recipient sees anyone else.
- **Duplicate protection**: Logs every send in `data/sent_history.json` and `data/sent_log.csv` so re-running skips already-mailed HRs.
- **Zero external dependencies**: Uses Python 3 standard library only.

## Setup

1. Copy `.env.example` to `.env` and fill in your name, phone, Gmail address, and 16-character Gmail App Password (`myaccount.google.com/apppasswords` with 2-Step Verification on).
2. Place your resume PDF in `hr-mailer/` (or set `RESUME_PATH` in `.env`, or pick a PDF in the UI).

## Quick Start (Web UI)

1. Start the app from `hr-mailer/`:
   ```bash
   python3 app.py
   ```
   This opens `http://127.0.0.1:8765` in your browser.
2. Paste your list of HR email IDs into **1. Paste HR Email IDs**.
3. Click **Dry Run (No Send)** or **Send Test to Myself** first, then click **Send Individual Emails**.

## CLI Usage

Dry run from a file of raw emails:
```bash
python3 send_emails.py --file sample_emails.example.txt --dry-run
```

Send directly from inline email IDs (requires `GMAIL_APP_PASSWORD` in `.env` or environment):
```bash
python3 send_emails.py --emails "alice.r@company.example, mohit@company.example"
```

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```
