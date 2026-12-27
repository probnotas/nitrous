#!/bin/bash
# Asks for the World Labs key in a macOS password box and writes it to music-room/.env.
# The key is never printed.
set -euo pipefail
env_file="${1:-$(cd "$(dirname "$0")/../.." && pwd)/.env}"
key=$(osascript -e 'text returned of (display dialog "Paste your new World Labs API key. It will be saved to music-room/.env." default answer "" with hidden answer with title "Music room" buttons {"Cancel", "Save"} default button "Save" cancel button "Cancel")' 2>/dev/null) || { echo "Cancelled. Nothing was saved."; exit 1; }
key=$(printf %s "$key" | tr -d '[:space:]')
if [ "${#key}" -lt 20 ]; then echo "That looks too short to be a key. Nothing was saved."; exit 1; fi
umask 077
printf 'WLT_API_KEY=%s\n' "$key" > "$env_file.tmp" && mv "$env_file.tmp" "$env_file"
echo "Saved."
