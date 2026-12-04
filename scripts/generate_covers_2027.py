from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC_LOGO = Path(r"C:\Users\PICHAU\.gemini\antigravity\brain\e9c87a7e-4107-4fbd-a3c6-d183e99bc88a\.user_uploaded\media_1796388345101_f38cb1aa.png")
OUT_DIR = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\capas_2027")
OUT_DIR.mkdir(parents=True, exist_ok=True)
BG_WALL = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\teaser_2027_v2\assets\classroom_wall_burgundy.jpg")

FONT_SERIF_BOLD = r"C:\Windows\Fonts\georgiab.ttf"
FONT_SERIF = r"C:\Windows\Fonts\georgia.ttf"

def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

def make_circular_blurred_logo(size=760, blur_radius=24):
    """Takes the uploaded circular logo, blurs ONLY the interior artwork cleanly while keeping the crisp burgundy rim."""
    raw = Image.open(SRC_LOGO).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    # Create clean circular mask slightly inside the rim so the blur doesn't bleed outside
    blurred_inner = raw.filter(ImageFilter.GaussianBlur(radius=blur_radius))

    # Build crisp outer cream circle + blurred interior + crisp burgundy ring
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask_in = Image.new("L", (size, size), 0)
    d_m = ImageDraw.Draw(mask_in)
    pad = int(size * 0.012)
    d_m.ellipse([pad, pad, size - pad, size - pad], fill=255)

    # Solid cream base inside circle so edge blur stays warm cream (#FFF4EC)
    cream_base = Image.new("RGBA", (size, size), (255, 244, 236, 255))
    out.paste(cream_base, (0, 0), mask_in)
    out.paste(blurred_inner, (0, 0), mask_in)

    # Crisp official burgundy ring (#651424)
    d_out = ImageDraw.Draw(out)
    ring_w = max(6, int(size * 0.011))
    d_out.ellipse([pad, pad, size - pad, size - pad], outline=(101, 20, 36, 255), width=ring_w)
    return out

def draw_glow_text(canvas, text, center_xy, font, core_color, glow_color, glow_radii=(10, 26, 52)):
    w, h = canvas.size
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = int(center_xy[0] - tw / 2 - bbox[0])
    ty = int(center_xy[1] - th / 2 - bbox[1])

    for r in glow_radii:
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dg = ImageDraw.Draw(g)
        dg.text((tx, ty), text, font=font, fill=glow_color)
        g = g.filter(ImageFilter.GaussianBlur(radius=r))
        canvas.alpha_composite(g)

    dc = ImageDraw.Draw(canvas)
    dc.text((tx, ty), text, font=font, fill=core_color)

def build_square_cover():
    """1080x1080 — Capa quadrada / Foto de perfil com a logo circular enviada desfocada + 01.01.2027 nítido no centro."""
    S = 1080
    # Version A: Cream circular badge over deep burgundy gradient background (ready for Instagram Feed / Cover)
    canvas = Image.new("RGBA", (S, S), (101, 20, 36, 255))
    # Subtle warm radial spotlight
    yy, xx = np.mgrid[0:S, 0:S]
    dist = np.sqrt(((xx - S/2)/(S*0.58))**2 + ((yy - S/2)/(S*0.58))**2)
    dist = np.clip(dist, 0, 1)
    bg_arr = np.zeros((S, S, 4), dtype=np.uint8)
    bg_arr[..., 0] = (101 * (1 - 0.62*dist) + 35 * (0.62*dist)).astype(np.uint8)
    bg_arr[..., 1] = (20 * (1 - 0.62*dist) + 4 * (0.62*dist)).astype(np.uint8)
    bg_arr[..., 2] = (36 * (1 - 0.62*dist) + 10 * (0.62*dist)).astype(np.uint8)
    bg_arr[..., 3] = 255
    canvas = Image.fromarray(bg_arr, mode="RGBA")

    # Orange neon halo behind the circular logo
    halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dh = ImageDraw.Draw(halo)
    circ_s = 820
    c0 = (S - circ_s) // 2
    dh.ellipse([c0 - 8, c0 - 8, c0 + circ_s + 8, c0 + circ_s + 8], outline=(255, 88, 37, 255), width=14)
    canvas.alpha_composite(halo.filter(ImageFilter.GaussianBlur(radius=34)))
    canvas.alpha_composite(halo.filter(ImageFilter.GaussianBlur(radius=12)))

    # Blurred circular official logo
    logo_blur = make_circular_blurred_logo(size=circ_s, blur_radius=26)
    canvas.alpha_composite(logo_blur, (c0, c0))

    # Crisp solid pill plaque right across the center with 01.01.2027 in glowing orange/cream!
    pill_w, pill_h = 680, 174
    px0 = (S - pill_w) // 2
    py0 = (S - pill_h) // 2 + 12
    # Pill shadow
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dsh = ImageDraw.Draw(sh)
    dsh.rounded_rectangle([px0, py0 + 14, px0 + pill_w, py0 + pill_h + 14], radius=34, fill=(38, 6, 14, 155))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=22)))

    # Solid deep burgundy plaque + vibrant orange border
    dp = ImageDraw.Draw(canvas)
    dp.rounded_rectangle([px0, py0, px0 + pill_w, py0 + pill_h], radius=32, fill=(101, 20, 36, 255), outline=(255, 88, 37, 255), width=6)

    font_date = load_font(FONT_SERIF_BOLD, 98)
    draw_glow_text(
        canvas, "01.01.2027", (S // 2, py0 + pill_h // 2),
        font_date,
        core_color=(255, 244, 236, 255),
        glow_color=(255, 88, 37, 210),
        glow_radii=(8, 20, 36)
    )

    out_path = OUT_DIR / "capa_quadrada_01_01_2027_1080x1080.png"
    canvas.convert("RGB").save(out_path, quality=95)
    print("Saved:", out_path)

def build_reels_cover():
    """1080x1920 — Capa vertical 9:16 para Reels com a logo circular desfocada + neon laranja + 01.01.2027 nítido na área segura 1:1."""
    W, H = 1080, 1920
    if BG_WALL.exists():
        bg = Image.open(BG_WALL).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    else:
        bg = Image.new("RGBA", (W, H), (101, 20, 36, 255))

    # Cinematic dark burgundy vignette
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - W/2)/(W*0.68))**2 + ((yy - H*0.44)/(H*0.52))**2)
    dist = np.clip(dist, 0, 1)
    vig = np.zeros((H, W, 4), dtype=np.uint8)
    vig[..., 0] = 28
    vig[..., 1] = 3
    vig[..., 2] = 9
    vig[..., 3] = (dist ** 1.45 * 195).astype(np.uint8)
    bg.alpha_composite(Image.fromarray(vig, mode="RGBA"))

    # Soft warm paper dust motes
    rng = np.random.default_rng(2027)
    dust_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dust_layer)
    for _ in range(70):
        x, y = int(rng.uniform(40, W - 40)), int(rng.uniform(60, H - 180))
        r = int(rng.uniform(2, 6))
        col = (255, 244, 236, int(rng.uniform(70, 180))) if rng.random() > 0.35 else (255, 88, 37, int(rng.uniform(80, 175)))
        dd.ellipse([x - r, y - r, x + r, y + r], fill=col)
    bg.alpha_composite(dust_layer.filter(ImageFilter.GaussianBlur(radius=1.2)))

    # Centered blurred circular logo inside 1:1 feed safe zone (y = 770)
    circ_s = 680
    cx = W // 2
    cy = 780
    c0x, c0y = cx - circ_s // 2, cy - circ_s // 2

    # Orange neon halo
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(halo)
    dh.ellipse([c0x - 6, c0y - 6, c0x + circ_s + 6, c0y + circ_s + 6], outline=(255, 88, 37, 255), width=12)
    bg.alpha_composite(halo.filter(ImageFilter.GaussianBlur(radius=42)))
    bg.alpha_composite(halo.filter(ImageFilter.GaussianBlur(radius=14)))
    bg.alpha_composite(halo)

    logo_blur = make_circular_blurred_logo(size=circ_s, blur_radius=24)
    bg.alpha_composite(logo_blur, (c0x, c0y))

    # Crisp 100% solid calendar plaque right below center (still inside Instagram 1:1 grid safe area 420..1500!)
    card_w, card_h = 740, 236
    kx0 = (W - card_w) // 2
    ky0 = 1135

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dsh = ImageDraw.Draw(sh)
    dsh.rounded_rectangle([kx0, ky0 + 18, kx0 + card_w, ky0 + card_h + 18], radius=36, fill=(14, 1, 5, 210))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=28)))

    # Neon card glow
    cg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dcg = ImageDraw.Draw(cg)
    dcg.rounded_rectangle([kx0, ky0, kx0 + card_w, ky0 + card_h], radius=34, outline=(255, 88, 37, 240), width=10)
    bg.alpha_composite(cg.filter(ImageFilter.GaussianBlur(radius=24)))

    # Solid opaque calendar card body + solid vibrant orange top header + 4 rings
    dc = ImageDraw.Draw(bg)
    dc.rounded_rectangle([kx0, ky0, kx0 + card_w, ky0 + card_h], radius=32, fill=(43, 6, 16, 255), outline=(255, 88, 37, 255), width=5)
    # Top header bar clipped to rounded top corners
    hdr_h = 56
    hdr_mask = Image.new("L", (W, H), 0)
    dhm = ImageDraw.Draw(hdr_mask)
    dhm.rounded_rectangle([kx0 + 3, ky0 + 3, kx0 + card_w - 3, ky0 + card_h - 3], radius=29, fill=255)
    dhm.rectangle([kx0, ky0 + hdr_h, kx0 + card_w, ky0 + card_h], fill=0)
    hdr_fill = Image.new("RGBA", (W, H), (255, 88, 37, 255))
    bg.paste(hdr_fill, (0, 0), hdr_mask)
    dc.line([kx0 + 5, ky0 + hdr_h, kx0 + card_w - 5, ky0 + hdr_h], fill=(255, 196, 163, 255), width=4)

    # 4 metallic peach-cream binder rings
    for i in range(4):
        rx = kx0 + 145 + i * 150
        dc.rounded_rectangle([rx - 14, ky0 - 16, rx + 14, ky0 + 38], radius=12, fill=(255, 220, 196, 255), outline=(101, 20, 36, 255), width=4)

    # Razor-sharp glowing neon 01.01.2027
    font_date = load_font(FONT_SERIF_BOLD, 108)
    draw_glow_text(
        bg, "01.01.2027", (W // 2, ky0 + hdr_h + (card_h - hdr_h) // 2),
        font_date,
        core_color=(255, 244, 236, 255),
        glow_color=(255, 88, 37, 230),
        glow_radii=(10, 24, 48)
    )

    out_path = OUT_DIR / "capa_reels_01_01_2027_1080x1920.png"
    bg.convert("RGB").save(out_path, quality=95)
    print("Saved:", out_path)

def build_avatar_cover():
    """1080x1080 — Foto de perfil circular (100% cheia, exatamente no recorte da logo enviada, com blur + 01.01.2027)."""
    S = 1080
    logo_blur = make_circular_blurred_logo(size=S, blur_radius=30)
    # Place on clean cream background so Instagram circular crop has zero dark corners
    canvas = Image.new("RGBA", (S, S), (255, 244, 236, 255))
    canvas.alpha_composite(logo_blur, (0, 0))

    pill_w, pill_h = 740, 190
    px0 = (S - pill_w) // 2
    py0 = (S - pill_h) // 2 + 18
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([px0, py0 + 14, px0 + pill_w, py0 + pill_h + 14], radius=36, fill=(101, 20, 36, 120))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=22)))

    ImageDraw.Draw(canvas).rounded_rectangle([px0, py0, px0 + pill_w, py0 + pill_h], radius=34, fill=(101, 20, 36, 255), outline=(255, 88, 37, 255), width=7)
    font_date = load_font(FONT_SERIF_BOLD, 108)
    draw_glow_text(
        canvas, "01.01.2027", (S // 2, py0 + pill_h // 2),
        font_date,
        core_color=(255, 244, 236, 255),
        glow_color=(255, 88, 37, 190),
        glow_radii=(8, 18)
    )
    out_path = OUT_DIR / "capa_perfil_avatar_01_01_2027_1080x1080.png"
    canvas.convert("RGB").save(out_path, quality=95)
    print("Saved:", out_path)

if __name__ == "__main__":
    build_square_cover()
    build_reels_cover()
    build_avatar_cover()
