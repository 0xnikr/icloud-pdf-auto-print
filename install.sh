#!/bin/bash

echo "=== iCloud PDF Printer — Installer ==="
echo ""

INSTALL_DIR="$HOME/icloud-pdf-printer"

if [ -d "$INSTALL_DIR" ]; then
    echo "Found existing installation at $INSTALL_DIR"
    echo "Removing old installation..."
    rm -rf "$INSTALL_DIR"
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "Copying files to $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR"
for f in main.py imap_client.py printer.py ui.py config.py setup_keychain.py requirements.txt README.md; do
    if ! cp "$SCRIPT_DIR/$f" "$INSTALL_DIR/"; then
        echo "ERROR: Failed to copy $f"
        exit 1
    fi
done

echo "Checking for Python 3..."
if ! command -v python3 &> /dev/null; then
    echo ""
    echo "ERROR: Python 3 is not installed."
    echo "Install it with: brew install python@3.11"
    echo "Then re-run this script."
    exit 1
fi

echo "Creating virtual environment..."
if ! python3 -m venv "$INSTALL_DIR/venv"; then
    echo "ERROR: Failed to create virtual environment."
    exit 1
fi
source "$INSTALL_DIR/venv/bin/activate"
if ! pip install --quiet keyring; then
    echo "ERROR: Failed to install keyring."
    exit 1
fi
deactivate 2>/dev/null || true
echo "Dependencies installed."

echo "Building launcher scripts..."

cat > "$INSTALL_DIR/run_main.sh" << LAUNCHER
#!/bin/bash
PROJECT_DIR="$INSTALL_DIR"
source "\$PROJECT_DIR/venv/bin/activate"
cd "\$PROJECT_DIR"
python3 main.py
LAUNCHER
chmod +x "$INSTALL_DIR/run_main.sh"

cat > "$INSTALL_DIR/run_setup.sh" << LAUNCHER
#!/bin/bash
PROJECT_DIR="$INSTALL_DIR"
source "\$PROJECT_DIR/venv/bin/activate"
cd "\$PROJECT_DIR"
python3 setup_keychain.py
LAUNCHER
chmod +x "$INSTALL_DIR/run_setup.sh"

echo "Building Print PDFs.app..."
APP_DIR="$INSTALL_DIR/Print PDFs.app"
mkdir -p "$APP_DIR/Contents/MacOS"
mkdir -p "$APP_DIR/Contents/Resources"
cp "$INSTALL_DIR/run_main.sh" "$APP_DIR/Contents/MacOS/Print PDFs"
chmod +x "$APP_DIR/Contents/MacOS/Print PDFs"
cat > "$APP_DIR/Contents/Info.plist" << 'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>Print PDFs</string>
    <key>CFBundleIdentifier</key>
    <string>com.crk.print-pdfs</string>
    <key>CFBundleName</key>
    <string>Print PDFs</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>LSUIElement</key>
    <false/>
</dict>
</plist>
PLIST

echo "Building Setup iCloud.app..."
SETUP_DIR="$INSTALL_DIR/Setup iCloud.app"
mkdir -p "$SETUP_DIR/Contents/MacOS"
mkdir -p "$SETUP_DIR/Contents/Resources"
cp "$INSTALL_DIR/run_setup.sh" "$SETUP_DIR/Contents/MacOS/Setup iCloud"
chmod +x "$SETUP_DIR/Contents/MacOS/Setup iCloud"
cat > "$SETUP_DIR/Contents/Info.plist" << 'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>Setup iCloud</string>
    <key>CFBundleIdentifier</key>
    <string>com.crk.setup-icloud</string>
    <key>CFBundleName</key>
    <string>Setup iCloud</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>LSUIElement</key>
    <false/>
</dict>
</plist>
PLIST

# Verify apps were created
if [ ! -f "$APP_DIR/Contents/MacOS/Print PDFs" ]; then
    echo "ERROR: Failed to create Print PDFs.app"
    exit 1
fi
if [ ! -f "$SETUP_DIR/Contents/MacOS/Setup iCloud" ]; then
    echo "ERROR: Failed to create Setup iCloud.app"
    exit 1
fi

echo ""
echo "=== Installation complete! ==="
echo ""
echo "Installed to: $INSTALL_DIR"
echo ""
echo "Next steps:"
echo "  1. Double-click 'Setup iCloud.app' to enter your iCloud email + app-specific password"
echo "  2. Make sure your default printer is set in System Settings > Printers & Scanners"
echo "  3. Double-click 'Print PDFs.app' to start printing!"
echo ""

open "$INSTALL_DIR"
