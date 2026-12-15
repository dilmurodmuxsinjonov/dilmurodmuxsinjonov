"""Compose museum-grade Leonardo da Vinci Renaissance fine-art PNG plates (Pillow).

Uses the generated chiaroscuro & Codex vellum paintings to produce:
- assets/hero-dark.png & assets/hero-light.png (1600x520)
- assets/bento-focus-dark.png & assets/bento-focus-light.png (1600x310)
- assets/footer-dark.png & assets/footer-light.png (1600x168)
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
ARTIFACT_DIR = Path(r"C:\Users\dilmu\.gemini\antigravity\brain\d1bb4e7e-1b4d-486a-805a-7a4189b9c3b4")

HERO_DARK_SRC = ARTIFACT_DIR / "davinci_hero_dark_1797362202629.jpg"
HERO_LIGHT_SRC = ARTIFACT_DIR / "davinci_hero_light_v2_1797362136738.jpg"
VISTA_SRC = ARTIFACT_DIR / "davinci_vista_1797362140268.jpg"

FONTS_DIR = Path(r"C:\Windows\Fonts")


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONTS_DIR / name
    if not path.exists():
        path = FONTS_DIR / "georgia.ttf"
    return ImageFont.truetype(str(path), size)


def cover_crop(img: Image.Image, target_w: int, target_h: int, anchor_y: float = 0.5) -> Image.Image:
    """Scale and crop image to fill target dimensions cleanly."""
    src_w, src_h = img.size
    scale = max(target_w / src_w, target_h / src_h)
    new_w, new_h = round(src_w * scale), round(src_h * scale)
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - target_w) // 2
    top = int((new_h - target_h) * anchor_y)
    return resized.crop((left, top, left + target_w, top + target_h))


def round_corners(img: Image.Image, radius: int) -> Image.Image:
    """Apply smooth anti-aliased rounded corners via 4x supersampled alpha mask."""
    w, h = img.size
    mask = Image.new("L", (w * 2, h * 2), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=radius * 2, fill=255)
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out


def draw_renaissance_frame(
    canvas: Image.Image,
    outer_color: tuple[int, int, int, int],
    inner_color: tuple[int, int, int, int],
    radius: int = 16,
    inset: int = 12,
) -> None:
    """Draw a delicate museum gold-leaf double frame with corner diamond flourishes."""
    w, h = canvas.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=radius, outline=outer_color, width=2)
    d.rounded_rectangle((inset, inset, w - 1 - inset, h - 1 - inset), radius=max(4, radius - 6), outline=inner_color, width=1)

    # Small gilded corner diamonds
    m = inset
    r = 3
    for cx, cy in ((m + 6, m + 6), (w - 1 - m - 6, m + 6), (m + 6, h - 1 - m - 6), (w - 1 - m - 6, h - 1 - m - 6)):
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=outer_color)

    canvas.alpha_composite(overlay)


def draw_horizontal_scrim(
    w: int, h: int, color: tuple[int, int, int], left_alpha: int, mid_alpha: int, right_alpha: int
) -> Image.Image:
    """Create a smooth horizontal sfumato tonal veil so typography stays effortless to read."""
    strip = Image.new("RGBA", (w, 1), (0, 0, 0, 0))
    px = strip.load()
    mid_x = int(w * 0.56)
    for x in range(w):
        if x <= mid_x:
            t = x / max(1, mid_x)
            a = int(left_alpha + (mid_alpha - left_alpha) * (t ** 1.6))
        else:
            t = (x - mid_x) / max(1, w - 1 - mid_x)
            a = int(mid_alpha + (right_alpha - mid_alpha) * t)
        px[x, 0] = (color[0], color[1], color[2], max(0, min(255, a)))
    return strip.resize((w, h), Image.Resampling.BILINEAR)


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: float = 2.0,
) -> float:
    """Draw uppercase/editorial text with classical letter-spacing."""
    x, y = float(xy[0]), float(xy[1])
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x


def build_hero(theme: str) -> None:
    w, h = 1600, 520
    src_path = HERO_DARK_SRC if theme == "dark" else HERO_LIGHT_SRC
    base = cover_crop(Image.open(src_path).convert("RGB"), w, h, anchor_y=0.52).convert("RGBA")

    if theme == "dark":
        scrim = draw_horizontal_scrim(w, h, (18, 13, 9), left_alpha=175, mid_alpha=95, right_alpha=15)
        base.alpha_composite(scrim)
        outer_gold = (201, 155, 82, 165)
        inner_gold = (201, 155, 82, 72)
        ink_primary = (245, 236, 215, 255)
        ink_gold = (214, 170, 99, 255)
        ink_secondary = (214, 198, 174, 240)
        ink_muted = (176, 156, 128, 225)
        rule_color = (201, 155, 82, 120)
    else:
        scrim = draw_horizontal_scrim(w, h, (245, 237, 224), left_alpha=185, mid_alpha=110, right_alpha=10)
        base.alpha_composite(scrim)
        outer_gold = (154, 110, 40, 165)
        inner_gold = (154, 110, 40, 75)
        ink_primary = (36, 26, 18, 255)
        ink_gold = (142, 86, 40, 255)
        ink_secondary = (78, 60, 44, 245)
        ink_muted = (118, 96, 74, 235)
        rule_color = (154, 110, 40, 125)

    draw = ImageDraw.Draw(base)
    f_eyebrow = load_font("pala.ttf", 18)
    f_name_top = load_font("pala.ttf", 92)
    f_name_bot = load_font("palai.ttf", 84)
    f_quote = load_font("palai.ttf", 26)
    f_meta = load_font("pala.ttf", 17)

    # Eyebrow with ornamental gilded dash
    draw.line((68, 86, 108, 86), fill=ink_gold, width=2)
    draw_tracked_text(draw, (124, 75), "CODEX MUHSINJONOV  ·  TASHKENT  ·  41.29° N", f_eyebrow, ink_gold, tracking=2.6)

    # Display Name (Classical Italian Renaissance Serif)
    draw.text((64, 118), "Dilmurod", font=f_name_top, fill=ink_primary)
    draw.text((66, 212), "Muhsinjonov", font=f_name_bot, fill=ink_gold)

    # Poetic Sfumato Tagline
    draw.text(
        (68, 336),
        "Where classical craft meets intelligent systems, automation & 3D worlds.",
        font=f_quote,
        fill=ink_secondary,
    )

    # Fine Classical Rule & Bottom Colophon
    draw.line((68, 404, 830, 404), fill=rule_color, width=1)
    draw_tracked_text(draw, (68, 424), "TASHKENT, UZBEKISTAN", f_meta, ink_muted, tracking=2.2)
    draw_tracked_text(draw, (425, 424), "TIU  ·  INFORMATION SYSTEMS", f_meta, ink_muted, tracking=2.2)

    base = round_corners(base, radius=16)
    draw_renaissance_frame(base, outer_gold, inner_gold, radius=16, inset=12)
    base.save(ASSETS_DIR / f"hero-{theme}.png", optimize=True)


def build_bento_focus(theme: str) -> None:
    w, h = 1600, 310
    vista = cover_crop(Image.open(VISTA_SRC).convert("RGB"), w, h, anchor_y=0.45)
    vista = vista.filter(ImageFilter.GaussianBlur(radius=1.5))

    if theme == "dark":
        vista = ImageEnhance.Brightness(vista).enhance(0.28)
        vista = ImageEnhance.Contrast(vista).enhance(1.05)
        canvas = vista.convert("RGBA")
        veil = Image.new("RGBA", (w, h), (20, 15, 11, 185))
        canvas.alpha_composite(veil)
        outer_gold = (201, 155, 82, 150)
        inner_gold = (201, 155, 82, 58)
        hairline = (201, 155, 82, 72)
        ink_primary = (244, 235, 218, 255)
        ink_gold = (214, 170, 99, 255)
        ink_body = (208, 194, 172, 240)
        ink_muted = (164, 146, 122, 225)
    else:
        vista = ImageEnhance.Brightness(vista).enhance(1.22)
        vista = ImageEnhance.Color(vista).enhance(0.45)
        canvas = vista.convert("RGBA")
        veil = Image.new("RGBA", (w, h), (246, 239, 226, 222))
        canvas.alpha_composite(veil)
        outer_gold = (154, 110, 40, 155)
        inner_gold = (154, 110, 40, 62)
        hairline = (154, 110, 40, 82)
        ink_primary = (36, 26, 18, 255)
        ink_gold = (142, 86, 40, 255)
        ink_body = (76, 58, 42, 245)
        ink_muted = (116, 94, 72, 235)

    draw = ImageDraw.Draw(canvas)
    f_hdr = load_font("pala.ttf", 17)
    f_hdr_it = load_font("palai.ttf", 20)
    f_col_num = load_font("pala.ttf", 16)
    f_col_title = load_font("pala.ttf", 30)
    f_col_body = load_font("georgia.ttf", 18)
    f_col_tags = load_font("palai.ttf", 17)

    # Top frieze
    draw.line((46, 42, 78, 42), fill=ink_gold, width=2)
    draw_tracked_text(draw, (92, 32), "I.  STUDIUM & DISCIPLINE", f_hdr, ink_gold, tracking=2.6)
    right_txt = "Ars et Scientia  ·  Craft with Proportion"
    rw = draw.textlength(right_txt, font=f_hdr_it)
    draw.text((w - 48 - rw, 30), right_txt, font=f_hdr_it, fill=ink_muted)
    draw.line((28, 72, w - 28, 72), fill=hairline, width=1)

    # 3 Columns
    cols = [
        (
            "I  ·  INTELLIGENCE",
            "Applied AI & ML",
            "Offline legal RAG agents, Uzbek NLP",
            "sentiment pipelines & ML security.",
            "RAG  ·  XGBoost  ·  NLP  ·  Local Agents",
        ),
        (
            "II  ·  ARCHITECTURE",
            "Resilient Systems",
            "Double-entry commerce ledgers, async",
            "FastAPI backends & enduring web apps.",
            "Next.js  ·  FastAPI  ·  PostgreSQL  ·  Express",
        ),
        (
            "III  ·  ATELIER",
            "3D & Creative Craft",
            "Procedural Godot voxel realms, Three.js",
            "visuals & FFmpeg alpha video pipelines.",
            "Godot  ·  Three.js  ·  FFmpeg  ·  PowerShell",
        ),
    ]

    col_w = (w - 80) // 3
    for idx, (eyebrow, title, l1, l2, tags) in enumerate(cols):
        bx = 48 + idx * col_w
        if idx > 0:
            draw.line((bx - 22, 92, bx - 22, h - 32), fill=hairline, width=1)
        draw_tracked_text(draw, (bx, 96), eyebrow, f_col_num, ink_gold, tracking=2.0)
        draw.text((bx, 124), title, font=f_col_title, fill=ink_primary)
        draw.text((bx, 170), l1, font=f_col_body, fill=ink_body)
        draw.text((bx, 198), l2, font=f_col_body, fill=ink_body)
        draw.text((bx, 242), tags, font=f_col_tags, fill=ink_muted)

    canvas = round_corners(canvas, radius=16)
    draw_renaissance_frame(canvas, outer_gold, inner_gold, radius=16, inset=10)
    canvas.save(ASSETS_DIR / f"bento-focus-{theme}.png", optimize=True)


def build_footer(theme: str) -> None:
    w, h = 1600, 168
    vista = cover_crop(Image.open(VISTA_SRC).convert("RGB"), w, h, anchor_y=0.58).convert("RGBA")

    if theme == "dark":
        scrim = Image.new("RGBA", (w, h), (18, 13, 9, 152))
        vista.alpha_composite(scrim)
        outer_gold = (201, 155, 82, 170)
        inner_gold = (201, 155, 82, 75)
        ink_primary = (246, 238, 222, 255)
        ink_gold = (224, 182, 112, 255)
    else:
        vista = ImageEnhance.Brightness(vista).enhance(1.18).convert("RGBA")
        scrim = Image.new("RGBA", (w, h), (246, 239, 226, 178))
        vista.alpha_composite(scrim)
        outer_gold = (154, 110, 40, 170)
        inner_gold = (154, 110, 40, 75)
        ink_primary = (36, 26, 18, 255)
        ink_gold = (122, 74, 34, 255)

    draw = ImageDraw.Draw(vista)
    f_quote = load_font("palai.ttf", 28)
    f_loc = load_font("pala.ttf", 17)

    # Ornamental diamond + Da Vinci-inspired motto
    cx, cy = 58, h // 2
    draw.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=ink_gold)
    draw.text(
        (80, h // 2 - 18),
        "“Simplicity is the ultimate sophistication — engineered with patience and proportion.”",
        font=f_quote,
        fill=ink_primary,
    )

    loc = "TASHKENT, UZBEKISTAN  ·  41.2995° N"
    # Estimate tracked width
    lw = sum(draw.textlength(c, font=f_loc) + 2.0 for c in loc)
    draw_tracked_text(draw, (int(w - 52 - lw), h // 2 - 10), loc, f_loc, ink_gold, tracking=2.0)

    vista = round_corners(vista, radius=16)
    draw_renaissance_frame(vista, outer_gold, inner_gold, radius=16, inset=10)
    vista.save(ASSETS_DIR / f"footer-{theme}.png", optimize=True)


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        build_hero(theme)
        build_bento_focus(theme)
        build_footer(theme)
    print("Composed 6 Da Vinci Renaissance fine-art PNG plates (dark & light).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
