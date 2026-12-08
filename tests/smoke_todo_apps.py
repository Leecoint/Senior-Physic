"""Windows Chrome, loopback only. Exercise the production editor with a temporary database."""
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import expect, sync_playwright
from smoke_windows import ROOT, serve


def check_canvas(page):
    canvas=page.locator("canvas")
    button=page.get_by_role
    def ink():
        expect(page.locator(".save-state")).to_have_text("Saved")
        strokes=page.request.get(page.url.split("#")[0]+"api/notes/1").json()["strokes"]
        return strokes, [pixel(x,y)>128 for x,y in [(.16,.608),(.19,.15),(.3,.15),(.42,.15)]]
    def pixel(x,y):
        return canvas.evaluate("(c,[x,y])=>c.getContext('2d').getImageData(Math.round(x*c.width),Math.round(y*c.height),1,1).data[3]",[x,y])
    def stroke(x1,y1,x2,y2):
        b=canvas.bounding_box()
        page.mouse.move(b["x"]+b["width"]*x1,b["y"]+b["height"]*y1)
        page.mouse.down()
        page.mouse.move(b["x"]+b["width"]*x2,b["y"]+b["height"]*y2,steps=10)
        page.mouse.up()
    for w,h in [(1280,720),(1280,800),(1920,1080),(1800,900)]:
        page.set_viewport_size({"width":w,"height":h})
        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        rect=canvas.bounding_box()
        assert abs(rect["width"]/rect["height"]-1.4)<.005
        assert pixel(327/700,239/500)>180 and pixel(.16,.608)>140
    before=ink()
    stroke(.15,.15,.45,.15)
    assert pixel(.3,.15)>180
    drawn=ink()
    button("button",name="Erase",exact=True).click()
    stroke(.3,.10,.3,.2)
    assert pixel(.3,.15)<5
    erased=ink()
    button("button",name="Clear canvas").click()
    assert pixel(.16,.608)==0
    undo=button("button",name="Undo",exact=True)
    for step,expected in enumerate([erased,drawn,before]):
        undo.click()
        assert ink()==expected, f"Undo step {step+1} did not restore saved strokes and their geometry"
    expect(undo).to_be_disabled()
    button("button",name="Pen",exact=True).click()
    # Exercise a real touch pointer for the final persisted line.
    cdp=page.context.new_cdp_session(page)
    b=canvas.bounding_box()
    for phase,x in [("touchStart",.15),("touchMove",.30),("touchMove",.45),("touchEnd",None)]:
        points=[] if x is None else [{"x":b["x"]+b["width"]*x,"y":b["y"]+b["height"]*.15}]
        cdp.send("Input.dispatchTouchEvent",{"type":phase,"touchPoints":points})
    cdp.detach()
    assert pixel(.3,.15)>180


def run_editor(page,origin):
    page.goto(origin+"/#/todo")
    title=page.get_by_role("textbox",name="Plan title")
    expect(title).to_have_value("Study Plan")
    expect(page.get_by_role("textbox",name="Task 1",exact=True)).to_have_value("Review Newton's laws")
    expect(page.get_by_role("textbox",name="Task 2",exact=True)).to_have_value("Finish Chapter 3")
    page.evaluate("document.fonts.ready")
    qa=ROOT/".cache/qa";qa.mkdir(parents=True,exist_ok=True)
    page.screenshot(animations="disabled",path=qa/"todo.png")
    check_canvas(page)
    button=lambda name:page.get_by_role("button",name=name,exact=True)
    button("+ New task").click()
    task=page.get_by_role("textbox",name="Task 3")
    task.fill("Measure acceleration")
    button("Hide").click()
    checkbox=page.get_by_role("checkbox",name="Complete 3")
    checkbox.check();checkbox.uncheck();checkbox.check()
    button("Delete Task 3").click()
    expect(task).not_to_be_visible()
    button("Restore").click()
    expect(task).to_have_value("Measure acceleration")
    expect(checkbox).to_be_checked()
    button("Text").click()
    keyboard=page.get_by_role("group",name="Keyboard",exact=True)
    for i,ch in enumerate("force",1):
        keyboard.get_by_role("button",name=ch,exact=True).tap()
        expect(page.get_by_role("textbox",name="Notes text")).to_have_value("force"[:i])
    keyboard.get_by_role("button",name="Hide").tap()
    expect(page.get_by_role("textbox",name="Notes text")).to_have_value("force")

    # Leave within the debounce window; SQLite must have the final title and text.
    title.fill("Forces today")
    button("Notes").click()
    saved=button("Forces today")
    expect(saved).to_be_visible()
    note=page.request.get(origin+"/api/notes/1").json()
    assert note["title"]=="Forces today" and note["body"]=="force" and note["tasks"][-1]["done"]
    button("+ New note").click()
    expect(title).to_have_value("Untitled plan")
    title.fill("Second plan")
    button("Notes").click()
    saved.click()
    expect(title).to_have_value("Forces today")
    button("Notes").click()
    page.once("dialog",lambda dialog:dialog.accept())
    button("Delete Second plan").click()
    expect(button("Second plan")).to_have_count(0)
    saved.click()

    def offline(route):
        if route.request.method=="PUT": route.fulfill(status=503,body="offline")
        else: route.continue_()
    pattern="**/api/notes/1"
    page.route(pattern,offline)
    body=page.get_by_role("textbox",name="Notes text")
    body.fill("Recovered body")
    button("Hide").click()
    expect(page.get_by_text("Save failed",exact=True)).to_be_visible()
    page.get_by_role("link",name="Home").click()
    expect(title).to_be_visible()
    page.wait_for_url("**/#/todo")
    page.unroute(pattern,offline)
    button("Retry").click()
    expect(page.get_by_text("Saved",exact=True)).to_be_visible()
    # Reload with a dirty field before the debounce fires.
    body.fill("Immediate reload")
    page.reload()
    expect(body).to_have_value("Immediate reload")
    expect(page.locator(".save-state")).to_have_text("Saved")
    expect(checkbox).to_be_checked()


def check_apps(page,origin):
    page.get_by_role("link",name="Home").click()
    page.get_by_role("link",name="Apps SP ONE").click()
    expect(page.get_by_text("No apps yet",exact=True)).to_be_visible()
    expect(page.locator(".apps-empty img")).to_have_attribute("src","/assets/icons/layout-grid.svg")
    page.screenshot(animations="disabled",path=ROOT/".cache/qa/apps.png")
    page.request.patch(origin+"/api/system/language",data={"value":"zh-CN"})
    page.reload()
    expect(page.get_by_text("暂无应用",exact=True)).to_be_visible()


if __name__=="__main__":
    with TemporaryDirectory() as temp,sync_playwright() as driver:
        database=Path(temp)/"todo.sqlite3"
        browser=driver.chromium.launch(channel="chrome")
        context=browser.new_context(has_touch=True,viewport={"width":1800,"height":900},service_workers="block")
        page=context.new_page()
        page.set_default_timeout(6000)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        with serve(database) as port:
            origin=f"http://127.0.0.1:{port}"
            context.route("**/*",lambda r:r.continue_() if r.request.url.startswith(origin+"/") else r.abort())
            run_editor(page,origin)
        with serve(database,port):
            page.reload()
            expect(page.get_by_role("textbox",name="Notes text")).to_have_value("Immediate reload")
            page.wait_for_function("()=>{const c=document.querySelector('canvas');return c && c.width>50 && c.getContext('2d').getImageData(c.width*.3,c.height*.15,1,1).data[3]>150}")
            check_apps(page,origin)
        assert not errors,errors
        browser.close()
    print("PASS: To-Do CRUD, sketch geometry at four sizes, erase/clear/undo, save retry, restart, Apps EN/ZH")
