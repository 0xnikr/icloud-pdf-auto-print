# Project Log — iCloud PDF Auto-Print

## Project Overview
- **Created by:** Nik Roman (with Claude Code)
- **Built:** April 2026
- **Purpose:** Bulk-print PDF attachments from iCloud email for a user (Bob) who needed to process thousands of documents
- **Platform:** macOS only

## Timeline

### April 2026 — Initial Build & Deployment
- Designed and built the complete tool from spec to deployment
- Core modules: IMAP client, printer wrapper, AppleScript UI, keychain credential storage
- Packaged as macOS .app bundles using shell script wrappers + Info.plist
- Created `install.sh` for one-command deployment on any Mac
- Added sender filtering, date range selection, reconnect logic, and detailed logging

### April–May 2026 — Production Use
- Successfully deployed to Bob's Mac
- **7,000+ documents printed** — tool worked reliably at scale
- Emails processed and moved to PRINTED-OUT folder as designed
- Log file (`~/Desktop/PrintLog.txt`) tracked all runs

## Sharing / Portability Notes
To share this project or move it to another device:
1. Copy the entire `crk-icloud-pdf-printer/` folder (excluding `venv/` and `__pycache__/`)
2. On the new Mac, run `./install.sh` — it creates a fresh venv and builds the .app bundles
3. Run "Setup iCloud.app" to configure credentials for the new user's iCloud account
4. Set the default printer in System Settings
5. Ready to use
