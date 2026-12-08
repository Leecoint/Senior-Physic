#!/bin/sh
# Run on the target as root after staging /opt/sp-one and creating the spone account.
set -eu
cd "$(dirname "$0")/../.."
die() { echo "$*" >&2; exit 1; }
arch=$(uname -m)
case "$arch" in aarch64|arm64|armv7l) ;; *) die "Unsupported ARM architecture: $arch" ;; esac
[ "$(pwd -P)" = /opt/sp-one ] || die 'Stage the release at /opt/sp-one (the service template uses this path).'
[ "$(id -u)" -eq 0 ] || die 'Run setup as root to prepare the service data directory.'
id spone >/dev/null 2>&1 || die 'Create the spone service account first.'
[ -r frontend/dist/index.html ] && [ -d frontend/dist/assets ] || die 'Copy the built frontend/dist first.'
[ -r backend/samples/motion.mp4 ] || die 'Copy backend including the packaged samples.'
python=${PYTHON:-/opt/python3.12/bin/python3.12}
"$python" -c 'import sqlite3, ssl, sys, venv; assert sys.version_info[:2] == (3, 12), sys.version' ||
    die 'Supply a working independent Python 3.12 using PYTHON=/absolute/path.'
"$python" -m venv .venv
if [ -n "${WHEELHOUSE:-}" ]; then
    [ -d "$WHEELHOUSE" ] || die 'WHEELHOUSE must name a directory on the device.'
    .venv/bin/python -m pip install --no-cache-dir --no-index --only-binary=:all: --find-links "$WHEELHOUSE" -r backend/requirements.txt
else
    .venv/bin/python -m pip install --no-cache-dir -r backend/requirements.txt
fi
install -d -m 0750 -o spone -g "$(id -gn spone)" data
# Probe the same account and SQLite create/write permissions used by systemd.
runuser -u spone -- .venv/bin/python - <<'PY'
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from backend import create_app

with TemporaryDirectory(dir="data") as temp:
    app = create_app(Path(temp) / "probe.sqlite3")
    with app.test_client() as client:
        assert client.get("/api/health").json == {"status": "ok", "schema": 4}
        assert client.get("/").status_code == 200
db = Path("data/sp-one.sqlite3")
if db.exists():
    with sqlite3.connect(db.resolve().as_uri() + "?mode=rw", uri=True) as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.rollback()
PY
echo "Ready on $arch. Enable the service and the desktop entry as documented."
