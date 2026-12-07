"""Exercise the built UI and bundled assets with a real loopback server and Chrome."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend import DIST, create_app


def verify(directory: Path):
    app = create_app(directory / "smoke.sqlite3")
    app.extensions["sp_one"].system.configure("language", "zh-CN")
    server = make_server("127.0.0.1", 0, app)
    origin = f"http://127.0.0.1:{server.server_port}"
    browser = Path(os.environ["ProgramFiles"]) / "Google/Chrome/Application/chrome.exe"
    with ThreadPoolExecutor(max_workers=1) as executor:
        executor.submit(server.serve_forever)
        try:
            with urlopen(origin + "/api/health", timeout=5) as result:
                assert json.load(result)["schema"] == 1
            for asset in (DIST / "assets").rglob("*"):
                if asset.is_file():
                    with urlopen(origin + "/" + asset.relative_to(DIST).as_posix(), timeout=5) as result:
                        assert result.read() == asset.read_bytes(), asset
            page = subprocess.run(
                [str(browser), "--headless", "--disable-gpu", "--no-first-run",
                 "--disable-background-networking", f"--user-data-dir={directory / 'chrome'}",
                 "--virtual-time-budget=3000", "--dump-dom", origin],
                capture_output=True, timeout=45, check=True,
            )
            assert "本地服务已就绪" in page.stdout.decode("utf-8"), "React did not render persisted language"
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    with TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        verify(Path(temp))
    print("Chrome rendered the Chinese status. All built assets matched their HTTP responses.")
