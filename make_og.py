"""Per-game Open Graph images (1200x630) for link previews, Discover, Pinterest, Flipboard,
plus media/og/home.jpg (newest three games), homepage thumbnails in media/thumb/ and missing video posters.
Run locally after adding a game or a video: py -3 make_og.py  (needs Pillow; not part of build_site.py)."""
import json
import subprocess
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

def phone(im, shot, x, y, w):
    """Draw a phone with the capture on its screen, top left corner at x, y. Same frame as .phone on the site."""
    h, bz, k = w * 2, max(5, round(w * .032)), 3
    f = Image.new("RGBA", ((w + 4) * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(f); r = round(w * .155) * k
    for top, tall in ((.26, .08), (.37, .08)): d.rectangle((0, h*k*top, 3*k, h*k*(top+tall)), fill=(74, 86, 80, 255))
    d.rectangle(((w+1)*k, h*k*.28, (w+4)*k, h*k*.40), fill=(74, 86, 80, 255))
    d.rounded_rectangle((2*k, 0, (w+2)*k-1, h*k-1), radius=r, fill=(118, 132, 125, 255))
    d.rounded_rectangle((2*k+k*3//2, k*3//2, (w+2)*k-1-k*3//2, h*k-1-k*3//2), radius=r-k, fill=(8, 11, 9, 255))
    f = f.resize((w + 4, h), Image.LANCZOS); im.paste(f, (x - 2, y), f)
    s = shot.resize((w - 2*bz, h - 2*bz), Image.LANCZOS); m = Image.new("L", (s.width*k, s.height*k), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width-1, m.height-1), radius=r - bz*k, fill=255); im.paste(s, (x+bz, y+bz), m.resize(s.size, Image.LANCZOS))
    iw, ih, iy = round(w*.27), round(h*.024), y + bz + round(h*.016)
    ImageDraw.Draw(im).rounded_rectangle((x+(w-iw)//2, iy, x+(w+iw)//2, iy+ih), radius=ih//2, fill=(0, 0, 0))


def make(g):
    im = base(); d = ImageDraw.Draw(im)
    shot = Image.open(ROOT / g["cover_src"]).convert("RGB")
    sw, sh = 266, 532; sx, sy = W - sw - 80, (H - sh) // 2
    phone(im, shot, sx, sy, sw)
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
    chips = [f"{g['score']}/5 PP SCORE", f"OFFLINE: {g['offline_label'].upper()}", f"ADS: {g['ads_label'].split(' (')[0].split(' · ')[0].upper()}"]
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

def make_thumb(g):
    im = Image.open(ROOT / g["cover_src"]).convert("RGB")
    im = im.resize((240, round(im.height * 240 / im.width)), Image.LANCZOS)
    out = ROOT / "media" / "thumb" / f"{g['slug']}.webp"; out.parent.mkdir(exist_ok=True)
    im.save(out, quality=78, method=6); return out

def make_home(site, games):
    """Share image for the homepage: headline plus the three highest scores, same as the hero."""
    from build_site import top_games, newest_first
    im = base(); d = ImageDraw.Draw(im)
    L, sh = 70, 400
    d.ellipse((L, 52, L+14, 66), fill=GREEN)
    d.text((L+26, 47), "PLAYPOCKET // HQ", font=font("consolab.ttf", 22), fill=WHITE)
    tf = font("bahnschrift.ttf", 80, "Bold Condensed")
    words, lines, cur = site["hero_title"].upper().split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=tf) <= 400: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); y = 116
    for ln in lines: d.text((L, y), ln, font=tf, fill=WHITE); y += 78
    yr = f"[ {site['hero_year']} ]"; tw = d.textlength(yr, font=tf)
    d.rounded_rectangle((L, y+12, L+tw+28, y+94), radius=10, fill=GREEN); d.text((L+14, y+8), yr, font=tf, fill=BG)
    d.text((L, H-72), "playpockethq.com", font=font("arialbd.ttf", 28), fill=GREEN)
    x = W - 70
    for g in reversed(top_games(newest_first(games))):
        shot = Image.open(ROOT / g["cover_src"]).convert("RGB"); sw = 206; sh = 412; x -= sw
        phone(im, shot, x, 84, sw)
        d.text((x + sw/2, 90+sh+18), f"{g['score']}/5", font=font("arialbd.ttf", 26), fill=GREEN, anchor="ma")
        x -= 22
    out = ROOT / "media" / "og" / "home.jpg"
    im.save(out, quality=88, optimize=True); return out

def make_poster(v):
    """Poster for a clip in "videos": the frame at 1 second (needs ffmpeg). Existing posters are kept."""
    out = ROOT / "media" / "reels" / "posters" / f"{v['file']}.jpg"
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", str(ROOT / "media" / "reels" / f"{v['file']}.mp4"),
                        "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", str(out)], check=True)
    return out

if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "games.json").read_text(encoding="utf-8"))
    for g in data["games"]:
        if not (ROOT / "media" / "og" / f"{g['slug']}.jpg").exists(): print(make(g))  # delete the file to redraw it
        print(make_thumb(g))
    for v in data["videos"]: print(make_poster(v))
    print(make_home(data["site"], data["games"]))
