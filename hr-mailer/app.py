#!/usr/bin/env python3
"""Launch the local HR Mailer web app and open it in the browser."""

import argparse
from pathlib import Path
import sys
import threading
import webbrowser

# Ensure project root is on sys.path when executed directly
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from hr_mailer.server import create_app_server  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Start the HR Mailer local web UI.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Port number (default: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open the browser")
    args = parser.parse_args()

    server = create_app_server(host=args.host, port=args.port)
    url = f"http://{args.host}:{args.port}"
    print(f"HR Mailer running at {url}  (Press Ctrl+C to stop)")

    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down HR Mailer.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
