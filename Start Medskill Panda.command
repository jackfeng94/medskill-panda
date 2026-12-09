#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Python 3.9+ is required. Install Python and try again.'
  read -r -p 'Press Enter to close.'
  exit 1
fi
exec python3 -B studio/server.py
