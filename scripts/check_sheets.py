"""Check the Google Sheets connection and create the tabs if needed.

Run after sharing the Sheet with the service account email as Editor:
    .\\.venv\\Scripts\\python.exe scripts\\check_sheets.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from goal_tracker.storage import SheetsStore  # noqa: E402


def main() -> int:
    sheet_id = os.getenv("GOAL_TRACKER_SHEET_ID", "").strip()
    cred_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "").strip()
    if cred_file and not Path(cred_file).is_absolute():
        os.environ["GOOGLE_SERVICE_ACCOUNT_FILE"] = str(ROOT / cred_file)
    print(f"Sheet ID: {sheet_id or '(not set)'}")
    try:
        store = SheetsStore.from_env()
    except Exception as exc:
        detail = getattr(exc, "message", None) or str(exc) or repr(exc)
        print(f"FAILED to open the Sheet: {type(exc).__name__}: {detail}")
        print(
            "Most likely the Sheet is not shared yet. Open the Sheet -> Share -> "
            "add goal-tracker@happy-hunter-systems.iam.gserviceaccount.com as Editor."
        )
        return 1
    print(f"Opened Sheet: {store.spreadsheet.title}")
    db = store.read()
    for tab in ("Goals", "Milestones", "Checkins"):
        print(f"  {tab}: {len(db[tab.lower()])} rows")
    print("OK - Google Sheets connection works.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
