"""Rebuild the original SP ONE samples (optional authoring dependencies in README)."""
import math
import wave
from array import array
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "backend/samples"
FONT = ROOT / "frontend/public/assets/fonts/LiberationSerif-Regular.ttf"
PAPER = "#f5f1e7"
INK = "#182724"
ACCENT = "#32685c"


def book(name, title, pages):
    canvas = Canvas(str(OUT / name), pagesize=(720, 480), invariant=True)
    canvas.setTitle(title)
    for number, (topic, question, equation, note) in enumerate(pages, 1):
        canvas.setFillColor(PAPER)
        canvas.rect(0, 0, 720, 480, fill=1, stroke=0)
        canvas.setFillColor(ACCENT)
        canvas.setFont("Physics", 16)
        canvas.drawString(44, 433, "Senior Physics   /   " + title)
        canvas.setStrokeColor(ACCENT)
        canvas.line(44, 413, 676, 413)
        canvas.setFillColor(INK)
        canvas.setFont("Physics", 39)
        canvas.drawString(44, 339, topic)
        canvas.setFont("Physics", 19)
        canvas.drawString(44, 284, question)
        canvas.setFont("Physics", 35)
        canvas.drawString(44, 195, equation)
        canvas.setFont("Physics", 19)
        canvas.drawString(44, 131, note)
        canvas.line(44, 62, 676, 62)
        canvas.setFont("Physics", 14)
        canvas.drawRightString(676, 38, f"{number} / {len(pages)}")
        canvas.showPage()
    canvas.save()


def card(name, title, horizontal):
    image = Image.new("RGB", (1200, 720), PAPER)
    draw = ImageDraw.Draw(image)
    def label(x, y, text, size):
        draw.text((x, y), text, fill=INK, font=ImageFont.truetype(str(FONT), size))
    label(68, 46, title, 58)
    draw.line((70, 148, 1130, 148), fill=ACCENT, width=2)
    draw.rectangle((506, 322, 692, 467), outline=INK, width=5)
    draw.line((265, 470, 935, 470), fill=INK, width=4)
    for y, sign, text in [(202, 1, "Normal force"), (571, -1, "Weight")]:
        draw.line((600, 395, 600, y), fill=ACCENT, width=7)
        draw.polygon([(600,y),(589,y+sign*21),(611,y+sign*21)], fill=ACCENT)
        label(625, y-17, text, 30)
    if horizontal:
        draw.line((600,395,872,395), fill=ACCENT, width=7)
        draw.polygon([(880,395),(857,383),(857,407)], fill=ACCENT)
        label(755,345,"Applied force",30)
    label(68, 636, "The vertical forces balance. " + ("The net force points right." if horizontal else "The block remains at rest."), 32)
    image.save(OUT / name)


def motion():
    size = (768, 432)
    writer = imageio_ffmpeg.write_frames(str(OUT/"motion.mp4"), size, fps=24,
                                          codec="libx264", output_params=["-movflags","+faststart"])
    writer.send(None)
    font = ImageFont.truetype(str(FONT), 32)
    try:
        for frame in range(192):
            t = frame / 24
            x = 68 + round(t*75)
            im = Image.new("RGB", size, PAPER)
            d = ImageDraw.Draw(im)
            d.text((44,36), "Uniform motion", font=font, fill=INK)
            d.line((68,280,668,280), fill=INK, width=3)
            for tick in range(9):
                tx = 68 + 75*tick
                d.line((tx,272,tx,292), fill=INK, width=2)
            d.ellipse((x-18,242,x+18,278), fill=ACCENT)
            d.text((48,333), f"t = {t:4.2f} s     x = {t:4.2f} m     v = 1 m/s", font=font, fill=INK)
            writer.send(im.tobytes())
    finally:
        writer.close()


def tones():
    rate = 22050
    samples = array("h")
    for i in range(rate*8):
        t = i / rate
        phase = t % 4
        envelope = max(0, min(1, phase*10, (4-phase)*10))
        samples.append(round(5800*envelope*math.sin(2*math.pi*(220 if t<4 else 440)*t)))
    with wave.open(str(OUT/"octave.wav"), "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        wav.writeframes(samples.tobytes())


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    pdfmetrics.registerFont(TTFont("Physics", str(FONT)))
    book("guide.pdf", "User Guide", [
        ("Read a force diagram", "Start by identifying the forces acting on one object.",
         "Net force = mass × acceleration", "Opposing forces cancel when their magnitudes are equal."),
        ("Track a moving object", "In Uniform Motion, each tick on the track represents one metre.",
         "Distance = speed × time", "Pause at three seconds. How far has the object travelled?")])
    book("practice.pdf", "Mechanics Practice", [
        ("Find the acceleration", "A 2 kg cart experiences a net force of 6 N to the right.",
         "a = F / m", "Predict the direction and magnitude before turning the page."),
        ("Check your prediction", "Acceleration points in the direction of the net force.",
         "6 N / 2 kg = 3 m/s²", "At constant force, doubling the mass halves the acceleration.")])
    card("forces.png", "Forces on a moving block", True)
    card("equilibrium.png", "Vertical equilibrium", False)
    motion()
    tones()
