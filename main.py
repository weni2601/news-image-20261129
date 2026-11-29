#!/usr/bin/env python3
"""The World in One Day -- Sunday, 29 November 2026.

make.fun bounty: news-image-20261129
https://make.fun/bounty/news-image-20261129

One-page newspaper summary, built from scratch. The FRAMEWORK follows
the front-page pattern the user liked (dark masthead bar with story
counts, big serif date title, italic deck, UTC timeline strip, a lead
story with a seat chart beside a numbered "where it happened" map,
twelve drawn-scene cards with status badges, an "also on" list, a date
check box and a status legend). Every headline, summary, drawing,
colour and line of code here is original to this entry -- no text,
image or layout was copied from any other entry, including the example
that inspired the framework.

Deterministic and offline: reads the fixed story list from news.json,
draws a 1024x1024 PNG to /output/entry.png (and entry.png beside this
file). No network, no randomness, no current time, so two runs give
byte-identical output.

Requires: Python 3.13 (also runs on 3.12), Pillow.
"""

import hashlib
import json
import math
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = Path(__file__).resolve().parent

# --- original palette ------------------------------------------------------
INK = (18, 32, 54)          # deep navy masthead
INK2 = (30, 52, 84)
GOLD = (214, 172, 66)
PAPER = (252, 249, 240)
CARD = (255, 255, 255)
EDGE = (206, 198, 182)
TEXT = (24, 24, 24)
GREY = (96, 96, 96)
RED = (178, 44, 32)
CREAM = (240, 234, 220)
MAPBG = (233, 224, 202)
MAPLAND = (198, 184, 150)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

STATUS_FILL = {"CONFIRMED": (38, 110, 178), "REPORTED": (198, 118, 18),
               "CLAIM": (178, 44, 36), "OFFICIAL": (34, 52, 82)}


def font(size, bold=False, serif=False):
    path = (SERIF_B if serif and bold else SERIF if serif
            else SANS_B if bold else SANS)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def trunc(d, text, f, max_w):
    if d.textlength(text, font=f) <= max_w:
        return text
    while text and d.textlength(text + "...", font=f) > max_w:
        text = text[:-1].rstrip()
    return text + "..."


def hexcol(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def pill(d, x, y, text, fill, f):
    """Small rounded status/tag pill; returns its width."""
    w = int(d.textlength(text, font=f)) + 12
    h = f.size + 7
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    d.text((x + 6, y + 3), text, font=f, fill=(255, 255, 255))
    return w


def draw_scene(d, kind, x, y, w, h, accent):
    """Original geometric mini-scene for a drawn-scene card."""
    d.rectangle([x, y, x + w, y + h], fill=accent)
    white = (255, 255, 255)
    cx, cy = x + w // 2, y + h // 2
    if kind == "tanker":
        d.polygon([(cx - 70, cy + 2), (cx + 70, cy + 2), (cx + 48, cy + 16),
                   (cx - 48, cy + 16)], fill=white)
        d.rectangle([cx - 30, cy - 16, cx + 6, cy + 2], fill=white)
        d.polygon([(cx + 26, cy - 18), (cx + 34, cy - 2), (cx + 18, cy - 2)],
                  fill=(255, 190, 80))
        for wx in (-64, -24, 16, 56):
            d.line([(cx + wx - 10, cy + 22), (cx + wx + 10, cy + 22)],
                   fill=white, width=2)
    elif kind == "ballot":
        d.rectangle([cx - 34, cy - 8, cx + 34, cy + 16], outline=white, width=3)
        d.rectangle([cx - 34, cy - 18, cx + 34, cy - 8], fill=white)
        d.line([(cx - 18, cy + 4), (cx - 4, cy + 12), (cx + 22, cy - 6)],
               fill=white, width=4)
    elif kind == "cross":
        d.rectangle([cx - 7, cy - 18, cx + 7, cy + 18], fill=white)
        d.rectangle([cx - 18, cy - 7, cx + 18, cy + 7], fill=white)
    elif kind == "sun":
        d.ellipse([cx - 30, cy - 14, cx - 2, cy + 14], fill=white)
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            d.line([(cx - 16 + 20 * math.cos(a), cy + 20 * math.sin(a)),
                    (cx - 16 + 27 * math.cos(a), cy + 27 * math.sin(a))],
                   fill=white, width=2)
        d.line([(cx + 22, cy - 16), (cx + 22, cy + 18)], fill=white, width=3)
        d.line([(cx + 22, cy - 16), (cx + 8, cy - 4)], fill=white, width=2)
        d.line([(cx + 22, cy - 16), (cx + 36, cy - 4)], fill=white, width=2)
    elif kind == "shield":
        d.polygon([(cx - 20, cy - 18), (cx + 20, cy - 18), (cx + 20, cy + 2),
                   (cx, cy + 20), (cx - 20, cy + 2)], outline=white, width=3)
        d.line([(cx - 9, cy + 1), (cx - 2, cy + 8), (cx + 11, cy - 8)],
               fill=white, width=3)
    elif kind == "burst":
        pts = []
        for i in range(12):
            a = math.radians(i * 30)
            r = 20 if i % 2 == 0 else 8
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=white)
    elif kind == "ship":
        d.polygon([(cx - 52, cy + 4), (cx + 52, cy + 4), (cx + 34, cy + 16),
                   (cx - 34, cy + 16)], fill=white)
        d.line([(cx, cy - 18), (cx, cy + 4)], fill=white, width=3)
        d.polygon([(cx, cy - 18), (cx, cy + 2), (cx + 26, cy + 2)], fill=white)
    elif kind == "target":
        for r in (18, 12, 6):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=white, width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=white)
    elif kind == "bus":
        d.rounded_rectangle([cx - 44, cy - 14, cx + 44, cy + 12], radius=6,
                            fill=white)
        for wx in (-34, -12, 10, 32):
            d.rectangle([cx + wx - 7, cy - 8, cx + wx + 7, cy + 2], fill=accent)
        d.ellipse([cx - 30, cy + 10, cx - 18, cy + 20], fill=(30, 30, 30))
        d.ellipse([cx + 18, cy + 10, cx + 30, cy + 20], fill=(30, 30, 30))
    elif kind == "scales":
        d.line([(cx, cy - 18), (cx, cy + 16)], fill=white, width=3)
        d.line([(cx - 26, cy - 14), (cx + 26, cy - 14)], fill=white, width=3)
        d.polygon([(cx - 34, cy - 2), (cx - 18, cy - 2), (cx - 26, cy + 10)],
                  outline=white, width=2)
        d.polygon([(cx + 18, cy - 2), (cx + 34, cy - 2), (cx + 26, cy + 10)],
                  outline=white, width=2)
    elif kind == "ball":
        d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], outline=white, width=3)
        d.polygon([(cx - 6, cy - 12), (cx + 8, cy - 10), (cx + 12, cy + 2),
                   (cx, cy + 12), (cx - 12, cy + 4)], outline=white, width=2)
    elif kind == "chart":
        for i, bh in enumerate((10, 18, 14, 22)):
            bx = cx - 36 + i * 18
            d.rectangle([bx, cy + 12 - bh, bx + 12, cy + 12], fill=white)
    else:
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], outline=white, width=4)


# --- lead illustration: Taipei 101 over mountains, original drawing --------
def draw_taipei(d, x, y, w, h):
    sky = (206, 224, 236)
    d.rectangle([x, y, x + w, y + h], fill=sky)
    # distant mountains
    d.polygon([(x, y + h), (x + 70, y + 62), (x + 150, y + h)], fill=(150, 176, 140))
    d.polygon([(x + 110, y + h), (x + 210, y + 52), (x + w, y + h)],
              fill=(126, 156, 122))
    # birds
    for bx, by in ((x + 30, y + 18), (x + 62, y + 30), (x + 96, y + 14)):
        d.arc([bx - 8, by - 5, bx + 8, by + 5], 200, 340, fill=(60, 70, 80), width=2)
    # Taipei 101: tapering stacked tiers
    cx = x + w // 2 + 18
    base_y = y + h - 58
    tiers = [(86, 16), (76, 15), (66, 15), (56, 14), (46, 14), (36, 13), (26, 12)]
    ty = base_y
    for tw, th in tiers:
        d.rectangle([cx - tw // 2, ty - th, cx + tw // 2, ty],
                    fill=(52, 74, 96), outline=(30, 48, 70))
        ty -= th
    d.line([(cx, ty + 2), (cx, ty - 16)], fill=(52, 74, 96), width=3)
    d.ellipse([cx - 3, ty - 20, cx + 3, ty - 14], fill=(52, 74, 96))
    # window dots on the widest tier
    for wx in range(cx - 34, cx + 35, 12):
        d.rectangle([wx, base_y - 11, wx + 4, base_y - 5], fill=(220, 232, 244))
    # VOTE box
    d.rectangle([x + 10, y + h - 52, x + 66, y + h - 14], fill=(255, 255, 255),
                outline=(40, 60, 90), width=2)
    d.line([(x + 20, y + h - 33), (x + 28, y + h - 25), (x + 46, y + h - 43)],
           fill=(40, 90, 170), width=3)
    d.text((x + 22, y + h - 22), "VOTE", font=font(9, bold=True), fill=(40, 60, 90))
    # caption band
    d.rectangle([x, y + h - 58, x + w, y + h], fill=(255, 255, 255))
    d.line([(x, y + h - 58), (x + w, y + h - 58)], fill=EDGE, width=1)


def lead_block(d, s, data, x, y, w, h):
    """Lead story: art left, headline + seat chart middle, map right."""
    # --- art (left third) ---
    ax, aw = x, 288
    draw_taipei(d, ax, y, aw, h)
    cap = wrap(d, data["lead_caption"], font(9), aw - 16)
    cy = y + h - 54
    for line in cap[:2]:
        d.text((ax + 8, cy), line, font=font(9), fill=(50, 50, 50))
        cy += 12
    # --- headline (middle) ---
    mx, mw = x + 296, 392
    d.rectangle([mx, y + 2, mx + 88, y + 20], fill=RED)
    d.text((mx + 7, y + 5), s["tag"], font=font(10, bold=True), fill=(255, 255, 255))
    d.text((mx + 96, y + 5), "TAIPEI  •  EAST ASIA  •  ELECTION",
           font=font(10, bold=True), fill=RED)
    hf = font(25, bold=True, serif=True)
    lines = wrap(d, s["headline"], hf, mw)[:3]
    ly = y + 26
    for line in lines:
        d.text((mx, ly), line, font=hf, fill=TEXT)
        ly += 29
    d.text((mx, ly + 2), "22 CITIES AND COUNTIES  •  UNOFFICIAL COUNT",
           font=font(10, bold=True), fill=TEXT)
    # seat squares: 11 KMT blue, 1 grey, 10 DPP green
    sy = ly + 24
    sq, gap = 14, 2
    cols = [(38, 110, 178)] * 11 + [(150, 150, 150)] + [(26, 122, 76)] * 10
    for i, c in enumerate(cols):
        d.rectangle([mx + i * (sq + gap), sy, mx + i * (sq + gap) + sq, sy + sq],
                    fill=c)
    d.text((mx, sy + 18), "■ KMT 11      ■ Indep. 1      ■ DPP 10  (5 in 2022)",
           font=font(10, bold=True), fill=TEXT)
    note = wrap(d, data["lead_note"], font(10), mw)
    ny = sy + 38
    for line in note[:2]:
        d.text((mx, ny), line, font=font(10), fill=(60, 60, 60))
        ny += 13
    src_y = y + h - 18
    d.text((mx, src_y), "11:00 UTC results in  •  Focus Taiwan/CNA  •  AP  •  Reuters",
           font=font(9), fill=GREY)
    pill(d, mx + mw - 92, src_y - 3, "CONFIRMED", STATUS_FILL["CONFIRMED"],
         font(8, bold=True))
    # --- map (right) ---
    map_box(d, x + 696, y, 312, h)


MAP_PINS = [("1 Taipei", 121, 25), ("2 Hormuz", 57, 26.5), ("3 Madrid", -3.7, 40.4),
            ("4 Gaza", 34.5, 31.5), ("5 Beijing", 116, 40), ("6 London", -0.1, 51.5),
            ("7 Shan", 96, 21), ("8 Benghazi", 20, 32), ("9 Kyiv", 30.5, 50.5),
            ("10 Melbourne", 145, -38), ("11 Comayagua", -87.6, 14.5),
            ("12 San Francisco", -122, 37.8), ("13 Kunar", 71, 35)]

# tiny fixed nudges so close pins (London/Kyiv/Benghazi/Hormuz/Kunar/Gaza)
# do not sit on top of each other at this small scale
PIN_NUDGE = {"1": (2, 5), "2": (4, 7), "3": (2, 7), "4": (8, 3), "5": (4, -5),
             "6": (-8, -8), "8": (-6, 4), "9": (6, -6), "13": (-8, -2)}

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 73), (-75, 62), (-70, 45), (-75, 35), (-80, 25), (-90, 20),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 48), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-48, -28), (-55, -35), (-65, -40), (-70, -50), (-73, -40), (-70, -30),
     (-75, -18), (-80, -5)],
    [(-10, 36), (0, 37), (10, 38), (18, 40), (23, 40), (28, 41), (30, 46),
     (28, 55), (20, 58), (10, 60), (5, 58), (0, 50), (-5, 48), (-10, 44)],
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15), (48, 11),
     (51, 10), (48, 0), (40, -10), (35, -20), (30, -28), (20, -35),
     (15, -30), (12, -18), (8, -2), (9, 4), (-8, 4), (-15, 12), (-17, 15),
     (-10, 30)],
    [(30, 70), (50, 72), (70, 73), (90, 75), (110, 76), (130, 72), (150, 70),
     (160, 60), (158, 50), (142, 45), (140, 38), (130, 33), (122, 30),
     (120, 22), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22),
     (85, 20), (80, 8), (75, 8), (70, 20), (60, 25), (55, 26), (50, 29),
     (45, 30), (40, 35), (35, 36), (30, 40), (28, 45), (30, 55), (30, 65)],
    [(113, -22), (122, -14), (132, -12), (142, -11), (150, -22), (153, -28),
     (150, -37), (140, -38), (130, -32), (124, -33), (115, -35), (113, -25)],
]


def map_box(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=EDGE, width=1)
    d.text((x + 8, y + 4), "WHERE IT HAPPENED", font=font(11, bold=True), fill=TEXT)
    d.text((x + w - 118, y + 6), "pins = picture numbers", font=font(9), fill=GREY)
    mx0, my0, mw, mh = x + 6, y + 24, w - 12, 110

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw,
                my0 + (85 - lat) / 145 * mh)

    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=MAPBG)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=MAPLAND)
    for name, lon, lat in MAP_PINS:
        px, py = proj(lon, lat)
        n = name.split(" ", 1)[0]
        dx, dy = PIN_NUDGE.get(n, (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=INK, outline=(255, 255, 255))
        tf = font(7, bold=True)
        tw = d.textlength(n, font=tf)
        d.text((px - tw / 2, py - 5), n, font=tf, fill=(255, 255, 255))
    # legend: 3 columns
    ly = my0 + mh + 6
    cols = [MAP_PINS[i:i + 5] for i in (0, 5, 10)]
    for ci, group in enumerate(cols):
        lx = x + 8 + ci * 104
        for ri, (name, _, _) in enumerate(group):
            d.text((lx, ly + ri * 11), name, font=font(8), fill=(50, 50, 50))


# --- drawn-scene cards 2-13 -----------------------------------------------
PLACES = {"hormuz": "Hormuz", "spain": "Madrid", "gaza": "Gaza",
          "china": "Beijing", "uk": "London", "myanmar": "Shan",
          "benghazi": "Benghazi", "ukraine-deep": "Kyiv",
          "victoria": "Melbourne", "honduras": "Comayagua",
          "apple-openai": "California", "kunar": "Kunar"}

LEADS = {"hormuz": "Tanker ablaze east of the strait",
         "spain": "PP ahead at about 31%",
         "gaza": "17 MSF staff now killed",
         "china": "A first for solar and wind",
         "uk": "Payments continue as normal",
         "myanmar": "21 dead, incl. 5 children",
         "benghazi": "Merkury sunk in Benghazi port",
         "ukraine-deep": "Strikes span 1,500 miles",
         "victoria": "12 years of Labor rule ends",
         "honduras": "9 dead in Comayagua",
         "apple-openai": "Vendor pressure alleged",
         "kunar": "7 dead, about 100 hurt"}


def scene_card(d, s, x, y, w, h):
    accent = hexcol(s["accent"])
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=EDGE, width=1)
    draw_scene(d, s["icon"], x + 1, y + 1, w - 2, 40, accent)
    # number circle, top-left
    d.ellipse([x + 2, y + 2, x + 22, y + 22], fill=INK, outline=(255, 255, 255))
    nf = font(11, bold=True)
    n = str(s["num"])
    d.text((x + 12 - d.textlength(n, font=nf) / 2, y + 5), n, font=nf,
           fill=(255, 255, 255))
    # status pill, top-left inside art
    pill(d, x + 26, y + 5, s["status"], STATUS_FILL[s["status"]], font(8, bold=True))
    # category tag, top-right, black
    tf = font(8, bold=True)
    tw = int(d.textlength(s["tag"], font=tf)) + 10
    d.rectangle([x + w - tw - 4, y + 5, x + w - 4, y + 5 + tf.size + 7], fill=(20, 20, 20))
    d.text((x + w - tw + 1, y + 8), s["tag"], font=tf, fill=(255, 255, 255))
    # region line
    place = PLACES.get(s["id"], "")
    d.text((x + 6, y + 46), f"{s['region'].upper()}  •  {place}",
           font=font(9, bold=True), fill=RED)
    # headline, serif bold, two lines
    hf = font(12, bold=True, serif=True)
    lines = wrap(d, s["headline"], hf, w - 12)[:2]
    ly = y + 58
    for line in lines:
        d.text((x + 6, ly), line, font=hf, fill=TEXT)
        ly += 14
    # bold lead line
    d.text((x + 6, y + 88), trunc(d, LEADS[s["id"]], font(10, bold=True), w - 12),
           font=font(10, bold=True), fill=TEXT)
    # body, one line
    d.text((x + 6, y + 102), trunc(d, s["body"], font(9), w - 12),
           font=font(9), fill=(70, 70, 70))
    # time + source
    d.text((x + 6, y + 116),
           trunc(d, f"{s['time']}  •  {s['source']}", font(8), w - 12),
           font=font(8), fill=GREY)


def build(data):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    stories = sorted(data["stories"], key=lambda s: s["num"])
    lead = stories[0]
    grid = stories[1:13]
    also = stories[13:]
    n_regions = len({s["region"] for s in stories})
    n_fields = len({s["field"] for s in stories})

    # --- masthead bar -------------------------------------------------------
    d.rectangle([0, 0, W, 26], fill=INK)
    d.text((16, 5), "THE WORLD IN ONE DAY", font=font(13, bold=True),
           fill=(255, 255, 255))
    stats = (f"39 STORIES  •  {n_regions} REGIONS  •  {n_fields} FIELDS  •  "
             "13 DRAWN SCENES  •  ALL HAPPENED OR FIRST REPORTED ON SUN 29 NOV 2026")
    sf = font(9, bold=True)
    d.text((W - 16 - d.textlength(stats, font=sf), 7), stats, font=sf, fill=GOLD)
    d.rectangle([0, 26, W, 29], fill=GOLD)

    # --- serif date title + deck --------------------------------------------
    tf = font(40, bold=True, serif=True)
    title = data["title"]
    d.text(((W - d.textlength(title, font=tf)) / 2, 33), title, font=tf, fill=TEXT)
    sub = data["subtitle"]
    suf = font(14, serif=True)
    d.text(((W - d.textlength(sub, font=suf)) / 2, 78), sub, font=suf, fill=RED)

    # --- UTC timeline strip ---------------------------------------------------
    d.rectangle([0, 96, W, 114], fill=CREAM)
    d.line([(0, 96), (W, 96)], fill=EDGE, width=1)
    d.line([(0, 114), (W, 114)], fill=EDGE, width=1)
    d.text((16, 100), "SUNDAY IN UTC", font=font(10, bold=True), fill=TEXT)
    for i, (t, label) in enumerate(data["timeline"]):
        mx = 150 + i * 172
        d.text((mx, 100), t, font=font(10, bold=True), fill=RED)
        d.text((mx + 46, 100), label, font=font(10), fill=TEXT)

    # --- lead block -----------------------------------------------------------
    lead_block(d, lead, data, 8, 118, 1008, 202)

    # --- drawn-scene cards 2-13 ----------------------------------------------
    cw, ch, gap = 246, 128, 8
    for i, s in enumerate(grid):
        col, row = i % 4, i // 4
        scene_card(d, s, 8 + col * (cw + gap), 326 + row * (ch + 4), cw, ch)

    # --- also-on list 14-39 ----------------------------------------------------
    d.line([(8, 724), (W - 8, 724)], fill=RED, width=2)
    d.text((8, 730), "ALSO ON SUNDAY 29 NOVEMBER", font=font(12, bold=True), fill=RED)
    d.text((W - 8 - d.textlength("26 more stories, each with its source", font=font(10)), 732),
           "26 more stories, each with its source", font=font(10), fill=GREY)
    col_w = 320
    for ci in range(3):
        chunk = also[ci * 9:(ci + 1) * 9]
        cx = 8 + ci * (col_w + 16)
        for ri, s in enumerate(chunk):
            ry = 750 + ri * 19
            nf = font(10, bold=True)
            d.text((cx, ry), str(s["num"]), font=nf, fill=RED)
            sw = d.textlength(s["source"], font=font(9))
            hw = col_w - 26 - sw - 8
            head = trunc(d, s["headline"], font(10, bold=True), hw)
            d.text((cx + 24, ry), head, font=font(10, bold=True), fill=TEXT)
            hx = cx + 24 + d.textlength(head, font=font(10, bold=True)) + 5
            d.text((hx, ry), s["source"], font=font(9), fill=GREY)

    # --- date check --------------------------------------------------------------
    d.rectangle([8, 924, W - 8, 960], outline=RED, width=2)
    d.text((14, 930), "DATE CHECK", font=font(10, bold=True), fill=RED)
    lines = wrap(d, data["date_check"], font(10), 880)
    d.text((102, 930), lines[0], font=font(10), fill=TEXT)
    if len(lines) > 1:
        d.text((14, 944), lines[1], font=font(10), fill=TEXT)

    # --- footer legend --------------------------------------------------------------
    lx = 8
    for status, desc in (("OFFICIAL", "an authority's word"),
                         ("CONFIRMED", "2+ outlets"),
                         ("REPORTED", "witnesses or one outlet"),
                         ("CLAIM", "one side, unverified")):
        w = pill(d, lx, 966, status, STATUS_FILL[status], font(8, bold=True))
        lx += w + 5
        d.text((lx, 968), desc, font=font(9), fill=GREY)
        lx += int(d.textlength(desc, font=font(9))) + 14
    note = "≈ approx. time  •  no market moves on a Sunday  •  all art drawn"
    d.text((8, 984), note, font=font(9), fill=GREY)
    credit = data["credit"]
    d.text((W - 8 - d.textlength(credit, font=font(9)), 984), credit,
           font=font(9), fill=GREY)
    d.text((8, 1000), data["footer"], font=font(8), fill=GREY)
    return img


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    with open(HERE / "news.json", encoding="utf-8") as fh:
        data = json.load(fh)
    stories = data["stories"]
    assert len(stories) == 39, len(stories)
    assert len({s["region"] for s in stories}) == 12
    assert len({s["field"] for s in stories}) == 22
    assert [s["num"] for s in sorted(stories, key=lambda s: s["num"])] == list(range(1, 40))
    img = build(data)
    assert img.size == (W, H), img.size
    # The grader runs this in a read-only copy of the repo (cwd /), so the
    # only guaranteed-writable output is $MAKEFUN_OUTPUT_DIR (/output).
    # A second copy beside this file is a convenience for local runs only:
    # never let it fail the run when the repo dir is read-only.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    main_out = out_dir / "entry.png"
    img.save(main_out, format="PNG", optimize=True)
    size = main_out.stat().st_size
    print(f"wrote {main_out} ({img.size[0]}x{img.size[1]}, {size} bytes)")
    print(f"sha256 {sha256_of(main_out)}")
    local_out = HERE / "entry.png"
    try:
        img.save(local_out, format="PNG", optimize=True)
        print(f"wrote {local_out} ({size} bytes)")
    except OSError:
        pass
    if size >= 1024 * 1024:
        print("WARNING: file is 1 MiB or larger", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
