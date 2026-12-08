#!/bin/sh
# The desktop autostart session supplies DISPLAY and the kiosk user's profile.
set -eu
cd "$(dirname "$0")/../.."
if [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
    echo 'Start the kiosk inside the graphical login session.' >&2
    exit 1
fi
browser=''
for candidate in chromium-browser chromium google-chrome; do
    if command -v "$candidate" >/dev/null 2>&1; then
        browser=$candidate
        break
    fi
done
[ -n "$browser" ] || { echo 'Install a compatible Chromium browser.' >&2; exit 1; }
url=http://127.0.0.1:8765
# Ignore desktop HTTP proxies for this loopback-only readiness probe.
.venv/bin/python - "$url/api/health" <<'PY'
import json
import sys
import time
from urllib.request import build_opener, ProxyHandler

client = build_opener(ProxyHandler({}))
while True:
    try:
        with client.open(sys.argv[1], timeout=2) as response:
            if json.load(response).get("status") == "ok":
                break
    except (OSError, ValueError):
        pass
    time.sleep(1)
PY
profile="${XDG_CONFIG_HOME:-$HOME/.config}/sp-one/chromium"
mkdir -p "$profile"
exec "$browser" --kiosk --no-first-run --no-default-browser-check \
    --disable-session-crashed-bubble --disable-translate --disable-features=Translate,TranslateUI \
    --disable-background-networking --no-proxy-server --user-data-dir="$profile" "$url/"
