"""Compose the 28 November 2026 front page into assets/entry.png.

The page starts from the generated hero illustration in assets/: a
masthead with the date, the illustration as a banner, a lead story
spanning the width, and three shorter stories set side by side below.
Pillow does the drawing; running this file again produces the same PNG."""

import pathlib as pl

from PIL import Image as _Pic
from PIL import ImageDraw as _Canvas
from PIL import ImageFont as _Type

BASE = pl.Path(__file__).resolve().parent
FOLDER = BASE / "assets"
HERO = "media-generation-news-20261128-hero-0-d65d34dd-1b81-46fe-b33a-5796be55e983.webp"
OUT = FOLDER / "entry.png"

W, H = 1024, 1024
CAP = 1_048_576
PAD = 48
BG = (244, 239, 228)
FG = (24, 24, 26)
ACCENT = (178, 34, 34)
BODY = (52, 50, 46)
MUTED = (96, 92, 84)

FONTS = "/usr/share/fonts/truetype/dejavu"
BOLD_SERIF = FONTS + "/DejaVuSerif-Bold.ttf"
PLAIN_SERIF = FONTS + "/DejaVuSerif.ttf"
PLAIN_SANS = FONTS + "/DejaVuSans.ttf"
BOLD_SANS = FONTS + "/DejaVuSans-Bold.ttf"

TOP_STORY = ("TAIWAN",
             "KMT sweeps Taiwan's local elections",
             "The opposition KMT wins 11 of 22 mayor and county posts, "
             "and voters pass the nuclear referendum by 62% to 38%, "
             "ending the island's nuclear phase-out. The DPP holds 10.")

SIDE_STORIES = [
    ("MYANMAR",
     "Airstrikes kill at least 30 in Myanmar",
     "Three military airstrikes kill at least 30 people, witnesses "
     "say, including 21 at a wedding venue -- days after a court found "
     "the state committed genocide."),
    ("THE GULF", "Two more tankers struck by mines",
     "Iran's Revolutionary Guards say two more tankers exploded after "
     "hitting mines near Oman's Khasab port, as the Gulf war grinds on."),
    ("UNITED STATES",
     "Macy's 100th parade marches at last",
     "A day late after its first-ever postponement, the 100th Macy's "
     "Thanksgiving Day Parade steps off in New York with 100 balloons.")]

SUBTITLE = "Ballots in Taipei, balloons over New York: a Saturday of votes"
FOOTLINE = "Also: UK pensions dept confirms cyber attack  •  LA shaken by M5.0 quake  •  Kunar school blast kills 10, wounds 110"


def font(path, size):
    return _Type.truetype(path, size)


def split_lines(text, face, limit, pen):
    """Break text into lines that fit inside limit, measured with pen."""
    parts = text.split()
    rows = []
    row = ""
    for part in parts:
        attempt = f"{row} {part}".strip()
        ok = pen.textlength(attempt, font=face) <= limit or not row
        if ok:
            row = attempt
        if not ok:
            rows.append(row)
            row = part
    if row:
        rows.append(row)
    return list(rows)


def draw_story(pen, x, top, width, story, head_px, body_px):
    """Set one story at x, top: red tag, serif headline, sans body."""
    tag = font(BOLD_SANS, 18 if width < 400 else 20)
    head = font(BOLD_SERIF, head_px)
    body = font(PLAIN_SANS, body_px)
    pen.text((x, top), story[0], font=tag, fill=ACCENT)
    y = top + 26
    for row in split_lines(story[1], head, width, pen):
        pen.text((x, y), row, font=head, fill=FG)
        y += head_px + 6
    y += 3
    for row in split_lines(story[2], body, width, pen):
        pen.text((x, y), row, font=body, fill=BODY)
        y += body_px + 4


def draw_banner(sheet, pen):
    """Crop the hero art to a banner and set it under the masthead."""
    art = _Pic.open(FOLDER / HERO).convert("RGB")
    aw, ah = art.size
    ratio = 928 / 296
    if aw / ah > ratio:
        trim = int(ah * ratio)
        art = art.crop(((aw - trim) // 2, 0, (aw + trim) // 2, ah))
    if aw / ah <= ratio:
        trim = int(aw / ratio)
        art = art.crop((0, (ah - trim) // 2, aw, (ah + trim) // 2))
    art = art.resize((928, 296), _Pic.LANCZOS)
    sheet.paste(art, (PAD, 168))
    pen.rectangle([PAD, 168, 976, 464], outline=FG, width=3)
    pen.text((512, 474), SUBTITLE, font=font(PLAIN_SERIF, 24), fill=MUTED, anchor="ma")


def assemble():
    sheet = _Pic.new("RGB", (W, H), BG)
    pen = _Canvas.Draw(sheet)
    pen.text((512, 26), "THE WORLD IN ONE PAGE", font=font(BOLD_SERIF, 60), fill=FG, anchor="ma")
    pen.text((512, 100), "SATURDAY 28 NOVEMBER 2026", font=font(BOLD_SANS, 28), fill=ACCENT, anchor="ma")
    pen.line([(PAD, 142), (976, 142)], fill=FG, width=4)
    pen.line([(PAD, 150), (976, 150)], fill=FG, width=1)
    draw_banner(sheet, pen)
    pen.line([(PAD, 512), (976, 512)], fill=FG, width=2)
    draw_story(pen, PAD, 526, 928, TOP_STORY, 32, 21)
    pen.line([(PAD, 676), (976, 676)], fill=MUTED, width=1)
    for n, story in enumerate(SIDE_STORIES):
        draw_story(pen, PAD + n * 320, 692, 288, story, 24, 19)
    pen.line([(PAD, 968), (976, 968)], fill=FG, width=2)
    pen.text((512, 980), FOOTLINE, font=font(PLAIN_SANS, 16), fill=MUTED, anchor="ma")
    sheet.save(OUT, "PNG", optimize=True)
    size = OUT.stat().st_size
    print(f"wrote {OUT} ({W}x{H}, {size} bytes)")
    if size > CAP:
        raise SystemExit(f"entry.png is {size} bytes, above the 1 MiB cap")


_START = __name__ == "__main__"
if _START:
    assemble()
