"""Snapshot each translated production screen and hit-test actions with the keyboard open."""
from pathlib import Path

from playwright.sync_api import expect

SIZES = [(1280, 720), (1280, 800), (1920, 1080), (1800, 900)]
READY = {"home": ".entry", "study": ".answer-body .katex-display", "resources": ".resource-line",
         "todo": ".note-work canvas", "apps": ".apps-empty"}
TITLES = {"en": ["Home", "Study", "Resources", "To-Do", "Apps"],
          "zh-CN": ["首页", "学习", "资源", "待办", "应用"]}


def hit_test(locator):
    """The visible centre must receive a touch at its screen coordinates."""
    expect(locator).to_be_visible()
    assert locator.evaluate("""el => {
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && r.top >= -1 && r.bottom <= innerHeight + 1 &&
             el.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
    }"""), locator


def check_keyboard(page, screen):
    if screen == "apps":
        return
    if screen == "home":
        page.locator("#status").tap()
        field = page.locator(".trial textarea")
        actions = ".panel header button"
    elif screen == "resources":
        page.locator(".nav-actions button").tap()
        field = page.locator(".join-box input")
        actions = ".join-box button"
    elif screen == "todo":
        field = page.locator(".note-writing textarea")
        actions = ".note-tools button,.note-tools a"
    else:
        field = page.locator(".compose-row input")
        actions = ".compose-row button"
    field.tap()
    expect(page.locator(".keyboard")).to_be_visible()
    expect(page.locator(".keyboard .keys")).to_have_count(4)
    hit_test(field)
    for action in page.locator(actions).all():
        hit_test(action)
    hide = page.locator(".key-top button")
    hit_test(hide)
    hide.tap()
    expect(page.locator(".keyboard")).to_have_count(0)
    if screen in ("resources", "home"):
        page.locator("[role=dialog] header button").tap()


def capture_matrix(page, origin, qa: Path):
    for language, titles in TITLES.items():
        response = page.request.patch(origin+"/api/system/language", data={"value": language})
        assert response.ok
        page.goto(origin)
        expect(page.locator("html")).to_have_attribute("lang", language)
        for width, height in SIZES:
            page.set_viewport_size({"width": width, "height": height})
            folder = qa/f"{width}x{height}"/language
            folder.mkdir(parents=True, exist_ok=True)
            for (screen, ready), title in zip(READY.items(), titles):
                page.goto(origin+"/#/"+screen)
                expect(page.locator(ready).first).to_be_visible()
                expect(page).to_have_title(title+" · SP ONE")
                page.evaluate("document.fonts.ready")
                page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                # Scrollable lists can continue vertically. Their labels and the page
                # itself must fit horizontally, including the selected history row.
                overflow = page.evaluate("""() => Array.from(document.querySelectorAll(
                  'html, main, .entry, .clock, .nav, .history-row button, .resource-row,'+
                  '.resource-row span, .task-text, .plan-title, .note-tools, .apps-empty p'
                )).filter(e=>e.clientWidth && e.scrollWidth>e.clientWidth+1)
                  .map(e=>[e.className||e.tagName,e.scrollWidth,e.clientWidth])""")
                assert not overflow, (screen, width, height, language, overflow)
                page.screenshot(path=folder/(screen+".png"), animations="disabled")
                check_keyboard(page, screen)
            print(f"PASS layout + keyboard: {width}x{height} {language}", flush=True)
