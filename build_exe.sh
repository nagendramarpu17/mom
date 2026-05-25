#!/usr/bin/env bash
# Build standalone binary (macOS/Linux). For Windows .exe, use build_exe.bat on Windows.

set -euo pipefail
cd "$(dirname "$0")"

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pyinstaller mom_generator.spec --noconfirm

echo ""
echo "Build complete."
echo "  macOS/Linux: dist/MOMGenerator"
echo "  For Windows .exe: run build_exe.bat on a Windows machine."
echo ""
echo "Place .env (with OPENAI_API_KEY) next to the executable before running."
