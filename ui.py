"""AppleScript dialog wrappers for date input and summaries."""

import subprocess
from datetime import datetime


def _osascript(script: str) -> str | None:
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _input_dialog(message: str, default: str = "") -> str | None:
    script = (
        f'display dialog "{message}" default answer "{default}" '
        f'buttons {{"Cancel","OK"}} default button "OK"'
    )
    raw = _osascript(script)
    if raw is None:
        return None
    prefix = "button returned:OK, text returned:"
    if raw.startswith(prefix):
        return raw[len(prefix):]
    return None


def prompt_sender(default: str) -> str | None:
    result = _input_dialog("From sender email:", default=default)
    if result is None:
        return None
    result = result.strip()
    if not result:
        show_error("Sender email cannot be blank.")
        return None
    return result


def prompt_date_range() -> tuple[datetime, datetime] | None:
    start_str = _input_dialog("Start date (MM/DD/YYYY):")
    if start_str is None:
        return None
    start_str = start_str.strip()
    try:
        start = datetime.strptime(start_str, "%m/%d/%Y")
    except ValueError:
        show_error(f"Invalid start date: {start_str}\\nExpected MM/DD/YYYY")
        return None

    end_str = _input_dialog("End date (MM/DD/YYYY) — leave blank for today:")
    if end_str is None:
        return None
    end_str = end_str.strip()
    if end_str == "":
        end = datetime.now().replace(hour=23, minute=59, second=59)
    else:
        try:
            end = datetime.strptime(end_str, "%m/%d/%Y")
        except ValueError:
            show_error(f"Invalid end date: {end_str}\\nExpected MM/DD/YYYY")
            return None

    if end < start:
        show_error("End date cannot be before start date.")
        return None

    return (start, end)


def show_summary(emails_processed: int, pdfs_printed: int, failures: list[str]) -> None:
    fail_note = ""
    if failures:
        fail_note = f"\\n{len(failures)} failed — see ~/Desktop/PrintLog.txt"
    msg = f"Printed {pdfs_printed} PDFs from {emails_processed} emails.{fail_note}"
    _osascript(
        f'display dialog "{msg}" buttons {{"OK"}} default button "OK"'
    )


def show_error(message: str) -> None:
    escaped = message.replace('"', '\\"')
    _osascript(
        f'display dialog "{escaped}" buttons {{"OK"}} default button "OK" '
        f'with icon stop'
    )
