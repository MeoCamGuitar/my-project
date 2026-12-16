#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

pip install -r desktop/requirements.txt pyinstaller
pyinstaller --noconfirm desktop/cafe_tlu.spec
echo "Bản đóng gói nằm trong thư mục dist/"
