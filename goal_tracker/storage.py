"""Storage backends for the goal tracker.

Two backends implement the same tiny interface (read() / write(db)):

* JsonStore   - local data/goals.json (works offline, no credentials).
* SheetsStore - Google Sheets via a service account (the dashboard the user chose).

Selection rules (storage.get_store):
* GOAL_TRACKER_BACKEND=sheets, or GOAL_TRACKER_SHEET_ID set -> SheetsStore
* otherwise -> JsonStore (fallback so the agent works before Sheets is wired)
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JSON_PATH = PROJECT_ROOT / "data" / "goals.json"

# Sheet headers are also the canonical field order for the JSON backend.
GOAL_FIELDS = [
    "id",
    "title",
    "outcome",
    "why",
    "identity",
    "stretch_note",
    "first_step",
    "next_step",
    "focus_block",
    "priority",
    "status",
    "progress",
    "due_date",
    "notes",
    "created_at",
    "updated_at",
    "completed_at",
]
MILESTONE_FIELDS = ["id", "goal_id", "title", "due_date", "status", "order", "done_at"]
CHECKIN_FIELDS = [
    "id",
    "date",
    "goal_id",
    "did_today",
    "blockers",
    "next_step",
    "progress_after",
    "identity_evidence",
    "recovery",
    "energy",
    "created_at",
]

TABS = {
    "Goals": GOAL_FIELDS,
    "Milestones": MILESTONE_FIELDS,
    "Checkins": CHECKIN_FIELDS,
}

INT_FIELDS = {"progress", "progress_after", "order", "energy"}


def empty_db() -> dict[str, list[dict[str, Any]]]:
    return {"goals": [], "milestones": [], "checkins": []}


class JsonStore:
    """Local JSON file store. Safe for a single user; no external services."""

    def __init__(self, path: str | Path | None = None) -> None:
        env_path = os.getenv("GOAL_TRACKER_JSON_PATH", "").strip()
        self.path = Path(path or env_path or DEFAULT_JSON_PATH)

    def read(self) -> dict[str, list[dict[str, Any]]]:
        if not self.path.exists():
            return empty_db()
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            raise RuntimeError(f"Could not read goals file {self.path}: {exc}") from exc
        db = empty_db()
        for key in db:
            if isinstance(data.get(key), list):
                db[key] = data[key]
        return db

    def write(self, db: dict[str, list[dict[str, Any]]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)


class SheetsStore:
    """Google Sheets store. One spreadsheet, three tabs: Goals/Milestones/Checkins."""

    def __init__(self, spreadsheet: Any) -> None:
        self.spreadsheet = spreadsheet
        self._worksheets: dict[str, Any] = {}

    @classmethod
    def from_env(cls) -> "SheetsStore":
        sheet_id = os.getenv("GOAL_TRACKER_SHEET_ID", "").strip()
        if not sheet_id:
            raise RuntimeError(
                "GOAL_TRACKER_SHEET_ID is not set. Create a Google Sheet and set its ID."
            )
        try:
            import gspread
            from google.oauth2.service_account import Credentials
        except ImportError as exc:  # pragma: no cover - depends on env
            raise RuntimeError(
                "Google Sheets dependencies missing. Run: pip install gspread google-auth"
            ) from exc

        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        cred_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "").strip()
        cred_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()
        if cred_file:
            if not Path(cred_file).is_absolute():
                cred_file = str((PROJECT_ROOT / cred_file).resolve())
            creds = Credentials.from_service_account_file(cred_file, scopes=scopes)
        elif cred_json:
            creds = Credentials.from_service_account_info(json.loads(cred_json), scopes=scopes)
        else:
            raise RuntimeError(
                "Set GOOGLE_SERVICE_ACCOUNT_FILE (path to the service-account JSON) "
                "or GOOGLE_SERVICE_ACCOUNT_JSON."
            )
        client = gspread.authorize(creds)
        return cls(client.open_by_key(sheet_id))

    def _ws(self, tab: str) -> Any:
        if tab in self._worksheets:
            return self._worksheets[tab]
        headers = TABS[tab]
        try:
            ws = self.spreadsheet.worksheet(tab)
        except Exception:
            ws = self.spreadsheet.add_worksheet(title=tab, rows=200, cols=len(headers))
            ws.update([headers])
        else:
            first = ws.row_values(1)
            if first != headers:
                ws.update([headers])
        self._worksheets[tab] = ws
        return ws

    def read(self) -> dict[str, list[dict[str, Any]]]:
        db = empty_db()
        specs = (
            ("Goals", "goals", GOAL_FIELDS),
            ("Milestones", "milestones", MILESTONE_FIELDS),
            ("Checkins", "checkins", CHECKIN_FIELDS),
        )
        # Ensure tabs/headers exist (cached after the first call on this store).
        for tab, _, _ in specs:
            if tab not in self._worksheets:
                self._ws(tab)

        from gspread.utils import rowcol_to_a1

        ranges = [f"{tab}!A1:{rowcol_to_a1(1000, len(headers))}" for tab, _, headers in specs]
        responses = self.spreadsheet.values_batch_get(ranges)["valueRanges"]
        for (_, key, headers), response in zip(specs, responses):
            rows = response.get("values") or []
            records: list[dict[str, Any]] = []
            for row in rows[1:]:
                if not any(str(cell).strip() for cell in row):
                    continue
                record: dict[str, Any] = {}
                for idx, field in enumerate(headers):
                    value: Any = row[idx] if idx < len(row) else ""
                    if field in INT_FIELDS and value != "":
                        try:
                            value = int(float(value))
                        except (TypeError, ValueError):
                            value = 0
                    record[field] = value
                if record.get("id"):
                    records.append(record)
            db[key] = records
        return db

    def write(self, db: dict[str, list[dict[str, Any]]]) -> None:
        for tab, key, headers in (
            ("Goals", "goals", GOAL_FIELDS),
            ("Milestones", "milestones", MILESTONE_FIELDS),
            ("Checkins", "checkins", CHECKIN_FIELDS),
        ):
            ws = self._ws(tab)
            values = [headers]
            for record in db.get(key, []):
                values.append([str(record.get(field, "")) for field in headers])
            ws.clear()
            ws.update(values)


_STORE_CACHE: dict[tuple[str, ...], Any] = {}


def get_store() -> Any:
    """Pick the storage backend from the environment (Sheets if configured).

    Cached by configuration so repeated tool calls reuse one authorised gspread
    client instead of re-exchanging the service-account JWT every time.
    """
    backend = os.getenv("GOAL_TRACKER_BACKEND", "").strip().lower()
    sheet_id = os.getenv("GOAL_TRACKER_SHEET_ID", "").strip()
    cred_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "").strip()
    if cred_file and not Path(cred_file).is_absolute():
        cred_file = str((PROJECT_ROOT / cred_file).resolve())
    key = (
        backend,
        sheet_id,
        cred_file,
        os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip(),
        os.getenv("GOAL_TRACKER_JSON_PATH", "").strip(),
    )
    cached = _STORE_CACHE.get(key)
    if cached is not None:
        return cached
    if backend == "sheets" or (not backend and sheet_id):
        store = SheetsStore.from_env()
    elif backend in ("", "json"):
        store = JsonStore()
    else:
        raise ValueError(
            f"Unknown GOAL_TRACKER_BACKEND={backend!r}. Use 'sheets' or 'json'."
        )
    _STORE_CACHE[key] = store
    return store
