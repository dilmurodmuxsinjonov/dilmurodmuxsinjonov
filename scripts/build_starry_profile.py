"""Starry Night Classical Fine-Art GitHub Profile Generator (Pillow + stdlib).

Generates a 100% cohesive Van Gogh 'The Starry Night' museum-gallery profile
for both Dark (Prussian Midnight & Crescent Gold) and Light (Provence Linen &
Ultramarine Ink) modes using fresh `starry-*` filenames (immune to GitHub Camo cache).
"""

from __future__ import annotations

import html
import json
import os
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
STARRY_SRC = Path(
    r"C:\Users\dilmu\.gemini\antigravity\brain\d1bb4e7e-1b4d-486a-805a-7a4189b9c3b4\.user_uploaded\media_1797362687211_f7a89d2d.jpg"
)
FONTS_DIR = Path(r"C:\Windows\Fonts")
FONT_SERIF_SVG = "'Palatino Linotype', 'Book Antiqua', Palatino, Georgia, 'Times New Roman', serif"


@dataclass(frozen=True)
class OpusItem:
    slug: str
    repo: str
    roman: str
    category: str
    title: str
    line1: str
    line2: str
    tags: tuple[str, ...]
    crop_box: tuple[float, float, float, float]  # (x0, y0, x1, y1) normalized crop in Starry Night


OPUS_ITEMS: tuple[OpusItem, ...] = (
    OpusItem(
        slug="starry-opus-01",
        repo="KONSTITUTSIYA-AI-",
        roman="OPUS I",
        category="LEGAL AI AGENT",
        title="Konstitutsiya AI",
        line1="100% offline legal AI agent grounded in the 2026",
        line2="official Constitution of Uzbekistan with exact citations.",
        tags=("Python", "Offline RAG", "Legal AI"),
        crop_box=(0.24, 0.05, 0.72, 0.56),
    ),
    OpusItem(
        slug="starry-opus-02",
        repo="NetWatch",
        roman="OPUS II",
        category="ML CYBERSECURITY",
        title="NetWatch Shield",
        line1="Real-time phishing URL detector using 4 ML models,",
        line2="FastAPI inference & bilingual UZ/EN Chrome Extension.",
        tags=("Python", "XGBoost", "FastAPI", "MV3"),
        crop_box=(0.54, 0.02, 1.00, 0.50),
    ),
    OpusItem(
        slug="starry-opus-03",
        repo="GuestPulse",
        roman="OPUS III",
        category="UZBEK NLP ANALYTICS",
        title="GuestPulse AI",
        line1="Uzbek customer review sentiment & business-aspect",
        line2="analytics engine with interactive executive dashboard.",
        tags=("Python", "NLP", "TF-IDF", "FastAPI"),
        crop_box=(0.18, 0.28, 0.68, 0.78),
    ),
    OpusItem(
        slug="starry-opus-04",
        repo="ditroidshop",
        roman="OPUS IV",
        category="FULL-STACK COMMERCE",
        title="DitroidShop",
        line1="Multi-game direct top-up platform with double-entry",
        line2="ledger, transactional outbox & Click/Payme integration.",
        tags=("Next.js", "TypeScript", "Three.js", "Express"),
        crop_box=(0.42, 0.48, 0.96, 0.98),
    ),
    OpusItem(
        slug="starry-opus-05",
        repo="antigravity-dynamic-skills",
        roman="OPUS V",
        category="AI DEV TOOLING",
        title="Antigravity Skills",
        line1="Local AI skill library engineered for on-demand lookup",
        line2="and automated PowerShell synchronization workflows.",
        tags=("PowerShell", "JavaScript", "AI Tooling"),
        crop_box=(0.00, 0.04, 0.52, 0.55),
    ),
    OpusItem(
        slug="starry-opus-06",
        repo="my-game",
        roman="OPUS VI",
        category="3D VOXEL ENGINE",
        title="Voxel Lord: Feudal Realm",
        line1="Procedural 3D voxel sandbox and colony simulation",
        line2="prototype exploring emergent world architecture.",
        tags=("Godot", "GDScript", "Python", "3D"),
        crop_box=(0.30, 0.44, 0.84, 0.96),
    ),
)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONTS_DIR / name
    if not path.exists():
        path = FONTS_DIR / "georgia.ttf"
    return ImageFont.truetype(str(path), size)


def fetch_repo_stats(username: str, token: str) -> dict[str, int]:
    if not token:
        return {}
    url = f"https://api.github.com/users/{username}/repos?per_page=100&type=owner"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"starry-profile-builder/{username}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
        return {
            r["name"]: int(r.get("stargazers_count", 0))
            for r in repos
            if isinstance(r, dict) and r.get("name")
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return {}


def cover_crop(img: Image.Image, target_w: int, target_h: int, anchor_y: float = 0.5) -> Image.Image:
    src_w, src_h = img.size
    scale = max(target_w / src_w, target_h / src_h)
    nw, nh = round(src_w * scale), round(src_h * scale)
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    top = int((nh - target_h) * anchor_y)
    return resized.crop((left, top, left + target_w, top + target_h))


def region_crop(img: Image.Image, box: tuple[float, float, float, float], w: int, h: int) -> Image.Image:
    sw, sh = img.size
    cropped = img.crop((int(box[0] * sw), int(box[1] * sh), int(box[2] * sw), int(box[3] * sh)))
    return cover_crop(cropped, w, h, anchor_y=0.5)


def round_corners(img: Image.Image, radius: int) -> Image.Image:
    w, h = img.size
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=radius * 2, fill=255)
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out


def draw_museum_frame(
    canvas: Image.Image,
    outer: tuple[int, int, int, int],
    inner: tuple[int, int, int, int],
    radius: int = 16,
    inset: int = 11,
) -> None:
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=radius, outline=outer, width=2)
    d.rounded_rectangle((inset, inset, w - 1 - inset, h - 1 - inset), radius=max(4, radius - 6), outline=inner, width=1)
    r = 4
    for cx, cy in (
        (inset + 7, inset + 7),
        (w - 1 - inset - 7, inset + 7),
        (inset + 7, h - 1 - inset - 7),
        (w - 1 - inset - 7, h - 1 - inset - 7),
    ):
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=outer)
    canvas.alpha_composite(ov)


def horizontal_scrim(
    w: int, h: int, rgb: tuple[int, int, int], left_a: int, mid_a: int, right_a: int, mid_ratio: float = 0.56
) -> Image.Image:
    strip = Image.new("RGBA", (w, 1), (0, 0, 0, 0))
    px = strip.load()
    mid_x = int(w * mid_ratio)
    for x in range(w):
        if x <= mid_x:
            t = x / max(1, mid_x)
            a = int(left_a + (mid_a - left_a) * (t ** 1.45))
        else:
            t = (x - mid_x) / max(1, w - 1 - mid_x)
            a = int(mid_a + (right_a - mid_a) * t)
        px[x, 0] = (rgb[0], rgb[1], rgb[2], max(0, min(255, a)))
    return strip.resize((w, h), Image.Resampling.BILINEAR)


def draw_tracked(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: float = 2.2,
) -> float:
    x, y = float(xy[0]), float(xy[1])
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x


def draw_starlight_emblem(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color: tuple[int, int, int, int]) -> None:
    """Classical 4-point Van Gogh starlight flare."""
    ir = max(2, r // 4)
    pts = [
        (cx, cy - r),
        (cx + ir, cy - ir),
        (cx + r, cy),
        (cx + ir, cy + ir),
        (cx, cy + r),
        (cx - ir, cy + ir),
        (cx - r, cy),
        (cx - ir, cy - ir),
    ]
    draw.polygon(pts, fill=color)


def build_hero(painting: Image.Image, theme: str) -> None:
    w, h = 1600, 520
    base = cover_crop(painting, w, h, anchor_y=0.35).convert("RGBA")

    if theme == "dark":
        # Smooth midnight-ultramarine oil veil on left so painting shines vividly on right
        base.alpha_composite(horizontal_scrim(w, h, (9, 19, 40), 228, 152, 24, mid_ratio=0.58))
        outer = (244, 200, 82, 185)
        inner = (244, 200, 82, 72)
        ink_main = (250, 244, 225, 255)
        ink_gold = (246, 201, 69, 255)
        ink_sub = (218, 228, 242, 245)
        ink_muted = (176, 198, 224, 235)
        rule = (244, 200, 82, 130)
    else:
        base = ImageEnhance.Brightness(base.convert("RGB")).enhance(1.12).convert("RGBA")
        base.alpha_composite(horizontal_scrim(w, h, (248, 244, 232), 238, 175, 28, mid_ratio=0.58))
        outer = (184, 126, 24, 185)
        inner = (26, 56, 108, 72)
        ink_main = (15, 32, 68, 255)
        ink_gold = (178, 114, 16, 255)
        ink_sub = (40, 62, 102, 245)
        ink_muted = (72, 92, 128, 235)
        rule = (184, 126, 24, 130)

    draw = ImageDraw.Draw(base)
    f_eyebrow = load_font("pala.ttf", 18)
    f_name1 = load_font("pala.ttf", 92)
    f_name2 = load_font("palai.ttf", 84)
    f_sub = load_font("palai.ttf", 26)
    f_meta = load_font("pala.ttf", 17)

    draw_starlight_emblem(draw, 80, 84, 9, ink_gold)
    draw_tracked(draw, (104, 73), "NOCTURNE ATELIER  ·  TASHKENT  ·  41.29° N", f_eyebrow, ink_gold, tracking=2.6)

    draw.text((68, 116), "Dilmurod", font=f_name1, fill=ink_main)
    draw.text((70, 210), "Muhsinjonov", font=f_name2, fill=ink_gold)
    draw.text(
        (72, 336),
        "Classical craft & bold engineering — AI agents, full-stack systems & 3D worlds.",
        font=f_sub,
        fill=ink_sub,
    )

    draw.line((72, 404, 860, 404), fill=rule, width=1)
    draw_tracked(draw, (72, 424), "TASHKENT, UZBEKISTAN", f_meta, ink_muted, tracking=2.2)
    draw_tracked(draw, (430, 424), "TIU  ·  INFORMATION SYSTEMS", f_meta, ink_muted, tracking=2.2)

    base = round_corners(base, 16)
    draw_museum_frame(base, outer, inner, radius=16, inset=11)
    base.save(ASSETS_DIR / f"starry-hero-{theme}.png", optimize=True)


def build_focus(painting: Image.Image, theme: str) -> None:
    w, h = 1600, 304
    base = cover_crop(painting, w, h, anchor_y=0.22).filter(ImageFilter.GaussianBlur(radius=1.2))

    if theme == "dark":
        base = ImageEnhance.Brightness(base).enhance(0.42).convert("RGBA")
        base.alpha_composite(Image.new("RGBA", (w, h), (10, 21, 44, 185)))
        outer = (244, 200, 82, 165)
        inner = (244, 200, 82, 62)
        hair = (130, 174, 224, 76)
        ink_main = (250, 244, 225, 255)
        ink_gold = (246, 201, 69, 255)
        ink_body = (212, 224, 240, 242)
        ink_muted = (156, 182, 216, 232)
    else:
        base = ImageEnhance.Brightness(base).enhance(1.18)
        base = ImageEnhance.Color(base).enhance(0.42).convert("RGBA")
        base.alpha_composite(Image.new("RGBA", (w, h), (248, 244, 232, 222)))
        outer = (184, 126, 24, 165)
        inner = (26, 56, 108, 62)
        hair = (42, 76, 128, 76)
        ink_main = (15, 32, 68, 255)
        ink_gold = (178, 114, 16, 255)
        ink_body = (42, 62, 98, 245)
        ink_muted = (78, 100, 134, 235)

    draw = ImageDraw.Draw(base)
    f_hdr = load_font("pala.ttf", 17)
    f_it = load_font("palai.ttf", 20)
    f_col_num = load_font("pala.ttf", 16)
    f_col_title = load_font("pala.ttf", 30)
    f_body = load_font("georgia.ttf", 18)
    f_tags = load_font("palai.ttf", 17)

    draw_starlight_emblem(draw, 58, 42, 8, ink_gold)
    draw_tracked(draw, (80, 32), "I.  STUDIUM & DISCIPLINE", f_hdr, ink_gold, tracking=2.6)
    rt = "Ars et Scientia  ·  Craft with Soul"
    draw.text((w - 48 - draw.textlength(rt, font=f_it), 29), rt, font=f_it, fill=ink_muted)
    draw.line((28, 70, w - 28, 70), fill=hair, width=1)

    cols = [
        ("I  ·  INTELLIGENCE", "Applied AI & ML", "Offline legal RAG agents, Uzbek NLP", "sentiment pipelines & ML security.", "RAG  ·  XGBoost  ·  NLP  ·  Local Agents"),
        ("II  ·  ARCHITECTURE", "Resilient Systems", "Double-entry commerce ledgers, async", "FastAPI backends & enduring web apps.", "Next.js  ·  FastAPI  ·  PostgreSQL  ·  Express"),
        ("III  ·  ATELIER", "3D & Creative Craft", "Procedural Godot voxel realms, Three.js", "visuals & FFmpeg alpha video pipelines.", "Godot  ·  Three.js  ·  FFmpeg  ·  PowerShell"),
    ]
    cw = (w - 80) // 3
    for i, (ey, ti, l1, l2, tg) in enumerate(cols):
        bx = 48 + i * cw
        if i > 0:
            draw.line((bx - 22, 88, bx - 22, h - 30), fill=hair, width=1)
        draw_tracked(draw, (bx, 94), ey, f_col_num, ink_gold, tracking=2.0)
        draw.text((bx, 122), ti, font=f_col_title, fill=ink_main)
        draw.text((bx, 168), l1, font=f_body, fill=ink_body)
        draw.text((bx, 196), l2, font=f_body, fill=ink_body)
        draw.text((bx, 238), tg, font=f_tags, fill=ink_muted)

    base = round_corners(base, 16)
    draw_museum_frame(base, outer, inner, radius=16, inset=10)
    base.save(ASSETS_DIR / f"starry-focus-{theme}.png", optimize=True)


def build_opus_card(painting: Image.Image, opus: OpusItem, stars: int, theme: str) -> None:
    w, h = 800, 310
    base = region_crop(painting, opus.crop_box, w, h).filter(ImageFilter.GaussianBlur(radius=0.8))

    if theme == "dark":
        base = ImageEnhance.Brightness(base).enhance(0.46).convert("RGBA")
        # Stronger deep Prussian veil on left, letting impasto brushstrokes glow gently on right
        base.alpha_composite(horizontal_scrim(w, h, (10, 21, 44), 222, 196, 138, mid_ratio=0.62))
        outer = (244, 200, 82, 165)
        inner = (244, 200, 82, 60)
        hair = (130, 174, 224, 82)
        ink_main = (250, 244, 225, 255)
        ink_gold = (246, 201, 69, 255)
        ink_body = (216, 228, 242, 245)
        ink_muted = (164, 188, 220, 235)
        pill_bg = (14, 29, 58, 215)
        pill_bd = (244, 200, 82, 105)
    else:
        base = ImageEnhance.Brightness(base).enhance(1.18)
        base = ImageEnhance.Color(base).enhance(0.42).convert("RGBA")
        base.alpha_composite(horizontal_scrim(w, h, (248, 244, 232), 232, 214, 162, mid_ratio=0.62))
        outer = (184, 126, 24, 165)
        inner = (26, 56, 108, 60)
        hair = (42, 76, 128, 82)
        ink_main = (15, 32, 68, 255)
        ink_gold = (178, 114, 16, 255)
        ink_body = (42, 62, 98, 245)
        ink_muted = (78, 100, 134, 235)
        pill_bg = (252, 248, 238, 225)
        pill_bd = (184, 126, 24, 115)

    draw = ImageDraw.Draw(base)
    f_roman = load_font("palab.ttf", 16)
    f_cat = load_font("pala.ttf", 15)
    f_title = load_font("palab.ttf", 38)
    f_body = load_font("georgia.ttf", 19)
    f_tag = load_font("palai.ttf", 16)
    f_badge = load_font("palab.ttf", 15)

    # Header row
    x_end = draw_tracked(draw, (40, 36), opus.roman, f_roman, ink_gold, tracking=2.2)
    draw_tracked(draw, (int(x_end + 14), 37), f"·  {opus.category}", f_cat, ink_muted, tracking=1.6)

    # Top-right starlight seal
    seal = f"✦ {stars}" if stars > 0 else "✦ CODEX"
    sw = int(draw.textlength(seal, font=f_badge)) + 30
    draw.rounded_rectangle((w - 38 - sw, 28, w - 38, 60), radius=8, fill=pill_bg, outline=pill_bd, width=1)
    draw.text((w - 38 - sw + 15, 35), seal, font=f_badge, fill=ink_gold)

    # Title & Description
    draw.text((40, 82), opus.title, font=f_title, fill=ink_main)
    draw.text((40, 140), opus.line1, font=f_body, fill=ink_body)
    draw.text((40, 170), opus.line2, font=f_body, fill=ink_body)

    # Divider
    draw.line((40, 218, w - 40, 218), fill=hair, width=1)

    # Craft Tags
    tx = 40
    for tag in opus.tags[:4]:
        tw = int(draw.textlength(tag, font=f_tag)) + 28
        draw.rounded_rectangle((tx, 238, tx + tw, 272), radius=7, fill=pill_bg, outline=pill_bd, width=1)
        draw.text((tx + 14, 245), tag, font=f_tag, fill=ink_body)
        tx += tw + 10

    exp = "Explore ↗"
    draw.text((w - 40 - draw.textlength(exp, font=f_tag), 245), exp, font=f_tag, fill=ink_gold)

    base = round_corners(base, 16)
    draw_museum_frame(base, outer, inner, radius=16, inset=10)
    base.save(ASSETS_DIR / f"{opus.slug}-{theme}.png", optimize=True)


def build_stack(painting: Image.Image, theme: str) -> None:
    w, h = 1600, 296
    base = cover_crop(painting, w, h, anchor_y=0.62).filter(ImageFilter.GaussianBlur(radius=1.4))

    if theme == "dark":
        base = ImageEnhance.Brightness(base).enhance(0.36).convert("RGBA")
        base.alpha_composite(Image.new("RGBA", (w, h), (10, 21, 44, 196)))
        outer = (244, 200, 82, 165)
        inner = (244, 200, 82, 60)
        hair = (130, 174, 224, 76)
        ink_main = (250, 244, 225, 255)
        ink_gold = (246, 201, 69, 255)
        ink_sec = (206, 220, 238, 240)
        pill_bg = (14, 29, 58, 215)
        pill_bd = (130, 174, 224, 90)
        pill_pri = (244, 200, 82, 155)
    else:
        base = ImageEnhance.Brightness(base).enhance(1.18)
        base = ImageEnhance.Color(base).enhance(0.38).convert("RGBA")
        base.alpha_composite(Image.new("RGBA", (w, h), (248, 244, 232, 228)))
        outer = (184, 126, 24, 165)
        inner = (26, 56, 108, 60)
        hair = (42, 76, 128, 76)
        ink_main = (15, 32, 68, 255)
        ink_gold = (178, 114, 16, 255)
        ink_sec = (46, 68, 106, 240)
        pill_bg = (252, 248, 238, 225)
        pill_bd = (148, 164, 192, 125)
        pill_pri = (184, 126, 24, 165)

    draw = ImageDraw.Draw(base)
    f_hdr = load_font("palab.ttf", 16)
    f_item = load_font("pala.ttf", 17)
    f_pri = load_font("palab.ttf", 17)

    cols = [
        ("LANGUAGES", [("Python", True), ("TypeScript", True), ("JavaScript", False), ("SQL", False), ("PowerShell", False), ("GDScript", False)]),
        ("INTELLIGENCE", [("RAG Agents", True), ("Scikit-Learn", False), ("XGBoost", False), ("Uzbek NLP", False), ("Jupyter", False)]),
        ("ARCHITECTURE", [("Next.js", True), ("FastAPI", True), ("React", False), ("Node.js", False), ("Express", False), ("PostgreSQL", True)]),
        ("ATELIER & 3D", [("Three.js", True), ("Godot", False), ("FFmpeg", False), ("Docker", False), ("GitHub Actions", False)]),
    ]

    col_w = 380
    for c_idx, (title, items) in enumerate(cols):
        bx = 44 + c_idx * col_w
        if c_idx > 0:
            draw.line((bx - 20, 32, bx - 20, h - 32), fill=hair, width=1)
        draw_starlight_emblem(draw, bx + 6, 48, 6, ink_gold)
        draw_tracked(draw, (bx + 20, 39), title, f_hdr, ink_gold, tracking=2.2)

        cx, cy = bx, 82
        max_x = bx + col_w - 36
        for label, is_pri in items:
            font = f_pri if is_pri else f_item
            prefix = "✦ " if is_pri else ""
            text = prefix + label
            pw = int(draw.textlength(text, font=font)) + 28
            if cx + pw > max_x:
                cx = bx
                cy += 48
            draw.rounded_rectangle(
                (cx, cy, cx + pw, cy + 36),
                radius=8,
                fill=pill_bg,
                outline=pill_pri if is_pri else pill_bd,
                width=1,
            )
            draw.text((cx + 14, cy + 8), text, font=font, fill=ink_main if is_pri else ink_sec)
            cx += pw + 10

    base = round_corners(base, 16)
    draw_museum_frame(base, outer, inner, radius=16, inset=10)
    base.save(ASSETS_DIR / f"starry-stack-{theme}.png", optimize=True)


def build_footer(painting: Image.Image, theme: str) -> None:
    w, h = 1600, 172
    base = cover_crop(painting, w, h, anchor_y=0.78).convert("RGBA")

    if theme == "dark":
        base.alpha_composite(Image.new("RGBA", (w, h), (9, 19, 40, 165)))
        outer = (244, 200, 82, 185)
        inner = (244, 200, 82, 75)
        ink_main = (250, 244, 225, 255)
        ink_gold = (246, 201, 69, 255)
    else:
        base = ImageEnhance.Brightness(base.convert("RGB")).enhance(1.15).convert("RGBA")
        base.alpha_composite(Image.new("RGBA", (w, h), (248, 244, 232, 185)))
        outer = (184, 126, 24, 185)
        inner = (26, 56, 108, 75)
        ink_main = (15, 32, 68, 255)
        ink_gold = (178, 114, 16, 255)

    draw = ImageDraw.Draw(base)
    f_quote = load_font("palai.ttf", 29)
    f_loc = load_font("pala.ttf", 17)

    draw_starlight_emblem(draw, 62, h // 2, 9, ink_gold)
    draw.text(
        (86, h // 2 - 18),
        "“I dream my painting, and then I paint my dream.”",
        font=f_quote,
        fill=ink_main,
    )
    loc = "TASHKENT, UZBEKISTAN  ·  41.2995° N"
    lw = sum(draw.textlength(c, font=f_loc) + 2.0 for c in loc)
    draw_tracked(draw, (int(w - 52 - lw), h // 2 - 10), loc, f_loc, ink_gold, tracking=2.0)

    base = round_corners(base, 16)
    draw_museum_frame(base, outer, inner, radius=16, inset=10)
    base.save(ASSETS_DIR / f"starry-footer-{theme}.png", optimize=True)


def write_svg(path: Path, svg: str) -> None:
    path.write_text(svg, encoding="utf-8", newline="\n")
    ET.parse(path)


def build_svgs(theme: str) -> None:
    if theme == "dark":
        bg1, bg2 = "#0B162C", "#13264A"
        border, inner = "#F6C945", "#F6C945"
        hair = "#6CA4DC"
        text_p, text_m, gold = "#FAF4E1", "#9EB8DA", "#F6C945"
    else:
        bg1, bg2 = "#F8F4E8", "#EFE8D6"
        border, inner = "#B87E18", "#1E3F78"
        hair = "#3B629E"
        text_p, text_m, gold = "#0F2044", "#4E658C", "#B27210"

    navs = [
        ("starry-nav-github", "GITHUB", 162),
        ("starry-nav-telegram", "TELEGRAM", 176),
        ("starry-nav-linkedin", "LINKEDIN", 172),
        ("starry-nav-web", "ELEMENTPAINT", 204),
    ]
    for slug, label, width in navs:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="38" viewBox="0 0 {width} 38" role="img" aria-label="{html.escape(label)}">
  <defs>
    <linearGradient id="nb" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="{width-1.5}" height="36.5" rx="8" fill="url(#nb)" stroke="{border}" stroke-opacity="0.58"/>
  <rect x="4" y="4" width="{width-8}" height="30" rx="5" fill="none" stroke="{inner}" stroke-opacity="0.22"/>
  <polygon points="19,14 20.5,17.5 24,19 20.5,20.5 19,24 17.5,20.5 14,19 17.5,17.5" fill="{gold}"/>
  <text x="{width/2 + 6:.1f}" y="23.5" text-anchor="middle" font-family="{FONT_SERIF_SVG}" font-size="12" font-weight="600" letter-spacing="2.2" fill="{text_p}">{html.escape(label)}</text>
</svg>
"""
        write_svg(ASSETS_DIR / f"{slug}-{theme}.svg", svg)

    headers = [
        ("starry-hdr-work", "II", "OPERA SELECTA", "Six Featured Works &amp; Experiments"),
        ("starry-hdr-telemetry", "III", "ANNALS &amp; TELEMETRY", "Twelve-Month Ledger &#8212; Synced Daily"),
        ("starry-hdr-stack", "IV", "INSTRUMENTS &amp; CRAFT", "Atelier Production Toolchain"),
    ]
    for slug, roman, title, sub in headers:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="56" viewBox="0 0 1200 56" role="img" aria-label="{roman} {title}">
  <line x1="20" y1="28" x2="1180" y2="28" stroke="{hair}" stroke-opacity="0.40" stroke-width="1"/>
  <line x1="20" y1="31" x2="1180" y2="31" stroke="{gold}" stroke-opacity="0.18" stroke-width="1"/>
  <rect x="330" y="6" width="540" height="44" rx="8" fill="{bg1}"/>
  <polygon points="358,22 360,26 364,28 360,30 358,34 356,30 352,28 356,26" fill="{gold}"/>
  <polygon points="842,22 844,26 848,28 844,30 842,34 840,30 836,28 840,26" fill="{gold}"/>
  <text x="600" y="25" text-anchor="middle" font-family="{FONT_SERIF_SVG}" font-size="13.5" font-weight="700" letter-spacing="3.2" fill="{gold}">{roman}  &#183;  {title}</text>
  <text x="600" y="43" text-anchor="middle" font-family="{FONT_SERIF_SVG}" font-size="12" font-style="italic" letter-spacing="0.8" fill="{text_m}">{sub}</text>
</svg>
"""
        write_svg(ASSETS_DIR / f"{slug}-{theme}.svg", svg)


def main() -> int:
    username = os.environ.get("GITHUB_USERNAME", "dilmurodmuxsinjonov").strip()
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    stats = fetch_repo_stats(username, token)

    painting = Image.open(STARRY_SRC).convert("RGB")
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    for theme in ("dark", "light"):
        build_hero(painting, theme)
        build_focus(painting, theme)
        for opus in OPUS_ITEMS:
            build_opus_card(painting, opus, stats.get(opus.repo, 0), theme)
        build_stack(painting, theme)
        build_footer(painting, theme)
        build_svgs(theme)

    print("Built complete Starry Night classical gallery profile (dark & light).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
