#!/usr/bin/env python3
"""Generate public/og.png (1200x630) for Cafe Hazeltree.
Deepwater art: abyss gradient, glowing fish tank with lamp, serif wordmark.
Geometry computed from rendered text bounds and ASSERTED before save —
no hardcoded coordinates. ABORTS on overlap or off-canvas.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "public" / "og.png"
W, H = 1200, 630

ABYSS = (12, 27, 37)
ABYSS2 = (7, 17, 25)
CREAM = (239, 233, 216)
GLOW = (67, 207, 178)
GLOW_DIM = (46, 154, 132)
AMBER = (226, 160, 74)
SUBCREAM = (223, 228, 214)
DIMTEAL = (140, 176, 167)
RAIL = (29, 68, 94)

SERIF_CAND = [
    "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]
MONO_CAND = [
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/SFMono-Bold.otf",
    "/Library/Fonts/Verdana Bold.ttf",
]


def pick_font(cands, size, idx=0):
    for c in cands:
        if Path(c).exists():
            try:
                if c.endswith(".ttc"):
                    return ImageFont.truetype(c, size, index=idx)
                return ImageFont.truetype(c, size)
            except Exception:
                continue
    raise SystemExit("FONT MISSING: no candidate in %s" % cands)


def kerned(draw, pos, text, font, fill, tracking, anchor="la"):
    x, y = pos
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    start = x
    if anchor == "ma":
        start = x - total / 2
    top, bot, left, right = H, -1, 10**6, -1
    cx = start
    for ch, wch in zip(text, widths):
        l, t, r, b = draw.textbbox((cx, y), ch, font=font)
        draw.text((cx, y), ch, font=font, fill=fill)
        top = min(top, t); bot = max(bot, b)
        left = min(left, l); right = max(right, r)
        cx += wch + tracking
    return (left, top, right, bot)


def main() -> int:
    img = Image.new("RGB", (W, H), ABYSS)
    d = ImageDraw.Draw(img)

    # abyss wash
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(
            int(ABYSS[0] + (ABYSS2[0] - ABYSS[0]) * t),
            int(ABYSS[1] + (ABYSS2[1] - ABYSS[1]) * t),
            int(ABYSS[2] + (ABYSS2[2] - ABYSS[2]) * t),
        ))

    # ---- art zone: glowing tank at right (fixed envelope, text must clear it)
    ART_LEFT = 700
    tank = (790, 150, 1130, 430)
    # soft glow rings around tank
    cx = (tank[0] + tank[2]) // 2; cy = (tank[1] + tank[3]) // 2
    for r, op in [(210, 40), (170, 60)]:
        ov = Image.new("RGB", (W, H), (0, 0, 0)); od = ImageDraw.Draw(ov)
        od.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GLOW, width=2)
        al = Image.new("L", (W, H), 0); ad = ImageDraw.Draw(al)
        ad.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=2)
        img.paste(ov, (0, 0), al.point(lambda p: p * op // 255))
    d = ImageDraw.Draw(img)
    # tank glass
    d.rounded_rectangle(tank, radius=14, outline=CREAM, width=4)
    # waterline
    d.line([(tank[0], tank[1] + 44), (tank[2], tank[1] + 44)], fill=GLOW, width=3)
    # lamp above tank
    lamp_y = 92
    d.line([(cx - 55, lamp_y - 26), (cx + 55, lamp_y - 26)], fill=AMBER, width=4)
    d.polygon([(cx - 26, lamp_y), (cx + 26, lamp_y), (cx + 38, lamp_y + 22), (cx - 38, lamp_y + 22)],
              fill=(40, 30, 16), outline=AMBER, width=3)
    # rays
    for x0, x1 in [(cx - 30, tank[0] + 40), (cx + 30, tank[2] - 40)]:
        d.line([(cx + (30 if x0 < cx else -30), lamp_y + 26), (x1, tank[1] + 2)], fill=(80, 62, 34), width=2)
    # fish (two)
    def fish(x, y, s, col, fill):
        d.polygon([(x, y), (x + 34 * s, y - 11 * s), (x + 70 * s, y), (x + 34 * s, y + 11 * s)], outline=col, fill=fill, width=3)
        d.polygon([(x + 70 * s, y), (x + 88 * s, y - 10 * s), (x + 88 * s, y + 10 * s)], outline=col, width=3)
        d.ellipse([x + 16 * s, y - 2.5 * s, x + 21 * s, y + 2.5 * s], fill=CREAM)
    fish(tank[0] + 45, tank[1] + 150, 1.5, GLOW, (20, 60, 52))
    fish(tank[0] + 150, tank[1] + 210, 1.1, AMBER, (70, 52, 24))
    # plants
    for px in (tank[0] + 26, tank[0] + 250, tank[2] - 40):
        d.line([(px, tank[3] - 12), (px - 8, tank[3] - 90)], fill=GLOW_DIM, width=3)
        d.line([(px + 12, tank[3] - 12), (px + 16, tank[3] - 70)], fill=GLOW_DIM, width=3)
    # bubbles
    for bx, by, br in [(tank[0] + 90, tank[1] + 70, 7), (tank[0] + 105, tank[1] + 46, 4), (tank[2] - 80, tank[1] + 80, 5)]:
        d.ellipse([bx - br, by - br, bx + br, by + br], outline=GLOW, width=2)
    # stand legs
    d.line([(tank[0] + 20, tank[3]), (tank[0], tank[3] + 40)], fill=(150, 146, 132), width=3)
    d.line([(tank[2] - 20, tank[3]), (tank[2], tank[3] + 40)], fill=(150, 146, 132), width=3)

    # ---- text zone (left)
    kicker_font = pick_font(MONO_CAND, 24)
    word_font = pick_font(SERIF_CAND, 78)
    sub1_font = pick_font(SERIF_CAND, 37)
    sub2_font = pick_font(SERIF_CAND, 30)
    meta_font = pick_font(MONO_CAND, 22)

    left = 84
    kb = kerned(d, (left, 96), "BELLINGHAM'S FIRST AQUARIUM CAFE", kicker_font, GLOW, 3, anchor="la")
    wb = kerned(d, (left, 158), "Cafe Hazeltree", word_font, CREAM, 3, anchor="la")
    s1 = kerned(d, (left, wb[3] + 40), "Late-Night Aquarium Cafe", sub1_font, SUBCREAM, 1, anchor="la")
    s2 = kerned(d, (left, s1[3] + 26), "Coffee · fish tanks · free snacks", sub2_font, AMBER, 1, anchor="la")

    horizon_y = 522
    d.line([(70, horizon_y), (W - 70, horizon_y)], fill=RAIL, width=3)
    mb = kerned(d, (left, 548), "1135 RAILROAD AVE · BELLINGHAM, WA · (360) 392-0733", meta_font, DIMTEAL, 3, anchor="la")

    problems = []
    if kb[1] < 40:
        problems.append(f"kicker top {kb[1]} out of top margin")
    if wb[1] < kb[3] + 12:
        problems.append(f"wordmark top {wb[1]} under kicker bottom {kb[3]}+12")
    if wb[2] > ART_LEFT - 14:
        problems.append(f"wordmark right {wb[2]:.0f} enters art zone at {ART_LEFT}")
    if s1[1] < wb[3] + 24:
        problems.append("subline 1 too close to wordmark")
    if s1[2] > ART_LEFT - 14:
        problems.append(f"subline 1 right {s1[2]:.0f} enters art zone")
    if s2[1] < s1[3] + 12:
        problems.append("sublines touch")
    if s2[2] > ART_LEFT - 14:
        problems.append(f"subline 2 right {s2[2]:.0f} enters art zone")
    if s2[3] > horizon_y - 18:
        problems.append(f"subline 2 bottom {s2[3]} too close to rail {horizon_y}")
    if mb[1] < horizon_y + 12:
        problems.append(f"meta top {mb[1]} above rail {horizon_y}")
    if mb[3] > H - 34:
        problems.append(f"meta bottom {mb[3]} out of bottom margin")
    if mb[2] > W - 70:
        problems.append(f"meta right {mb[2]} out of right margin")
    if kb[2] > ART_LEFT - 14:
        problems.append(f"kicker right {kb[2]:.0f} enters art zone")

    if problems:
        for p in problems:
            print("OG PROBLEM:", p)
        return 1

    img.save(OUT, "PNG", optimize=True)
    size = OUT.stat().st_size
    print(f"OG OK {OUT} {size} B  bounds: kicker{kb[0]:.0f}-{kb[2]:.0f}/{kb[1]:.0f}-{kb[3]:.0f} word{wb[0]:.0f}-{wb[2]:.0f}/{wb[1]:.0f}-{wb[3]:.0f} s1r{s1[2]:.0f} s2r{s2[2]:.0f} meta{mb[0]:.0f}-{mb[2]:.0f}/{mb[1]:.0f}-{mb[3]:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
