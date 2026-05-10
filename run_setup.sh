#!/bin/bash
PROJECT_DIR="/Users/nikroman/crk-icloud-pdf-printer"
source "$PROJECT_DIR/venv/bin/activate"
cd "$PROJECT_DIR"
python3 setup_keychain.py
