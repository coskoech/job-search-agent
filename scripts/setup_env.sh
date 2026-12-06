#!/usr/bin/env bash
set -euo pipefail

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
.venv/bin/pip install --upgrade pip --quiet
.venv/bin/pip install -r requirements.txt --quiet

if ! command -v libreoffice >/dev/null 2>&1 && ! command -v soffice >/dev/null 2>&1; then
  if [ "$(id -u)" -eq 0 ]; then
    apt-get update -qq && apt-get install -y --no-install-recommends libreoffice-writer fonts-crosextra-caladea
  elif command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
    sudo apt-get update -qq && sudo apt-get install -y --no-install-recommends libreoffice-writer fonts-crosextra-caladea
  else
    echo "WARNING: LibreOffice is not pre-installed and passwordless sudo is unavailable."
  fi
fi

if ls /home/antigravity/upload/[Gg]eorgia*.ttf >/dev/null 2>&1; then
  mkdir -p "$HOME/.local/share/fonts"
  cp /home/antigravity/upload/[Gg]eorgia*.ttf "$HOME/.local/share/fonts/"
  command -v fc-cache >/dev/null 2>&1 && fc-cache -f "$HOME/.local/share/fonts"
fi

echo "Environment setup complete."
