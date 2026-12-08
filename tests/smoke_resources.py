"""Validate the offline Resources screen using the installed Chrome and a temporary library."""
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright
from smoke_windows import ROOT, serve


def drag_range(page, label, fraction):
    slider = page.get_by_role("slider", name=label)
    b = slider.bounding_box()
    x, y = b["x"]+8, b["y"]+b["height"]/2
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+(b["width"]-16)*fraction,y,steps=8)
    page.mouse.up()


def media(page, title, tag, *, fullscreen=True):
    page.get_by_role("button", name=title).click()
    player = page.locator(tag)
    page.wait_for_function("(tag)=>document.querySelector(tag)?.duration > 7",arg=tag)
    page.get_by_role("button",name="Play",exact=True).click()
    page.wait_for_function("(tag)=>document.querySelector(tag).currentTime > .15",arg=tag)
    if tag=="video":
        assert player.evaluate("(e)=>e.videoWidth") == 768
    if tag=="video" and fullscreen:
        page.get_by_role("button",name="Fullscreen").click()
        page.get_by_role("button",name="Exit fullscreen").click()
    page.get_by_role("button",name="Pause",exact=True).click()
    drag_range(page,"Position",.6)
    drag_range(page,"Volume",.3)
    assert player.evaluate("(e)=>e.paused && e.currentTime>4 && e.currentTime<6 && e.volume>.2 && e.volume<.4")
    expect(page.locator(".player-tools output")).to_contain_text(" / 0:08")
    page.get_by_role("button",name="Close").click()


def verify(page, origin):
    button = page.get_by_role
    page.goto(origin+"/#/resources")
    expect(button("button",name="Senior Physics 6 documents")).to_be_visible()
    expect(button("button",name="My School / Class 01 2 documents")).to_be_visible()
    page.evaluate("document.fonts.ready")
    out = ROOT/".cache/qa/resources.png"
    out.parent.mkdir(parents=True,exist_ok=True)
    page.screenshot(path=out)

    button("button",name="Senior Physics 6 documents").click()
    row = page.locator(".resource-line").filter(has_text="Vertical Equilibrium")
    row.get_by_role("button",name="Download",exact=True).click()
    expect(row.get_by_role("button",name="Remove offline copy")).to_be_visible()
    page.reload()
    saved = button("button",name="Vertical Equilibrium Downloaded")
    saved.click()
    image=page.get_by_role("img",name="Vertical Equilibrium")
    page.wait_for_function("document.querySelector('.sheet-center img')?.naturalWidth === 1200")
    width=image.bounding_box()["width"]
    button("button",name="Zoom in").click()
    assert image.bounding_box()["width"]>width*1.2
    button("button",name="Fit to screen").click()
    assert abs(image.bounding_box()["width"]-width)<2
    button("button",name="Close").click()
    button("button",name="Senior Physics 6 documents").click()
    row.get_by_role("button",name="Remove offline copy").click()
    expect(row.get_by_role("button",name="Download",exact=True)).to_be_visible()
    button("button",name="Collections",exact=True).click()
    expect(saved).to_have_count(0)

    button("button",name="User Guide PDF").click()
    # Check ink from the locally rendered page, not just the canvas element.
    ink = """() => {const c=document.querySelector('.sheet-center canvas');
      if(!c || c.width<=300) return false;
      const pixels=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
      for(let i=0;i<pixels.length;i+=16) if(pixels[i+3]===255 && pixels[i]<80) return true;
      return false}"""
    page.wait_for_function(ink)
    old=page.locator("canvas").evaluate("e=>e.toDataURL()")
    button("button",name="Next page").click()
    expect(page.get_by_text("2 / 2",exact=True)).to_be_visible()
    page.wait_for_function("old=>document.querySelector('canvas').toDataURL()!==old",arg=old)
    page.wait_for_function(ink)
    width=page.locator("canvas").bounding_box()["width"]
    button("button",name="Zoom in").click()
    page.wait_for_function("w=>document.querySelector('canvas').clientWidth>w*1.2",arg=width)
    button("button",name="Zoom out").click()
    expect(page.get_by_text("100%",exact=True)).to_be_visible()
    button("button",name="Fit to screen").click()
    button("button",name="Previous page").click()
    expect(page.get_by_text("1 / 2",exact=True)).to_be_visible()
    assert any("pdf.worker.min" in w.url and w.url.startswith(origin) for w in page.workers)
    button("button",name="Close").click()
    media(page,"Uniform Motion Video","video")
    media(page,"An Octave Apart Audio","audio")

    button("button",name="+ Join a Group").click()
    code=page.get_by_role("textbox",name="Invitation code")
    code.click()
    keyboard=page.get_by_role("group",name="Keyboard",exact=True)
    for ch in "lab":
        keyboard.get_by_role("button",name=ch,exact=True).tap()
    keyboard.get_by_role("button",name="Enter",exact=True).tap()
    expect(page.get_by_role("status")).to_contain_text("Cloud accounts and class groups")
    button("button",name="Close",exact=True).click()
    page.request.patch(origin+"/api/system/language", data={"value":"zh-CN"})
    page.reload()
    expect(page.get_by_role("heading",name="资源",exact=True)).to_be_visible()
    button("button",name="+ 加入小组").click()
    page.get_by_role("textbox",name="邀请码").fill("class")
    page.get_by_role("textbox",name="邀请码").press("Enter")
    expect(page.get_by_role("status")).to_contain_text("云端账号与班级小组")
    assert len(page.context.pages)==1


if __name__ == "__main__":
    with TemporaryDirectory() as temp, serve(Path(temp)/"resources.sqlite3") as port, sync_playwright() as driver:
        browser=driver.chromium.launch(channel="chrome")
        context=browser.new_context(has_touch=True,viewport={"width":1800,"height":900},service_workers="block")
        origin=f"http://127.0.0.1:{port}"
        context.route("**/*",lambda route: route.continue_() if route.request.url.startswith(origin+"/") else route.abort())
        page=context.new_page()
        page.set_default_timeout(6500)
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        verify(page,origin)
        assert not errors,errors
        browser.close()
    print("PASS: offline catalog, persistence, PDF worker/pages/zoom, image, video, audio, group keyboard, EN/ZH")
