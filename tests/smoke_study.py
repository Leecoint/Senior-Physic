"""Exercise the production Study UI, streamed answers, voice gestures and restart."""
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright
from smoke_windows import ROOT, serve
from backend import create_app


def prepare_formula_fixture(database):
    storage = create_app(database).extensions["database"]
    with storage.connect() as db:
        chat = db.execute("SELECT id FROM conversations WHERE title='Friction'").fetchone()[0]
        sample = r"\(a\) $b$ \[c\] $$d$$ \(\notACommand{x}\) <img src=x>"
        db.execute("INSERT INTO messages(conversation_id,role,content) VALUES (?,'assistant',?)",
                   (chat, sample))


def hold_and_release(page, outside=False):
    button = page.get_by_role("button", name="Hold to talk")
    box = button.bounding_box()
    x, y = box["x"] + box["width"]/2, box["y"] + box["height"]/2
    page.mouse.move(x, y)
    page.mouse.down()
    expect(page.get_by_text("Release to transcribe", exact=False)).to_be_visible()
    if outside:
        page.mouse.move(x, box["y"]-15)
        expect(page.get_by_text("Release to cancel", exact=True)).to_be_visible()
    page.mouse.up()


def exercise(page, database):
    button = page.get_by_role
    errors, stt = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: stt.append(req.url) if "/voice/transcribe" in req.url else None)
    with serve(database) as port:
        origin = f"http://127.0.0.1:{port}"
        page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin + "/") else route.abort())
        page.goto(origin + "/#/study")
        expect(page.locator(".katex-display")).to_be_visible()
        expect(page.get_by_text("Why does an object accelerate?")).to_be_visible()
        page.evaluate("document.fonts.ready")
        screenshot = ROOT / ".cache/qa/study.png"
        screenshot.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=screenshot)
        button("button", name="Friction", exact=True).click()
        expect(page.locator(".answer-body").last.locator(".katex")).to_have_count(4)
        expect(page.locator(".answer-body").last).to_contain_text(r"\(\notACommand{x}\)")
        expect(page.locator(".answer-body").last.locator("img")).to_have_count(0)
        button("button", name="Delete Friction").click()
        expect(page.get_by_text("Why does an object accelerate?")).to_be_visible()
        expect(page.locator(".katex-display")).to_be_visible()
        button("button", name="+ New chat").click()
        field = button("textbox", name="Ask anything...")
        field.click()
        keyboard = button("group", name="Keyboard", exact=True)
        assert field.bounding_box()["y"] + field.bounding_box()["height"] <= keyboard.bounding_box()["y"]
        for letter in "energy":
            keyboard.get_by_role("button", name=letter, exact=True).tap()
        keyboard.get_by_role("button", name="Enter", exact=True).tap()
        page.wait_for_function("""() => {
            const body = document.querySelector('.answer-body')
            return body && body.textContent.startsWith('Doubl') && !body.querySelector('.katex')
        }""")
        expect(page.locator(".answer-body .katex-display")).to_be_visible()
        expect(button("button", name="energy", exact=True)).to_be_visible()
        read = button("button", name="Read aloud")
        with page.expect_response("**/voice/speak"):
            read.click()
        button("button", name="Reading · tap to stop").click()
        expect(read).to_be_visible()
        hold_and_release(page, outside=True)
        expect(page.get_by_text("Cancelled", exact=True)).to_be_visible()
        expect(field).to_have_value("")
        assert not stt
        hold_and_release(page)
        expect(field).to_have_value("What is net force?")
        assert len(stt) == 1
        field.click()
        button("button", name="Send", exact=True).tap()
        expect(page.locator(".answer-body .katex-display")).to_have_count(2)
        expect(button("button", name="Read aloud").last).to_be_enabled()
        page.reload()
        expect(page.locator(".answer-body .katex-display")).to_have_count(2)
    with serve(database, port):
        page.reload()
        expect(button("button", name="energy", exact=True)).to_have_attribute("aria-current", "true")
        expect(page.locator(".answer-body .katex-display")).to_have_count(2)
        expect(button("button", name="Friction", exact=True)).to_have_count(0)
        button("button", name="Delete energy").click()
        expect(button("button", name="Newton's laws", exact=True)).to_have_attribute("aria-current", "true")
    assert not errors, errors


if __name__ == "__main__":
    with TemporaryDirectory() as temp, sync_playwright() as driver:
        database = Path(temp) / "study.sqlite3"
        prepare_formula_fixture(database)
        browser = driver.chromium.launch(channel="chrome")
        page = browser.new_page(has_touch=True, viewport={"width":1800,"height":900})
        page.set_default_timeout(5000)
        exercise(page, database)
        browser.close()
    print("PASS: Study history, math, keyboard, streaming, voice, reload and restart")
