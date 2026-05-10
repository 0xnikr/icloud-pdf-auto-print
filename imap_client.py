"""IMAP client for iCloud: search, fetch PDFs, move emails."""

import email
import email.header
import imaplib
import time
from datetime import datetime, timedelta

from config import IMAP_SERVER, IMAP_PORT, IMAP_TIMEOUT, PRINTED_FOLDER


class ICloudClient:
    def __init__(self, email_addr: str, app_password: str):
        self._email = email_addr
        self._password = app_password
        self._conn: imaplib.IMAP4_SSL | None = None

    def connect(self) -> None:
        self._conn = imaplib.IMAP4_SSL(
            IMAP_SERVER, IMAP_PORT, timeout=IMAP_TIMEOUT,
        )
        self._conn.login(self._email, self._password)
        self._conn.select("INBOX")

    def reconnect(self) -> None:
        delays = [2, 4, 8]
        for delay in delays:
            try:
                self.disconnect()
                self.connect()
                return
            except Exception:
                time.sleep(delay)
        self.disconnect()
        self.connect()

    def ensure_printed_folder(self) -> None:
        status, folders = self._conn.list()
        exists = any(
            PRINTED_FOLDER.encode() in line
            for line in (folders or [])
            if isinstance(line, bytes)
        )
        if not exists:
            self._conn.create(PRINTED_FOLDER)
            self._conn.subscribe(PRINTED_FOLDER)

    def search_by_date(self, start: datetime, end: datetime, sender: str | None = None) -> list[str]:
        since = start.strftime("%d-%b-%Y")
        before = (end + timedelta(days=1)).strftime("%d-%b-%Y")
        if sender:
            criteria = f'(SINCE {since} BEFORE {before} FROM "{sender}")'
        else:
            criteria = f"(SINCE {since} BEFORE {before})"
        status, data = self._conn.uid("SEARCH", None, criteria)
        if status != "OK" or not data or not data[0]:
            return []
        raw = data[0]
        if isinstance(raw, bytes):
            raw = raw.decode()
        return raw.split()

    def _decode_header(self, value: str) -> str:
        decoded_parts = email.header.decode_header(value)
        result = []
        for part_val, enc in decoded_parts:
            if isinstance(part_val, bytes):
                charset = enc if isinstance(enc, str) else "utf-8"
                result.append(part_val.decode(charset, errors="replace"))
            elif isinstance(part_val, str):
                result.append(part_val)
            else:
                result.append(str(part_val))
        return "".join(result)

    def fetch_pdfs(self, uid: str) -> tuple[str, list[tuple[str, bytes]]]:
        uid_str = uid.decode() if isinstance(uid, bytes) else str(uid)
        status, data = self._conn.uid("FETCH", uid_str, "BODY.PEEK[]")
        if status != "OK" or not data:
            return ("(unknown)", [])

        raw = None
        for item in data:
            if isinstance(item, tuple) and len(item) >= 2 and isinstance(item[1], bytes):
                raw = item[1]
                break
        if raw is None:
            return ("(unknown)", [])

        msg = email.message_from_bytes(raw)
        subject = msg.get("Subject", "(no subject)")
        if subject and isinstance(subject, str):
            subject = self._decode_header(subject)

        pdfs: list[tuple[str, bytes]] = []
        for part in msg.walk():
            if part.get_content_maintype() == "multipart":
                continue
            raw_filename = part.get_filename()
            if not raw_filename:
                continue
            if isinstance(raw_filename, str):
                filename = self._decode_header(raw_filename)
            else:
                filename = str(raw_filename)
            if filename.lower().endswith(".pdf"):
                payload = part.get_payload(decode=True)
                if payload:
                    pdfs.append((filename, payload))

        return (subject, pdfs)

    def move_to_printed(self, uid: str) -> None:
        uid_str = uid.decode() if isinstance(uid, bytes) else str(uid)
        try:
            self._conn.uid("MOVE", uid_str, PRINTED_FOLDER)
        except (imaplib.IMAP4.error, AttributeError):
            self._conn.uid("COPY", uid_str, PRINTED_FOLDER)
            self._conn.uid("STORE", uid_str, "+FLAGS", "(\\Deleted)")
            self._conn.expunge()

    def disconnect(self) -> None:
        if self._conn:
            try:
                self._conn.close()
            except Exception:
                pass
            try:
                self._conn.logout()
            except Exception:
                pass
            self._conn = None
