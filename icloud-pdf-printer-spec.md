# BUILD SPEC: iCloud PDF Auto-Print for Mac

## MISSION
Build a macOS `.app` that Bob double-clicks to automatically print every PDF attachment from his iCloud inbox within a selected date range. After each email's PDFs are printed successfully, the email is moved to an iCloud folder called `PRINTED-OUT`. Fire-and-forget — no review step.

---

## STACK
- **Language:** Python 3.11+
- **Libraries:**
  - `imaplib` (stdlib) — iCloud IMAP access
  - `email` (stdlib) — parse MIME attachments
  - `keyring` (pip) — read iCloud credentials from macOS Keychain
  - `subprocess` (stdlib) — call `lpr` and `osascript`
- **Packaging:** Platypus (https://sveinbjorn.org/platypus) — wraps Python script as double-clickable `.app`
- **Printing:** macOS `lpr` command to the default printer

---

## iCLOUD IMAP SETTINGS
| Setting | Value |
|---|---|
| Server | `imap.mail.me.com` |
| Port | `993` (SSL/TLS required) |
| Username | Full iCloud address (e.g. `bob@icloud.com`) |
| Password | **App-specific password** (NOT regular Apple ID password) |
| Inbox folder | `INBOX` |
| Destination folder | `PRINTED-OUT` (auto-created on first run) |
| MOVE extension | iCloud supports RFC 6851 — use `UID MOVE` for clean moves |

---

## FOLDER STRUCTURE
```
icloud-pdf-printer/
├── main.py              # entry point + orchestration
├── imap_client.py       # connect, search, fetch PDFs, move emails
├── printer.py           # lpr wrapper + pacing + retry
├── ui.py                # AppleScript dialogs (date picker, summary)
├── config.py            # constants
├── setup_keychain.py    # one-time: stores iCloud creds in Keychain
├── requirements.txt     # keyring
└── README.md            # Bob's setup instructions
```

---

## MODULE SPECS

### `config.py`
```python
import os

IMAP_SERVER = "imap.mail.me.com"
IMAP_PORT = 993
PRINTED_FOLDER = "PRINTED-OUT"
KEYCHAIN_SERVICE = "icloud-pdf-printer"
LOG_PATH = os.path.expanduser("~/Desktop/PrintLog.txt")
PRINT_DELAY_SECONDS = 0.5
IMAP_TIMEOUT = 30
```

### `ui.py`
Two functions using `osascript`:

- `prompt_date_range() -> tuple[datetime, datetime] | None`
  - Dialog 1: "Start date (MM/DD/YYYY):" — required text input
  - Dialog 2: "End date (MM/DD/YYYY) — leave blank for today:" — optional
  - Validates format, returns `(start, end)` datetimes, or `None` if user cancels
- `show_summary(emails_processed: int, pdfs_printed: int, failures: list[str])`
  - Final popup: *"Printed {pdfs_printed} PDFs from {emails_processed} emails. {len(failures)} failed — see ~/Desktop/PrintLog.txt"*
- `show_error(message: str)` — modal popup for fatal errors

### `setup_keychain.py` (run ONCE per Mac)
- AppleScript prompts for iCloud email + app-specific password
- Stores both via `keyring.set_password(KEYCHAIN_SERVICE, "email", email)` and `keyring.set_password(KEYCHAIN_SERVICE, "password", app_password)`
- Success popup confirms write

### `imap_client.py`
```python
class ICloudClient:
    def __init__(self, email: str, app_password: str): ...

    def connect(self) -> None:
        # imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT, timeout=IMAP_TIMEOUT)
        # login(email, app_password)
        # select INBOX

    def ensure_printed_folder(self) -> None:
        # LIST to check if PRINTED-OUT exists
        # If not, CREATE it

    def search_by_date(self, start: datetime, end: datetime) -> list[bytes]:
        # UID SEARCH with SINCE + BEFORE
        # Date format: DD-Mon-YYYY (e.g. 01-Jan-2026)
        # NOTE: IMAP BEFORE is EXCLUSIVE — add 1 day to end date
        # Returns list of UIDs

    def fetch_pdfs(self, uid: bytes) -> tuple[str, list[tuple[str, bytes]]]:
        # UID FETCH (RFC822)
        # Parse with email.message_from_bytes()
        # Walk parts, filter for filename.lower().endswith('.pdf')
        # Returns (subject, [(filename, pdf_bytes), ...])

    def move_to_printed(self, uid: bytes) -> None:
        # Try UID MOVE first
        # Fallback: UID COPY + UID STORE +FLAGS \Deleted + EXPUNGE

    def disconnect(self) -> None: ...
```

### `printer.py`
```python
def print_pdf(pdf_bytes: bytes, filename: str) -> bool:
    # Write pdf_bytes to /tmp/{uuid}_{safe_filename}
    # subprocess.run(["lpr", tmp_path], check=True, timeout=30)
    # Remove tmp file
    # Return True on success, False on any exception (log the error)

def print_batch(pdfs: list[tuple[str, bytes]]) -> tuple[int, list[str]]:
    # Loop, call print_pdf, sleep PRINT_DELAY_SECONDS between each
    # Return (success_count, list_of_failed_filenames)
```

### `main.py` (orchestration)
```
1. Load email + password from Keychain
   - If missing: show error "Run setup_keychain first" and exit
2. prompt_date_range() — exit if cancelled
3. Initialize ICloudClient, connect, ensure_printed_folder
4. uids = search_by_date(start, end)
   - If empty: show_summary with zeros and exit
5. Open log file for append
6. For each uid:
     subject, pdfs = fetch_pdfs(uid)
     if not pdfs: log "no PDFs"; continue
     successes, failures = print_batch(pdfs)
     if failures: log failures, DO NOT move email (stays in inbox for retry)
     else: move_to_printed(uid); log success
7. disconnect
8. show_summary(...)
```

---

## LOGGING
Append to `~/Desktop/PrintLog.txt`:
```
===== RUN 2026-04-18 14:32:07 =====
Date range: 04/01/2026 to 04/18/2026
Emails matched: 163

[UID 4821] "Invoice 9923" | 3 PDFs printed | moved to PRINTED-OUT
[UID 4822] "Contract Docs" | 2 PDFs printed | moved to PRINTED-OUT
[UID 4823] "Permit Attached" | 1 of 3 PDFs printed | FAILED: lpr timeout on permit_b.pdf | email left in inbox
...

Total: 487 PDFs printed, 2 failed
```

---

## ERROR HANDLING
| Case | Behavior |
|---|---|
| Missing Keychain creds | Popup → "Run setup_keychain.app first" → exit |
| IMAP auth fail | Popup → "Login failed. Re-run setup_keychain." → exit |
| Network drop mid-run | Retry connection 3x with 2s, 4s, 8s backoff; if still failing, log and exit |
| `lpr` fails on a PDF | Skip that PDF, log failure, **do NOT move the email** (keeps it in inbox for retry) |
| Email with zero PDFs | Log "no PDFs found", skip, do not move |
| User cancels date dialog | Exit cleanly, no popup |
| Zero results in range | Popup → "0 emails found in that range" → exit |

---

## PACKAGING WITH PLATYPUS
1. Install Platypus: `brew install --cask platypus`
2. Create app:
   - **App Name:** `Print PDFs`
   - **Script path:** `main.py`
   - **Interpreter:** `/usr/bin/env python3`
   - **Interface:** None (script handles its own AppleScript dialogs)
   - **Accept dropped items:** No
   - **Bundled files:** include `imap_client.py`, `printer.py`, `ui.py`, `config.py`
3. Build → produces `Print PDFs.app`
4. Repeat for `setup_keychain.py` → produces `Setup iCloud.app`

---

## BOB'S ONE-TIME SETUP (put this in README.md)
1. Install Python 3.11+: `brew install python@3.11` (or from python.org)
2. Install keyring: `pip3 install keyring`
3. Generate iCloud app-specific password:
   - Go to https://appleid.apple.com → Sign In
   - Navigate to **Sign-In and Security** → **App-Specific Passwords**
   - Click **+**, label it "PDF Printer", copy the generated password
4. Double-click `Setup iCloud.app` → enter iCloud email + that app password
5. Drag `Print PDFs.app` to Desktop
6. Verify default printer: **System Settings** → **Printers & Scanners** → set default

---

## BOB'S DAILY USE
1. Double-click `Print PDFs.app`
2. Type start date (MM/DD/YYYY) → OK
3. Type end date or leave blank → OK
4. Walk away
5. Summary popup when finished

---

## BUILD ORDER (for Claude Code)
1. `config.py` — constants
2. `setup_keychain.py` + test it writes/reads correctly
3. `imap_client.py` — test `connect`, `search_by_date`, `fetch_pdfs` against a real iCloud account with 1-2 test emails
4. `printer.py` — test with a known PDF, confirm `lpr` output
5. `ui.py` — test AppleScript dialogs render properly
6. `main.py` — wire it all together, test end-to-end with 2-3 emails before 200
7. Package both scripts with Platypus
8. Deploy to Bob's Mac

## CRITICAL GOTCHAS TO AVOID
- **IMAP `BEFORE` is exclusive** — add 1 day to end date or last day gets missed
- **iCloud requires app-specific password** — regular Apple ID password will fail silently or throw cryptic errors
- **Filename encoding** — attachment filenames can be RFC 2047 encoded; use `email.header.decode_header()` before checking `.pdf` extension
- **Duplicate prevention** — only move email to `PRINTED-OUT` if ALL its PDFs printed successfully; partial failures stay in inbox
- **Print queue overload** — 0.5s delay between jobs is required; without it, CUPS can drop jobs on bursts of 100+
- **Platypus bundle** — if `keyring` isn't bundled, use `py2app` instead, or write a `run.sh` launcher that activates a venv first
