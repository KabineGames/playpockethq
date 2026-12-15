"""Per-game Open Graph images (1200x630) for link previews, Discover, Pinterest, Flipboard.
Run locally after adding a game: py -3 make_og.py  (needs Pillow; not part of build_site.py)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
W, H = 1200, 630
BG, GREEN, WHITE, MUTED = (7, 11, 9), (34, 214, 106), (240, 246, 242), (140, 160, 150)
FD = Path("C:/Windows/Fonts")

def font(name, size, variation=None):
    f = ImageFont.truetype(str(FD / name), size)
    if variation:
        try: f.set_variation_by_name(variation)
        except Exception: pass
    return f

def base():
    im = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG); g = ImageDraw.Draw(glow)
    g.ellipse((W*0.78-360, -260, W*0.78+360, 360), fill=(18, 70, 40))
    g.ellipse((-300, H-260, 340, H+340), fill=(14, 52, 30))
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(140)), 0.9)
    d = ImageDraw.Draw(im)
    for x in range(16, W, 32):
        for y in range(16, H, 32): d.point((x, y), fill=(30, 44, 36))
    return im

def fit(d, text, f_name, max_w, start, variation=None):
    s = start
    while s > 30:
        f = font(f_name, s, variation)
        if d.textlength(text, font=f) <= max_w: return f
        s -= 4
    return font(f_name, s, variation)

def make(g):
    im = base(); d = ImageDraw.Draw(im)
    shot = Image.open(ROOT / g["cover_src"]).convert("RGB")
    sh = 510; sw = round(shot.width * sh / shot.height)
    shot = shot.resize((sw, sh), Image.LANCZOS)
    sx, sy = W - sw - 70, (H - sh) // 2
    d.rounded_rectangle((sx-6, sy-6, sx+sw+6, sy+sh+6), radius=22, outline=GREEN, width=3)
    mask = Image.new("L", (sw, sh), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw, sh), radius=18, fill=255)
    im.paste(shot, (sx, sy), mask)
    L = 70; maxw = sx - L - 50
    d.ellipse((L, 62, L+14, 76), fill=GREEN)
    d.text((L+26, 57), "PLAYPOCKET // FAIR-PLAY REVIEW", font=font("consolab.ttf", 22), fill=WHITE)
    title = g["name"].upper()
    words, lines, cur = title.split(), [], ""
    tf = font("bahnschrift.ttf", 92, "Bold Condensed")
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=tf) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    if len(lines) > 2: tf = fit(d, title, "bahnschrift.ttf", maxw, 92, "Bold Condensed"); lines = [title]
    y = 130
    for ln in lines[:2]:
        d.text((L, y), ln, font=tf, fill=WHITE); y += 96
    d.text((L, y+6), g["genre"], font=font("arial.ttf", 26), fill=MUTED)
    y += 64
    chip_f = font("arialbd.ttf", 24)
    chips = [f"{g['score']}/5 PP SCORE", f"OFFLINE: {g['offline_label'].upper()}", f"ADS: {g['ads_label'].split(' (')[0].upper()}"]
    x = L
    for i, c in enumerate(chips):
        tw = d.textlength(c, font=chip_f)
        if x + tw + 36 > sx - 30: x = L; y += 58
        fill = GREEN if i == 0 else None
        d.rounded_rectangle((x, y, x+tw+36, y+46), radius=23, fill=fill, outline=GREEN, width=2)
        d.text((x+18, y+9), c, font=chip_f, fill=BG if i == 0 else WHITE)
        x += tw + 50
    d.text((L, H-78), "playpockethq.com", font=font("arialbd.ttf", 28), fill=GREEN)
    d.text((L, H-44), "Tested on a real phone · honest minus included", font=font("arial.ttf", 20), fill=MUTED)
    out = ROOT / "media" / "og" / f"{g['slug']}.jpg"; out.parent.mkdir(exist_ok=True)
    im.save(out, quality=88, optimize=True); return out

if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "games.json").read_text(encoding="utf-8"))
    for g in data["games"]: print(make(g))
