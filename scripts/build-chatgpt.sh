#!/bin/sh
# Builds the ChatGPT plugin ZIP. timeline.md is shared with the Claude skill and copied in, so it has one source.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
out="${1:-$root/whatsapp-chat-reader.zip}"
tmp=$(mktemp -d)
cp -R "$root/chatgpt/." "$tmp/"
mkdir -p "$tmp/skills/whatsapp-export/references"
cp "$root/plugins/whatsapp-export/skills/whatsapp-export/timeline.md" "$tmp/skills/whatsapp-export/references/timeline.md"
find "$tmp" -name '__pycache__' -prune -exec rm -rf {} + -o -name '.DS_Store' -exec rm -f {} +
rm -f "$out"
(cd "$tmp" && zip -qr "$out" .)
rm -rf "$tmp"
echo "$out"
