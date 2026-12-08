"""Production UI, loopback-only network, five pages, real server and Chrome relaunch."""
from contextlib import contextmanager
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import WSGIRequestHandler, make_server

from layout_matrix import capture_matrix
from smoke_resources import media
from smoke_todo_apps import check_canvas
from smoke_windows import ROOT
from backend import create_app


class QuietHandler(WSGIRequestHandler):
    def log_request(self, *args):
        pass


def run_backend(database, port, ready):
    with make_server("127.0.0.1", port, create_app(database), threaded=True,
                     request_handler=QuietHandler) as server:
        ready.send(server.server_port)
        ready.close()
        server.serve_forever()


@contextmanager
def backend(database, port=0):
    ctx = get_context("spawn")
    receive, send = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=run_backend, args=(database, port, send))
    proc.start()
    send.close()
    try:
        if not receive.poll(20):
            raise RuntimeError("Backend did not bind the loopback port")
        yield receive.recv(), proc.pid
    finally:
        receive.close()
        proc.terminate()
        proc.join(10)
        if proc.is_alive():
            proc.kill()
            proc.join()
        proc.close()


@contextmanager
def kiosk(driver, profile, origin, errors):
    context = driver.chromium.launch_persistent_context(
        profile, channel="chrome", has_touch=True, reduced_motion="reduce",
        viewport={"width": 1280, "height": 720}, service_workers="block",
        args=["--disable-background-networking", "--no-proxy-server",
              "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"],
    )
    def route_request(route):
        if route.request.url.startswith(origin+"/"):
            route.continue_()
        else:
            errors.append("external request: "+route.request.url)
            route.abort()

    def websocket(socket):
        errors.append("unexpected WebSocket: "+socket.url)
        socket.close()

    context.route("**/*", route_request)
    context.route_web_socket("**/*", websocket)
    context.on("console", lambda msg: errors.append(msg.text) if msg.type=="error" else None)
    context.on("weberror", lambda event: errors.append(str(event.error)))
    context.on("response", lambda res: errors.append(f"{res.status} {res.url}") if res.status>=400 else None)
    page = context.pages[0]
    page.set_default_timeout(7000)
    try:
        page.goto(origin)
        yield page
        assert len(context.pages)==1, "Preview opened another tab"
    finally:
        context.close()


def button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def set_language(page, name, lang):
    button(page, name).tap()
    expect(page.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator(".panel [role=status]")).to_be_empty()


def settings(page):
    page.locator("#status").tap()
    set_language(page, "EN", "en")
    panel = page.get_by_role("dialog")
    panel.get_by_label("Network", exact=True).select_option("Physics Lab")
    panel.get_by_label("Accessory").select_option("SP Speaker")
    for name in ("Wi-Fi", "Bluetooth"):
        switch = panel.get_by_role("switch", name=name)
        switch.tap()
        expect(switch).not_to_be_checked()
    for name, steps in (("Volume", 3), ("Brightness", 7)):
        slider = panel.get_by_role("slider", name=name)
        slider.press("Home")
        for _ in range(steps):
            slider.press("PageUp")
        # Chromium slider stepping depends on implementation; record its actual value.
        assert 0 < int(slider.input_value()) < 100
    set_language(page, "简体中文", "zh-CN")
    button(page, "关闭").tap()


def study(page):
    page.locator(".entry.study").tap()
    button(page, "+ 新建对话").tap()
    field = page.locator(".compose-row input")
    field.tap()
    keys = page.locator(".keyboard")
    for letter in "wuli":
        button(keys, letter).tap()
    button(keys, "物理").tap()
    expect(field).to_have_value("物理")
    # Observe an incomplete answer in the live UI before the committed formula.
    button(keys, "确认").tap()
    page.wait_for_function("""() => {
      const body=document.querySelector('.answer-body');
      return body?.textContent.startsWith('合力') && !body.querySelector('.katex');
    }""")
    expect(page.locator(".answer-body .katex-display")).to_be_visible()
    with page.expect_response("**/voice/speak"):
        button(page, "朗读").tap()
    button(page, "朗读中 · 点击停止").tap()
    hold = button(page, "按住说话")
    box = hold.bounding_box()
    page.mouse.move(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
    page.mouse.down()
    expect(page.get_by_text("松开识别，移出取消")).to_be_visible()
    with page.expect_response("**/voice/transcribe?language=zh-CN"):
        page.mouse.up()
    expect(field).to_have_value("什么是合力？")
    page.locator('a[href="#/home"]').tap()


def resources(page):
    page.locator(".entry.resources").tap()
    button(page, "Senior Physics 6 documents").tap()
    row = page.locator(".resource-line").filter(has_text="Vertical Equilibrium")
    button(row, "Download").tap()
    expect(button(row, "Remove offline copy")).to_be_visible()
    button(page, "Collections").tap()
    button(page, "Vertical Equilibrium Downloaded").tap()
    page.wait_for_function("document.querySelector('.sheet-center img')?.naturalWidth === 1200")
    button(page, "Close ×").tap()
    button(page, "User Guide PDF").tap()
    button(page, "Next page").tap()
    expect(page.get_by_text("2 / 2", exact=True)).to_be_visible()
    page.wait_for_function("document.querySelector('.sheet-center canvas')?.width > 300")
    button(page, "Close ×").tap()
    media(page, "Uniform Motion Video", "video", fullscreen=False)
    media(page, "An Octave Apart Audio", "audio")
    page.locator('a[href="#/home"]').tap()


def todo(page):
    page.locator(".entry.todo").tap()
    expect(page.locator(".plan-title")).to_have_value("Study Plan")
    check_canvas(page)  # pen, erase, clear, three undos, new touch stroke
    button(page, "+ New task").tap()
    task = page.get_by_role("textbox", name="Task 3")
    task.fill("Measure the net force")
    button(page, "Hide").tap()
    page.get_by_role("checkbox", name="Complete 3").check()
    expect(page.locator(".save-state")).to_have_text("Saved")
    page.locator('a[href="#/home"]').tap()


def snapshot(page, origin):
    def read(path):
        response = page.request.get(origin+"/api/"+path)
        assert response.ok, path
        return response.json()
    chats = read("study/chats")
    notes = read("notes")
    return dict(system=read("system"), resources=read("resources"), chats=chats, notes=notes,
                conversations=[read(f"study/chats/{c['id']}") for c in chats],
                documents=[read(f"notes/{n['id']}") for n in notes])


def check_restored(page, state):
    expect(page.locator("html")).to_have_attribute("lang", "zh-CN")
    page.locator("#status").tap()
    panel = page.get_by_role("dialog")
    for name in ("无线网络", "蓝牙"):
        expect(panel.get_by_role("switch", name=name)).not_to_be_checked()
    for name, key in (("音量", "volume"), ("亮度", "brightness")):
        expect(panel.get_by_role("slider", name=name)).to_have_value(str(state["system"][key]))
    expect(panel.get_by_label("网络", exact=True)).to_have_value("Physics Lab")
    expect(panel.get_by_label("外设")).to_have_value("SP Speaker")
    button(page, "关闭").tap()
    page.locator(".entry.study").tap()
    expect(button(page, "物理")).to_have_attribute("aria-current", "true")
    expect(page.locator(".question")).to_have_text("物理")
    expect(page.locator(".answer-body .katex-display")).to_be_visible()
    page.locator('a[href="#/home"]').tap()
    page.locator(".entry.resources").tap()
    button(page, "竖直方向的平衡 已下载").tap()
    page.wait_for_function("document.querySelector('.sheet-center img')?.naturalWidth === 1200")
    page.locator('a[href="#/home"]').tap()
    page.locator(".entry.todo").tap()
    expect(page.get_by_role("textbox", name="任务 3")).to_have_value("Measure the net force")
    expect(page.get_by_role("checkbox", name="完成 3")).to_be_checked()
    page.wait_for_function("""() => {const c=document.querySelector('canvas');return c?.width>50 &&
      c.getContext('2d').getImageData(c.width*.3,c.height*.15,1,1).data[3]>150}""")
    page.locator('a[href="#/home"]').tap()
    page.locator(".entry.apps").tap()
    expect(page.get_by_text("暂无应用", exact=True)).to_be_visible()


def verify(temp, driver):
    database, profile = temp/"state.sqlite3", temp/"chrome"
    errors = []
    with backend(database) as (port, first_pid):
        origin = f"http://127.0.0.1:{port}"
        with kiosk(driver, profile, origin, errors) as page:
            capture_matrix(page, origin, ROOT/".cache/qa")
            page.goto(origin)
            settings(page)
            study(page)
            page.locator("#status").tap()
            set_language(page, "EN", "en")
            button(page, "Close").tap()
            resources(page)
            todo(page)
            page.locator(".entry.apps").tap()
            expect(page.get_by_text("No apps yet", exact=True)).to_be_visible()
            page.locator('a[href="#/home"]').tap()
            page.locator("#status").tap()
            set_language(page, "简体中文", "zh-CN")
            button(page, "关闭").tap()
            saved = snapshot(page, origin)
            assert saved["chats"][0]["title"]=="物理" and len(saved["conversations"][0])==2
            assert saved["documents"][0]["tasks"][-1]["done"] and saved["documents"][0]["strokes"]
    with backend(database, port) as (_, second_pid):
        assert second_pid != first_pid
        with kiosk(driver, profile, origin, errors) as page:
            assert snapshot(page, origin)==saved, "Data changed across the cold restart"
            check_restored(page, saved)
    assert not errors, errors


if __name__=="__main__":
    with TemporaryDirectory() as temp, sync_playwright() as driver:
        verify(Path(temp), driver)
    print("PASS: 40 visual captures, offline five-page workflow, Chrome relaunch, backend restart, exact state recovery, clean console")
