#!/usr/bin/env python3
"""One-time setup: stores iCloud credentials in macOS Keychain."""

import subprocess
import sys

from config import KEYCHAIN_SERVICE


def osascript(script: str) -> str | None:
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def prompt(message: str, hidden: bool = False) -> str | None:
    hide = " with hidden answer" if hidden else ""
    script = (
        f'display dialog "{message}" default answer ""{hide} '
        f'buttons {{"Cancel","OK"}} default button "OK"'
    )
    raw = osascript(script)
    if raw is None:
        return None
    prefix = "button returned:OK, text returned:"
    if raw.startswith(prefix):
        return raw[len(prefix):]
    return None


def show_dialog(message: str) -> None:
    osascript(f'display dialog "{message}" buttons {{"OK"}} default button "OK"')


def main() -> None:
    try:
        import keyring
    except ImportError:
        show_dialog("keyring not installed.\\nRun: pip3 install keyring")
        sys.exit(1)

    email = prompt("Enter your iCloud email address:")
    if not email:
        sys.exit(0)

    password = prompt("Enter your iCloud app-specific password:", hidden=True)
    if not password:
        sys.exit(0)

    keyring.set_password(KEYCHAIN_SERVICE, "email", email)
    keyring.set_password(KEYCHAIN_SERVICE, "password", password)

    show_dialog(f"Credentials saved for {email}.\\nYou can now use Print PDFs.app.")


if __name__ == "__main__":
    main()
