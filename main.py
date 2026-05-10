#!/usr/bin/env python3
"""iCloud PDF Auto-Print: fetch PDF attachments and send them to the default printer."""

import subprocess
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import KEYCHAIN_SERVICE, LOG_PATH, DEFAULT_SENDER
from imap_client import ICloudClient
from printer import print_batch
from ui import prompt_sender, prompt_date_range, show_summary, show_error


def load_credentials() -> tuple[str, str] | None:
    import keyring
    email = keyring.get_password(KEYCHAIN_SERVICE, "email")
    password = keyring.get_password(KEYCHAIN_SERVICE, "password")
    if not email or not password:
        return None
    return (email, password)


def main() -> None:
    creds = None
    try:
        creds = load_credentials()
    except Exception:
        pass
    if creds is None:
        show_error("No iCloud credentials found.\\nRun Setup iCloud.app first.")
        sys.exit(1)
    email_addr, app_password = creds

    result = subprocess.run(["lpstat", "-p"], capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip():
        show_error("No printer found.\\nSet a default printer in System Settings > Printers & Scanners.")
        sys.exit(1)
    printer_ok = False
    for line in result.stdout.strip().splitlines():
        if " idle" in line.lower() or " printing" in line.lower() or " ready" in line.lower():
            printer_ok = True
            break
    if not printer_ok:
        show_error("Printer is offline or paused.\\nTurn on your printer and try again.")
        sys.exit(1)

    sender = prompt_sender(DEFAULT_SENDER)
    if sender is None:
        sys.exit(0)

    date_range = prompt_date_range()
    if date_range is None:
        sys.exit(0)
    start, end = date_range

    client = ICloudClient(email_addr, app_password)
    try:
        client.connect()
    except Exception as e:
        show_error(f"Login failed: {e}\\nRe-run Setup iCloud.app.")
        sys.exit(1)

    try:
        client.ensure_printed_folder()
        uids = client.search_by_date(start, end, sender=sender)

        if not uids:
            show_summary(0, 0, [])
            return

        total_emails = 0
        total_printed = 0
        all_failures: list[str] = []

        with open(LOG_PATH, "a") as log:
            log.write(f"\n===== RUN {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====\n")
            log.write(f"Sender: {sender}\n")
            log.write(f"Date range: {start.strftime('%m/%d/%Y')} to {end.strftime('%m/%d/%Y')}\n")
            log.write(f"Emails matched: {len(uids)}\n\n")

            for uid in uids:
                try:
                    subject, pdfs = client.fetch_pdfs(uid)
                except Exception:
                    try:
                        client.reconnect()
                        subject, pdfs = client.fetch_pdfs(uid)
                    except Exception as e:
                        log.write(f"[UID {uid}] FETCH ERROR: {e}\n")
                        all_failures.append(f"UID {uid}")
                        continue

                if not pdfs:
                    log.write(f"[UID {uid}] \"{subject}\" | no PDFs found\n")
                    continue

                total_emails += 1
                successes, failures = print_batch(pdfs)
                total_printed += successes

                if failures:
                    all_failures.extend(failures)
                    log.write(
                        f"[UID {uid}] \"{subject}\" | "
                        f"{successes} of {len(pdfs)} PDFs printed | "
                        f"FAILED: {', '.join(failures)} | email left in inbox\n"
                    )
                else:
                    try:
                        client.move_to_printed(uid)
                    except Exception:
                        try:
                            client.reconnect()
                            client.move_to_printed(uid)
                        except Exception as e:
                            log.write(
                                f"[UID {uid}] \"{subject}\" | "
                                f"{successes} PDFs printed | MOVE FAILED: {e}\n"
                            )
                            continue
                    log.write(
                        f"[UID {uid}] \"{subject}\" | "
                        f"{len(pdfs)} PDFs printed | moved to PRINTED-OUT\n"
                    )

            log.write(f"\nTotal: {total_printed} PDFs printed, {len(all_failures)} failed\n")

        show_summary(total_emails, total_printed, all_failures)

    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
