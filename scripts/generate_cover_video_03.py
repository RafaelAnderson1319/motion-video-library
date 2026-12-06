from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\video_03_fechamento_grade")
ASSETS = OUT_DIR / "assets"
FONT_SERIF_BOLD = r"C:\Windows\Fonts\georgiab.ttf"
FONT_SANS_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"

def load_font(p, sz):
    try: return ImageFont.truetype(p, sz)
    except Exception: return ImageFont.load_default()

def build_cover_v3():
    """1080x1920 Reels Cover in Deep Burgundy #651424 — closes the Vinho - Laranja - Vinho grid symmetry!"""
    W, H = 1080, 1920
    bg = Image.open(ASSETS / "classroom_wall_burgundy.jpg").convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)

    # Rich dark vignette
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.clip(np.sqrt(((xx - W/2)/(W*0.68))**2 + ((yy - H*0.45)/(H*0.50))**2), 0, 1)
    vig = np.zeros((H, W, 4), dtype=np.uint8)
    vig[..., :3] = (24, 2, 8)
    vig[..., 3] = (dist ** 1.45 * 200).astype(np.uint8)
    bg.alpha_composite(Image.fromarray(vig, mode="RGBA"))

    # Glowing sealed 3D box smoothly radial-masked in the center (1:1 feed safe area: y=420..1500)
    box_s = 760
    box = Image.open(ASSETS / "sealed_atelier_box_3d.jpg").convert("RGBA").resize((box_s, box_s), Image.Resampling.LANCZOS)
    by, bx = np.mgrid[0:box_s, 0:box_s]
    br = np.sqrt(((bx - box_s/2)/(box_s*0.47))**2 + ((by - box_s/2)/(box_s*0.47))**2)
    alpha = np.clip((1.0 - (br - 0.62) / 0.38), 0, 1) ** 1.6 * 255
    box_arr = np.array(box)
    box_arr[..., 3] = alpha.astype(np.uint8)
    box_masked = Image.fromarray(box_arr, mode="RGBA")
    bg.alpha_composite(box_masked, ((W - box_s)//2, 585))

    # Subtle paper dust motes
    rng = np.random.default_rng(202703)
    dl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dl)
    for _ in range(65):
        x, y = int(rng.uniform(40, W-40)), int(rng.uniform(80, H-160))
        r = int(rng.uniform(2, 5))
        c = (255, 244, 236, int(rng.uniform(80, 180))) if rng.random() > 0.35 else (255, 88, 37, int(rng.uniform(90, 185)))
        dd.ellipse([x-r, y-r, x+r, y+r], fill=c)
    bg.alpha_composite(dl.filter(ImageFilter.GaussianBlur(radius=1.0)))

    d = ImageDraw.Draw(bg)

    # Top DROP 01 pill inside 1:1 safe zone (y = 485)
    f_pill = load_font(FONT_SANS_BOLD, 38)
    p_txt = "DROP 01 • 2027"
    pb = d.textbbox((0, 0), p_txt, font=f_pill)
    pw, ph = (pb[2]-pb[0]) + 76, (pb[3]-pb[1]) + 34
    px0, py0 = (W - pw)//2, 470
    d.rounded_rectangle([px0, py0, px0+pw, py0+ph], radius=999, fill=(255, 88, 37, 255), outline=(255, 196, 163, 255), width=4)
    d.text(((W - (pb[2]-pb[0]))//2 - pb[0], py0 + (ph - (pb[3]-pb[1]))//2 - pb[1]), p_txt, font=f_pill, fill=(255, 244, 236, 255))

    # Crisp Cream Serif Title: "Por que 01.01.2027?" right under DROP 01
    f_title = load_font(FONT_SERIF_BOLD, 74)
    t_txt = "Por que 01.01.2027?"
    tb = d.textbbox((0, 0), t_txt, font=f_title)
    tw = tb[2] - tb[0]
    tx, ty = (W - tw)//2 - tb[0], 575 - tb[1]
    # soft glow
    tg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(tg).text((tx, ty), t_txt, font=f_title, fill=(255, 88, 37, 210))
    bg.alpha_composite(tg.filter(ImageFilter.GaussianBlur(radius=18)))
    ImageDraw.Draw(bg).text((tx, ty), t_txt, font=f_title, fill=(255, 244, 236, 255))

    # Bottom matching grid caption bar (matches Post 1 & Post 2):  as [portas] se abrem (aligned on shared baseline!)
    f_cap = load_font(FONT_SERIF_BOLD, 64)
    parts = [("as", False), ("portas", True), ("se", False), ("abrem", False)]
    d = ImageDraw.Draw(bg)
    gap = 22
    ref_bb = d.textbbox((0, 0), "Aportasb", font=f_cap)
    ref_h = ref_bb[3] - ref_bb[1]
    items = []
    tot_w = 0
    for txt, hl in parts:
        bb = d.textbbox((0, 0), txt, font=f_cap)
        w = (bb[2] - bb[0]) + (38 if hl else 0)
        items.append((txt, hl, bb, w))
        tot_w += w
    tot_w += gap * (len(items) - 1)
    cx = (W - tot_w) // 2
    cy = 1355
    for txt, hl, bb, w in items:
        if hl:
            d.rounded_rectangle([cx, cy + ref_bb[1] - 12, cx + w, cy + ref_bb[3] + 14], radius=22, fill=(255, 88, 37, 255))
            d.text((cx + 19 - bb[0], cy), txt, font=f_cap, fill=(255, 244, 236, 255))
        else:
            d.text((cx - bb[0], cy), txt, font=f_cap, fill=(255, 244, 236, 255))
        cx += w + gap

    out = OUT_DIR / "capa_video_03_1080x1920.png"
    bg.convert("RGB").save(out, quality=95)
    print("Saved cover:", out)

if __name__ == "__main__":
    build_cover_v3()
