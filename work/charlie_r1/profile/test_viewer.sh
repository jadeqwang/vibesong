#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
.venv/bin/python profile/browser_check.py "$1" > profile/browser_server.log 2>&1 &
server=$!
/opt/google/chrome/chrome --headless --no-sandbox --disable-dev-shm-usage --disable-gpu --use-angle=swiftshader --enable-unsafe-swiftshader --disable-background-networking --disable-crash-reporter --no-first-run --user-data-dir="$PWD/tmp/browser_charlie" --remote-debugging-port=18964 --window-size=800,720 about:blank > profile/browser_chrome.log 2>&1 &
browser=$!
trap 'kill "$server" "$browser" 2>/dev/null || true' EXIT
for n in {1..50}; do curl -sf http://127.0.0.1:18964/json >/dev/null && break; sleep .3; done
node profile/browser_test.mjs
