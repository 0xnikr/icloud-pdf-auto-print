# Setup Tutorial — iCloud PDF Auto-Print

This guide takes you from a fresh Mac to a fully working app. Follow every step in order.

---

## Step 1: Install Python

Your Mac may already have Python, but we need version 3.11 or newer.

### Option A: Install from the website (easiest)
1. Go to https://www.python.org/downloads/
2. Click the big yellow "Download Python" button
3. Open the downloaded `.pkg` file and follow the installer prompts
4. When it finishes, you're done

### Option B: Install via Homebrew (if you already have Homebrew)
1. Open **Terminal** (search "Terminal" in Spotlight, or find it in Applications → Utilities)
2. Paste this and press Enter:
   ```
   brew install python@3.11
   ```

### Verify it worked
1. Open Terminal
2. Type `python3 --version` and press Enter
3. You should see something like `Python 3.11.x` or `Python 3.12.x` — any version 3.11+ is fine

---

## Step 2: Get an iCloud App-Specific Password

Apple requires a special one-time password for apps that connect to your iCloud email. Your regular Apple ID password will NOT work.

1. Go to https://appleid.apple.com in your browser
2. Sign in with your Apple ID
3. Navigate to **Sign-In and Security** → **App-Specific Passwords**
4. Click the **+** button to generate a new password
5. When it asks for a label, type: `PDF Printer`
6. Apple will show you a password that looks like: `xxxx-xxxx-xxxx-xxxx`
7. **Copy this password and save it somewhere temporarily** — you'll need it in Step 4

---

## Step 3: Run the Installer

1. Open **Terminal**
2. Navigate to the project folder. If the folder is on your Desktop, type:
   ```
   cd ~/Desktop/crk-icloud-pdf-printer
   ```
   (Adjust the path if you put the folder somewhere else)
3. Run the installer:
   ```
   bash install.sh
   ```
4. Wait for it to finish. It will:
   - Copy files to `~/icloud-pdf-printer/`
   - Install Python dependencies
   - Build the two app icons ("Print PDFs.app" and "Setup iCloud.app")
   - Open the install folder in Finder when done

If you see any errors, make sure Python is installed (Step 1) and try again.

---

## Step 4: Set Up Your iCloud Credentials

1. In the folder that opened (or navigate to `~/icloud-pdf-printer/`), double-click **Setup iCloud.app**
2. A dialog will pop up asking for your **iCloud email address** — type it in (e.g. `you@icloud.com`) and click OK
3. A second dialog will ask for your **app-specific password** — paste the password from Step 2 and click OK
4. You'll see a confirmation: "Credentials saved"

Your credentials are now stored securely in macOS Keychain. You only need to do this once.

---

## Step 5: Set Your Default Printer

The app prints to whatever printer your Mac has set as the default.

1. Open **System Settings** (click the Apple menu → System Settings)
2. Click **Printers & Scanners**
3. If you see your printer listed, right-click it (or Control-click) and choose **Set as Default Printer**
4. If your printer is NOT listed, click **Add Printer** and follow the prompts to add it first

Make sure the printer is turned on and connected (USB or Wi-Fi) before using the app.

---

## Step 6: Use the App

1. Double-click **Print PDFs.app**
2. It will ask for a **sender email** — this filters to only print PDFs from that specific sender. Edit it or leave the default and click OK.
3. It will ask for a **start date** — type it in `MM/DD/YYYY` format (e.g. `01/15/2026`) and click OK
4. It will ask for an **end date** — type it in `MM/DD/YYYY` format, or leave it blank to use today's date, and click OK
5. The app will now:
   - Connect to your iCloud inbox
   - Find all emails from that sender in that date range
   - Download every PDF attachment
   - Send each PDF to your printer
   - Move successfully printed emails to a "PRINTED-OUT" folder in your iCloud
6. When it finishes, a summary popup tells you how many PDFs were printed
7. A detailed log is saved to your Desktop: `~/Desktop/PrintLog.txt`

---

## Troubleshooting

### "No iCloud credentials found"
You need to run Setup iCloud.app first (Step 4).

### "Login failed"
Your app-specific password may be wrong or expired. Generate a new one (Step 2) and run Setup iCloud.app again.

### "No printer found" or "Printer is offline"
Make sure your printer is turned on and set as the default (Step 5).

### Some PDFs didn't print
The app leaves those emails in your inbox so you can try again. Check `~/Desktop/PrintLog.txt` to see which ones failed and why.

### Need to change the sender email or iCloud account
Just run Setup iCloud.app again to re-enter credentials. For the sender, you can change it each time you run Print PDFs.app.

---

## What You Need to Share This With Someone Else

Give them the `crk-icloud-pdf-printer` folder (you can delete the `venv` and `__pycache__` folders inside it to save space — the installer recreates them). They follow this tutorial from Step 1.
