#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -x ".venv/bin/python" ]]; then
    PYTHON=".venv/bin/python"
elif [[ -x ".venv/Scripts/python.exe" ]]; then
    PYTHON=".venv/Scripts/python.exe"
else
    PYTHON="${PYTHON:-python3}"
fi

"$PYTHON" -m pip install -r desktop/requirements-build.txt
"$PYTHON" -m PyInstaller --noconfirm desktop/cafe_tlu.spec
echo "Bản đóng gói nằm trong thư mục dist/"
