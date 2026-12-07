"""Run the installed Chrome against a temporary SQLite database and local build."""
import re
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend import DIST, create_app


@contextmanager
def serve(database, port=0):
    server = make_server("127.0.0.1", port, create_app(database))
    thread = Thread(target=server.serve_forever)
    thread.start()
    try:
        yield server.server_port
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def check_home(page):
    clock = page.locator("time small")
    expect(clock).not_to_have_text(clock.inner_text(), timeout=2500)
    for width, height in [(1280, 720), (1280, 800), (1920, 1080), (1800, 900)]:
        page.set_viewport_size({"width": width, "height": height})
        bounds = page.locator(".entry, .clock, .brand, #status").evaluate_all(
            "(nodes) => nodes.map(n => n.getBoundingClientRect().toJSON())"
        )
        for i, box in enumerate(bounds):
            assert 0 <= box["left"] < box["right"] <= width
            assert 0 <= box["top"] < box["bottom"] <= height
            for other in bounds[:i]:
                assert (box["left"] >= other["right"] or box["right"] <= other["left"]
                        or box["top"] >= other["bottom"] or box["bottom"] <= other["top"])
    screenshot = ROOT / ".cache" / "qa" / "home.png"
    screenshot.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=screenshot)
    for name in ["Study", "Resources", "To-Do", "Apps"]:
        page.get_by_role("link", name=re.compile("^" + name + " ")).click()
        expect(page.get_by_role("heading", name=name)).to_be_visible()
        page.reload()
        expect(page.get_by_role("heading", name=name)).to_be_visible()
        page.get_by_role("link", name="Home").click()
    page.go_back()
    expect(page.get_by_role("heading", name="Apps")).to_be_visible()
    page.go_forward()


def check_typing(page):
    field = page.get_by_role("textbox")
    field.click()
    keys = page.get_by_role("group", name="Keyboard", exact=True)
    button = lambda name: keys.get_by_role("button", name=name, exact=True)
    button("Shift").click()
    button("F").click()
    button("a").click()
    field.press("ArrowLeft")
    field.press("m")
    field.press("Shift+ArrowRight")
    button("b").click()
    expect(field).to_have_value("Fmb")
    button("Backspace").click()
    button("Space").click()
    button("123 / #").click()
    button("2").click()
    button("+").click()
    button("Enter").click()
    button("中 / EN").click()
    for ch in "ni":
        button(ch).click()
    button("Next candidates").click()
    button("妮").tap()
    for ch in "wuli":
        button(ch).click()
    button("物理").click()
    expect(field).to_have_value("Fm 2+\n妮物理")
    expect(keys.get_by_role("status", name="Input preview")).to_have_text("Fm 2+ 妮物理")
    button("Hide").click()
    expect(keys).not_to_be_visible()


def configure(page):
    page.get_by_role("button", name="Quick settings").click()
    panel = page.get_by_role("dialog")
    panel.get_by_label("Network", exact=True).select_option("Physics Lab")
    panel.get_by_label("Accessory").select_option("SP Speaker")
    panel.get_by_role("switch", name="Wi-Fi").click()
    panel.get_by_role("switch", name="Bluetooth").click()
    expect(panel.get_by_label("Network", exact=True)).to_be_disabled()
    panel.get_by_role("slider", name="Volume").press("End")
    panel.get_by_role("slider", name="Brightness").press("Home")
    expect(page.locator(".dimmer")).to_have_css("opacity", "0.72")
    check_typing(page)
    panel.get_by_role("button", name="Enter fullscreen").click()
    panel.get_by_role("button", name="Exit fullscreen").click()
    panel.get_by_role("button", name="简体中文").click()
    expect(page.locator("html")).to_have_attribute("lang", "zh-CN")
    expect(panel.get_by_role("heading", name="快捷设置")).to_be_visible()
    page.wait_for_function("!document.querySelector('.panel [role=status]').textContent")
    panel.get_by_role("button", name="关闭", exact=True).click()
    expect(page.get_by_role("link", name="学习 力学 · 第三章")).to_be_visible()
    expect(page.locator("#status img").first).to_have_attribute("src", "/assets/icons/wifi-off.svg")


def restored(page):
    expect(page.locator("html")).to_have_attribute("lang", "zh-CN")
    page.get_by_role("button", name="快捷设置").click()
    panel = page.get_by_role("dialog")
    for label in ["无线网络", "蓝牙"]:
        expect(panel.get_by_role("switch", name=label)).not_to_be_checked()
    expect(panel.get_by_label("网络", exact=True)).to_have_value("Physics Lab")
    expect(panel.get_by_label("外设")).to_have_value("SP Speaker")
    expect(panel.get_by_role("slider", name="音量")).to_have_value("100")
    expect(panel.get_by_role("slider", name="亮度")).to_have_value("0")
    page.mouse.click(10, 10)
    expect(panel).not_to_be_visible()


def verify(database):
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="chrome")
        page = browser.new_page(has_touch=True)
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        with serve(database) as port:
            origin = f"http://127.0.0.1:{port}"
            for asset in (DIST / "assets").rglob("*"):
                if asset.is_file():
                    with urlopen(origin + "/" + asset.relative_to(DIST).as_posix()) as response:
                        assert response.read() == asset.read_bytes()
            page.goto(origin)
            check_home(page)
            configure(page)
            page.reload()
            restored(page)
        with serve(database, port):
            page.reload()
            restored(page)
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        verify(Path(temp) / "test.sqlite3")
    print("PASS: home, four widths, navigation, keyboard, settings, reload and server restart")
