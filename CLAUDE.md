# iCloud PDF Auto-Print — Project Context

## What This Is
A macOS tool that automatically prints every PDF attachment from an iCloud inbox within a user-selected date range. After each email's PDFs are printed successfully, the email is moved to a "PRINTED-OUT" IMAP folder. Built for a user named Bob who needed to bulk-print thousands of PDF documents from email.

## Status: PRODUCTION — DEPLOYED & WORKING
- Successfully deployed and used to print 7,000+ documents
- Built April 2026 by Nik Roman with Claude Code assistance
- The tool is packaged as two macOS .app bundles: "Print PDFs.app" (main tool) and "Setup iCloud.app" (one-time credential setup)

## Architecture
- **Python 3.11+** with `keyring` as the only external dependency
- **macOS-only** — uses `lpr` for printing, `osascript` for AppleScript dialogs, macOS Keychain for credential storage
- **IMAP** connection to iCloud (`imap.mail.me.com:993`) with app-specific password
- **No GUI framework** — all user interaction is via native AppleScript dialogs

## Key Files
- `main.py` — entry point, orchestrates the full workflow
- `imap_client.py` — IMAP client: connect, search by date/sender, fetch PDFs, move emails
- `printer.py` — sends PDFs to default printer via `lpr` with 0.5s pacing
- `ui.py` — AppleScript dialog wrappers (date input, sender input, summary, errors)
- `config.py` — constants (server, port, keychain service name, log path, default sender)
- `setup_keychain.py` — one-time credential storage in macOS Keychain
- `install.sh` — full installer: copies files, creates venv, builds .app bundles
- `icloud-pdf-printer-spec.md` — original build specification

## Important Details
- Default sender filter: `iramaepetipet26@gmail.com` (configurable in config.py)
- IMAP BEFORE is exclusive — code adds 1 day to end date to include the last day
- Emails only move to PRINTED-OUT if ALL their PDFs print successfully
- Failed PDFs stay in inbox for retry on next run
- Logs append to `~/Desktop/PrintLog.txt`
- The .app bundles are shell script wrappers that activate the venv and run python

## Deployment
Run `install.sh` on the target Mac. It handles everything: copies files, creates venv, installs dependencies, builds both .app bundles, and opens the install directory.
