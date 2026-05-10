# iCloud PDF Auto-Print

**Bulk-print every PDF attachment from your iCloud email in one click.** Select a date range, walk away, and come back to a stack of printed documents. Processed emails are automatically moved to a `PRINTED-OUT` folder so nothing gets printed twice.

Built for macOS. Battle-tested on 7,000+ documents.

## Features

- Connects to iCloud Mail via IMAP with app-specific password
- Filters emails by sender and date range
- Extracts and prints all PDF attachments via your default printer
- Moves successfully printed emails to `PRINTED-OUT` so you never reprint
- Native macOS dialogs — no terminal needed for daily use
- Credentials stored securely in macOS Keychain
- Detailed log saved to `~/Desktop/PrintLog.txt`

## Quick Start

### Prerequisites

- macOS 12+ with a printer configured
- Python 3.11+ (`brew install python@3.11`)
- An iCloud account with an [app-specific password](https://support.apple.com/en-us/102654)

### Install

```bash
git clone https://github.com/0xnikr/icloud-pdf-auto-print.git
cd icloud-pdf-auto-print
chmod +x install.sh
./install.sh
```

The installer creates a virtual environment, installs dependencies, and builds two macOS app bundles:

| App | Purpose |
|-----|---------|
| **Setup iCloud.app** | One-time: stores your iCloud credentials in Keychain |
| **Print PDFs.app** | Daily use: pick a date range and print |

### First Run

1. Double-click **Setup iCloud.app** — enter your iCloud email and app-specific password
2. Set your default printer in **System Settings > Printers & Scanners**
3. Double-click **Print PDFs.app** — enter start/end dates and let it run

## How It Works

```
Print PDFs.app
  -> main.py (orchestrator)
    -> ui.py (AppleScript date/sender dialogs)
    -> imap_client.py (connect, search, fetch PDFs, move emails)
    -> printer.py (send to printer via lpr, 0.5s pacing)
    -> config.py (constants)
```

## Configuration

Edit `config.py` to change defaults:

- `DEFAULT_SENDER` — email address to filter by (default: `iramaepetipet26@gmail.com`)
- `IMAP_SERVER` / `IMAP_PORT` — iCloud IMAP settings
- `LOG_PATH` — where to write the print log

## Troubleshooting

| Problem | Fix |
|---------|-----|
| "No emails found" | Check the date range and sender filter in config.py |
| Authentication error | Re-run Setup iCloud.app with a fresh app-specific password |
| PDFs not printing | Make sure a default printer is set in System Settings |
| App won't open | Right-click > Open (first launch may need Gatekeeper bypass) |

## License

MIT — see [LICENSE](LICENSE).
