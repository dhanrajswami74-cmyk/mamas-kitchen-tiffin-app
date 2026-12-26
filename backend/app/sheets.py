"""Google Sheets sync (optional).

Every new order/enquiry also appends a row to a Google Sheet using gspread
with a Google Cloud service account. Credentials come ONLY from env vars:
  GOOGLE_SHEET_ID                  - id from the sheet URL
  GOOGLE_SHEETS_CREDENTIALS_JSON   - service-account JSON (string or file path)
If not configured, sync is skipped gracefully (log only) - orders never crash.
"""
import json, logging, os
log = logging.getLogger("sheets")

def sheets_enabled() -> bool:
    return bool(os.getenv("GOOGLE_SHEET_ID") and os.getenv("GOOGLE_SHEETS_CREDENTIALS_JSON"))

def _worksheet(title: str):
    import gspread
    from google.oauth2.service_account import Credentials
    raw = os.environ["GOOGLE_SHEETS_CREDENTIALS_JSON"]
    info = json.loads(raw) if raw.strip().startswith("{") else json.load(open(raw))
    creds = Credentials.from_service_account_info(info, scopes=[
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"])
    book = gspread.authorize(creds).open_by_key(os.environ["GOOGLE_SHEET_ID"])
    try:
        return book.worksheet(title)
    except Exception:
        return book.add_worksheet(title=title, rows=1000, cols=12)

def append_row(sheet_title: str, row: list) -> bool:
    """Append one row. Returns True if synced, False if skipped/failed."""
    if not sheets_enabled():
        log.info("Google Sheets not configured - skipping sync for %s", sheet_title)
        return False
    try:
        _worksheet(sheet_title).append_row([str(x) for x in row])
        return True
    except Exception as e:  # never crash the order because Sheets failed
        log.warning("Google Sheets sync failed: %s", e)
        return False
