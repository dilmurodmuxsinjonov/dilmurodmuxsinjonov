"""Animated Starry Night Classical Fine-Art SVG Generator (Pillow + stdlib).

Embeds real Van Gogh 'The Starry Night' impasto oil-painting crops as lightweight
base64 JPEGs inside self-contained 60 FPS animated SVGs (100% GitHub-native,
zero external network calls, Dark & Light adaptive, `starry-v2-*` filenames).
"""

from __future__ import annotations

import base64
import html
import io
import json
import os
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageEnhance, ImageFilter

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
STARRY_SRC = Path(
    r"C:\Users\dilmu\.gemini\antigravity\brain\d1bb4e7e-1b4d-486a-805a-7a4189b9c3b4\.user_uploaded\media_1797362687211_f7a89d2d.jpg"
)

FONT_SERIF = "'Palatino Linotype', 'Book Antiqua', Palatino, Georgia, 'Times New Roman', serif"
FONT_BODY = "Georgia, 'Palatino Linotype', 'Times New Roman', serif"


@dataclass(frozen=True)
class Theme:
    name: str
    bg1: str
    bg2: str
    scrim_rgb: str
    border: str
    inner_border: str
    hairline: str
    text_primary: str
    text_secondary: str
    text_muted: str
    gold: str
    cerulean: str
    pill_bg: str
    pill_border: str
    pill_pri_border: str


THEMES: dict[str, Theme] = {
    "dark": Theme(
        name="dark",
        bg1="#0A152B",
        bg2="#122446",
        scrim_rgb="#091328",
        border="#F6C945",
        inner_border="#F6C945",
        hairline="#7FB8E8",
        text_primary="#FAF4E1",
        text_secondary="#D2E0F0",
        text_muted="#95B2D8",
        gold="#F6C945",
        cerulean="#7CC0F5",
        pill_bg="#0D1D3B",
        pill_border="#4B74A8",
        pill_pri_border="#F6C945",
    ),
    "light": Theme(
        name="light",
        bg1="#F8F4E8",
        bg2="#EFE7D4",
        scrim_rgb="#F8F4E8",
        border="#B87E18",
        inner_border="#1D427D",
        hairline="#355D96",
        text_primary="#0F2044",
        text_secondary="#2F4A75",
        text_muted="#566F96",
        gold="#B57512",
        cerulean="#1D4E89",
        pill_bg="#FBF7EC",
        pill_border="#B7C4D8",
        pill_pri_border="#B57512",
    ),
}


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
    crop_box: tuple[float, float, float, float]
    emblem: str


OPUS_ITEMS: tuple[OpusItem, ...] = (
    OpusItem(
        slug="starry-v2-opus-01",
        repo="KONSTITUTSIYA-AI-",
        roman="OPUS I",
        category="LEGAL AI AGENT",
        title="Konstitutsiya AI",
        line1="100% offline legal AI agent grounded in the 2026",
        line2="official Constitution of Uzbekistan with exact citations.",
        tags=("Python", "Offline RAG", "Legal AI"),
        crop_box=(0.24, 0.05, 0.72, 0.56),
        emblem="vitruvian",
    ),
    OpusItem(
        slug="starry-v2-opus-02",
        repo="NetWatch",
        roman="OPUS II",
        category="ML CYBERSECURITY",
        title="NetWatch Shield",
        line1="Real-time phishing URL detector using 4 ML models,",
        line2="FastAPI inference & bilingual UZ/EN Chrome Extension.",
        tags=("Python", "XGBoost", "FastAPI", "MV3"),
        crop_box=(0.54, 0.02, 1.00, 0.50),
        emblem="astrolabe",
    ),
    OpusItem(
        slug="starry-v2-opus-03",
        repo="GuestPulse",
        roman="OPUS III",
        category="UZBEK NLP ANALYTICS",
        title="GuestPulse AI",
        line1="Uzbek customer review sentiment & business-aspect",
        line2="analytics engine with interactive executive dashboard.",
        tags=("Python", "NLP", "TF-IDF", "FastAPI"),
        crop_box=(0.18, 0.28, 0.68, 0.78),
        emblem="spiral",
    ),
    OpusItem(
        slug="starry-v2-opus-04",
        repo="ditroidshop",
        roman="OPUS IV",
        category="FULL-STACK COMMERCE",
        title="DitroidShop",
        line1="Multi-game direct top-up platform with double-entry",
        line2="ledger, transactional outbox & Click/Payme integration.",
        tags=("Next.js", "TypeScript", "Three.js", "Express"),
        crop_box=(0.42, 0.48, 0.96, 0.98),
        emblem="arch",
    ),
    OpusItem(
        slug="starry-v2-opus-05",
        repo="antigravity-dynamic-skills",
        roman="OPUS V",
        category="AI DEV TOOLING",
        title="Antigravity Skills",
        line1="Local AI skill library engineered for on-demand lookup",
        line2="and automated PowerShell synchronization workflows.",
        tags=("PowerShell", "JavaScript", "AI Tooling"),
        crop_box=(0.00, 0.04, 0.52, 0.55),
        emblem="compass",
    ),
    OpusItem(
        slug="starry-v2-opus-06",
        repo="my-game",
        roman="OPUS VI",
        category="3D VOXEL ENGINE",
        title="Voxel Lord: Feudal Realm",
        line1="Procedural 3D voxel sandbox and colony simulation",
        line2="prototype exploring emergent world architecture.",
        tags=("Godot", "GDScript", "Python", "3D"),
        crop_box=(0.30, 0.44, 0.84, 0.96),
        emblem="polyhedron",
    ),
)


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def fetch_repo_stats(username: str, token: str) -> dict[str, int]:
    if not token:
        return {}
    url = f"https://api.github.com/users/{username}/repos?per_page=100&type=owner"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"starry-v2-animated/{username}",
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
    sw, sh = img.size
    scale = max(target_w / sw, target_h / sh)
    nw, nh = round(sw * scale), round(sh * scale)
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    top = int((nh - target_h) * anchor_y)
    return resized.crop((left, top, left + target_w, top + target_h))


def region_crop(img: Image.Image, box: tuple[float, float, float, float], w: int, h: int) -> Image.Image:
    sw, sh = img.size
    cropped = img.crop((int(box[0] * sw), int(box[1] * sh), int(box[2] * sw), int(box[3] * sh)))
    return cover_crop(cropped, w, h, anchor_y=0.5)


def img_to_data_uri(img: Image.Image, quality: int = 80) -> str:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def _star4(cx: float, cy: float, r: float, fill: str, cls: str = "") -> str:
    ir = r * 0.28
    pts = (
        f"{cx:.1f},{cy-r:.1f} {cx+ir:.1f},{cy-ir:.1f} {cx+r:.1f},{cy:.1f} {cx+ir:.1f},{cy+ir:.1f} "
        f"{cx:.1f},{cy+r:.1f} {cx-ir:.1f},{cy+ir:.1f} {cx-r:.1f},{cy:.1f} {cx-ir:.1f},{cy-ir:.1f}"
    )
    c_attr = f' class="{cls}"' if cls else ""
    return f'<polygon{c_attr} points="{pts}" fill="{fill}"/>'


def _museum_frame_svg(w: int, h: int, theme: Theme, inset: int = 8) -> str:
    m = inset + 5
    corners = "\n  ".join(
        _star4(cx, cy, 4.2, theme.border)
        for cx, cy in ((m, m), (w - m, m), (m, h - m), (w - m, h - m))
    )
    return f"""  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12" fill="none" stroke="{theme.border}" stroke-opacity="0.68" stroke-width="1.5"/>
  <rect x="{inset}" y="{inset}" width="{w-inset*2}" height="{h-inset*2}" rx="7" fill="none" stroke="{theme.inner_border}" stroke-opacity="0.24" stroke-width="1"/>
  {corners}"""


def render_hero_svg(painting: Image.Image, theme: Theme) -> str:
    w, h = 1200, 390
    bg_img = cover_crop(painting, w, h, anchor_y=0.35)
    if theme.name == "light":
        bg_img = ImageEnhance.Brightness(bg_img).enhance(1.12)
    uri = img_to_data_uri(bg_img, quality=82)

    scrim_l = "0.90" if theme.name == "dark" else "0.94"
    scrim_m = "0.58" if theme.name == "dark" else "0.68"
    scrim_r = "0.08" if theme.name == "dark" else "0.10"
    frame = _museum_frame_svg(w, h, theme, inset=9)

    shimmer_mid = "#FFF2B8" if theme.name == "dark" else "#D99A26"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="ht hd">
  <title id="ht">Dilmurod Muhsinjonov — Nocturne Atelier</title>
  <desc id="hd">Animated Van Gogh Starry Night classical gallery hero with living starlight halos and swirling sky currents.</desc>
  <defs>
    <clipPath id="hc"><rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12"/></clipPath>
    <linearGradient id="hScrim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.scrim_rgb}" stop-opacity="{scrim_l}"/>
      <stop offset="56%" stop-color="{theme.scrim_rgb}" stop-opacity="{scrim_m}"/>
      <stop offset="100%" stop-color="{theme.scrim_rgb}" stop-opacity="{scrim_r}"/>
    </linearGradient>
    <radialGradient id="moonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFF5C0" stop-opacity="0.65"/>
      <stop offset="55%" stop-color="#F6C945" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#F6C945" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="starGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFF7D6" stop-opacity="0.75"/>
      <stop offset="50%" stop-color="#F6C945" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#7CC0F5" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="goldShimmer" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.gold}"/>
      <stop offset="45%" stop-color="{shimmer_mid}"/>
      <stop offset="100%" stop-color="{theme.gold}"/>
    </linearGradient>
  </defs>

  <style>
    @keyframes twinkle1 {{ 0%, 100% {{ opacity: 0.95; transform: scale(1); }} 50% {{ opacity: 0.35; transform: scale(0.75); }} }}
    @keyframes twinkle2 {{ 0%, 100% {{ opacity: 0.4; transform: scale(0.8); }} 50% {{ opacity: 1; transform: scale(1.15); }} }}
    @keyframes breathe {{ 0%, 100% {{ opacity: 0.45; transform: scale(0.92); }} 50% {{ opacity: 0.9; transform: scale(1.12); }} }}
    @keyframes windFlow {{ from {{ stroke-dashoffset: 360; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes windFlowSlow {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: 280; }} }}
    @keyframes drift {{ 0%, 100% {{ transform: translate(0px, 0px); opacity: 0.35; }} 50% {{ transform: translate(8px, -10px); opacity: 0.95; }} }}
    .tw1 {{ animation: twinkle1 3.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .tw2 {{ animation: twinkle2 4.3s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .halo {{ animation: breathe 5.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .wind1 {{ stroke-dasharray: 46 314; animation: windFlow 7.5s linear infinite; }}
    .wind2 {{ stroke-dasharray: 34 246; animation: windFlowSlow 9.5s linear infinite; }}
    .mote {{ animation: drift 6.5s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#hc)">
    <!-- Real Van Gogh Starry Night Oil Painting -->
    <image href="{uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>

    <!-- Living Animated Celestial Layer OVER the Painting -->
    <!-- Swirling Starry Night Wind Currents -->
    <path class="wind1" d="M 410 142 C 530 72, 650 86, 738 150 C 815 206, 920 198, 1030 132"
          fill="none" stroke="#FFF2B8" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.58"/>
    <path class="wind2" d="M 475 210 C 590 145, 705 162, 795 215 C 885 268, 1005 224, 1135 152"
          fill="none" stroke="{theme.cerulean}" stroke-width="1.8" stroke-linecap="round" stroke-opacity="0.55"/>
    <path class="wind1" d="M 600 94 C 710 40, 840 54, 965 110"
          fill="none" stroke="{theme.gold}" stroke-width="1.6" stroke-linecap="round" stroke-opacity="0.52"/>

    <!-- Breathing Crescent Moon Halo (Upper Right) -->
    <g transform="translate(1060, 68)">
      <circle class="halo" cx="0" cy="0" r="96" fill="url(#moonGlow)"/>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="38s" repeatCount="indefinite"/>
        <circle cx="0" cy="0" r="66" fill="none" stroke="#FFF2B8" stroke-opacity="0.34" stroke-width="1.1" stroke-dasharray="10 12 3 12"/>
      </g>
    </g>

    <!-- Pulsing Starlight Halos over Key Van Gogh Stars -->
    <g transform="translate(838, 86)">
      <circle class="halo" cx="0" cy="0" r="38" fill="url(#starGlow)"/>
      {_star4(0, 0, 8.5, "#FFF7D6", "tw1")}
    </g>
    <g transform="translate(718, 212)">
      <circle class="halo" cx="0" cy="0" r="44" fill="url(#starGlow)"/>
      {_star4(0, 0, 9.5, "#FFF7D6", "tw2")}
    </g>
    <g transform="translate(954, 168)">
      <circle class="halo" cx="0" cy="0" r="32" fill="url(#starGlow)"/>
      {_star4(0, 0, 7.0, "#FFF2B8", "tw1")}
    </g>
    <g transform="translate(612, 118)">
      {_star4(0, 0, 6.5, "#FFF7D6", "tw2")}
    </g>

    <!-- Drifting Golden Stardust Motes -->
    <circle class="mote" cx="765" cy="135" r="2.2" fill="#FFF7D6"/>
    <circle class="mote" cx="892" cy="120" r="1.8" fill="{theme.gold}"/>
    <circle class="mote" cx="1012" cy="215" r="2.0" fill="#FFF2B8"/>
    <circle class="mote" cx="655" cy="260" r="1.7" fill="{theme.cerulean}"/>

    <!-- Smooth Painterly Readability Scrim on Left -->
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#hScrim)"/>

    <!-- Classical Museum Typography -->
    {_star4(60, 62, 6.5, theme.gold, "tw1")}
    <text x="78" y="66.5" font-family="{FONT_SERIF}" font-size="13" font-weight="600" letter-spacing="2.8" fill="{theme.gold}">NOCTURNE ATELIER  &#183;  TASHKENT  &#183;  41.29&#176; N</text>

    <text x="52" y="154" font-family="{FONT_SERIF}" font-size="70" font-weight="400" letter-spacing="-0.6" fill="{theme.text_primary}">Dilmurod</text>
    <text x="54" y="226" font-family="{FONT_SERIF}" font-size="64" font-style="italic" font-weight="400" fill="url(#goldShimmer)">Muhsinjonov</text>

    <text x="56" y="274" font-family="{FONT_SERIF}" font-size="19.5" font-style="italic" fill="{theme.text_secondary}">Classical craft &amp; bold engineering &#8212; AI agents, full-stack systems &amp; 3D worlds.</text>

    <line x1="56" y1="306" x2="646" y2="306" stroke="{theme.border}" stroke-opacity="0.48" stroke-width="1"/>
    <text x="56" y="334" font-family="{FONT_SERIF}" font-size="12.5" letter-spacing="2.2" fill="{theme.text_muted}">TASHKENT, UZBEKISTAN</text>
    <text x="322" y="334" font-family="{FONT_SERIF}" font-size="12.5" letter-spacing="2.2" fill="{theme.text_muted}">TIU  &#183;  INFORMATION SYSTEMS</text>
  </g>

{frame}
</svg>
"""


def render_focus_svg(painting: Image.Image, theme: Theme) -> str:
    w, h = 1200, 232
    bg = cover_crop(painting, w, h, anchor_y=0.22).filter(ImageFilter.GaussianBlur(radius=1.0))
    if theme.name == "dark":
        bg = ImageEnhance.Brightness(bg).enhance(0.45)
        veil_op = "0.74"
    else:
        bg = ImageEnhance.Color(ImageEnhance.Brightness(bg).enhance(1.18)).enhance(0.42)
        veil_op = "0.86"
    uri = img_to_data_uri(bg, quality=76)
    frame = _museum_frame_svg(w, h, theme, inset=8)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="I. Studium and Discipline">
  <defs>
    <clipPath id="fc"><rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12"/></clipPath>
  </defs>
  <style>
    @keyframes pulseA {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes barWave {{ 0%, 100% {{ transform: scaleY(1); }} 50% {{ transform: scaleY(0.45); }} }}
    .pa {{ animation: pulseA 2.6s ease-in-out infinite; }}
    .pb {{ animation: pulseA 2.6s ease-in-out 0.9s infinite; }}
    .bw1 {{ animation: barWave 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom; }}
    .bw2 {{ animation: barWave 2.4s ease-in-out 0.5s infinite; transform-box: fill-box; transform-origin: bottom; }}
    .bw3 {{ animation: barWave 2.4s ease-in-out 1.0s infinite; transform-box: fill-box; transform-origin: bottom; }}
  </style>

  <g clip-path="url(#fc)">
    <image href="{uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="{theme.scrim_rgb}" fill-opacity="{veil_op}"/>

    <!-- Top Frieze -->
    {_star4(44, 33, 5.5, theme.gold, "pa")}
    <text x="60" y="37" font-family="{FONT_SERIF}" font-size="12.5" font-weight="600" letter-spacing="2.4" fill="{theme.gold}">I.  STUDIUM &amp; DISCIPLINE</text>
    <text x="1164" y="37" text-anchor="end" font-family="{FONT_SERIF}" font-size="14.5" font-style="italic" fill="{theme.text_muted}">Ars et Scientia  &#183;  Craft with Soul</text>
    <line x1="22" y1="54" x2="1178" y2="54" stroke="{theme.hairline}" stroke-opacity="0.28"/>

    <!-- Column Dividers -->
    <line x1="406" y1="68" x2="406" y2="210" stroke="{theme.hairline}" stroke-opacity="0.26"/>
    <line x1="802" y1="68" x2="802" y2="210" stroke="{theme.hairline}" stroke-opacity="0.26"/>

    <!-- Col 1: AI & ML -->
    <g transform="translate(36, 72)">
      <text x="0" y="14" font-family="{FONT_SERIF}" font-size="11.5" font-weight="600" letter-spacing="2" fill="{theme.gold}">I  &#183;  INTELLIGENCE</text>
      <text x="0" y="46" font-family="{FONT_SERIF}" font-size="23" font-weight="600" fill="{theme.text_primary}">Applied AI &amp; ML</text>
      <text x="0" y="74" font-family="{FONT_BODY}" font-size="13.5" fill="{theme.text_secondary}">Offline legal RAG agents, Uzbek NLP</text>
      <text x="0" y="94" font-family="{FONT_BODY}" font-size="13.5" fill="{theme.text_secondary}">sentiment pipelines &amp; ML security.</text>
      <text x="0" y="126" font-family="{FONT_SERIF}" font-size="12.5" font-style="italic" fill="{theme.text_muted}">RAG  &#183;  XGBoost  &#183;  NLP  &#183;  Local Agents</text>
      <!-- Living Constellation -->
      <g transform="translate(284, 6)" stroke="{theme.gold}" stroke-opacity="0.55" stroke-width="1.1">
        <line x1="6" y1="12" x2="32" y2="24"/>
        <line x1="6" y1="36" x2="32" y2="24"/>
        <line x1="32" y1="24" x2="56" y2="12"/>
        <line x1="32" y1="24" x2="56" y2="36"/>
        <circle class="pa" cx="6" cy="12" r="3" fill="{theme.gold}" stroke="none"/>
        <circle class="pb" cx="6" cy="36" r="3" fill="{theme.cerulean}" stroke="none"/>
        <circle cx="32" cy="24" r="4" fill="{theme.gold}" stroke="none"/>
        <circle class="pa" cx="56" cy="12" r="3" fill="{theme.cerulean}" stroke="none"/>
        <circle class="pb" cx="56" cy="36" r="3" fill="{theme.gold}" stroke="none"/>
      </g>
    </g>

    <!-- Col 2: Architecture -->
    <g transform="translate(432, 72)">
      <text x="0" y="14" font-family="{FONT_SERIF}" font-size="11.5" font-weight="600" letter-spacing="2" fill="{theme.gold}">II  &#183;  ARCHITECTURE</text>
      <text x="0" y="46" font-family="{FONT_SERIF}" font-size="23" font-weight="600" fill="{theme.text_primary}">Resilient Systems</text>
      <text x="0" y="74" font-family="{FONT_BODY}" font-size="13.5" fill="{theme.text_secondary}">Double-entry commerce ledgers, async</text>
      <text x="0" y="94" font-family="{FONT_BODY}" font-size="13.5" fill="{theme.text_secondary}">FastAPI backends &amp; enduring web apps.</text>
      <text x="0" y="126" font-family="{FONT_SERIF}" font-size="12.5" font-style="italic" fill="{theme.text_muted}">Next.js  &#183;  FastAPI  &#183;  PostgreSQL  &#183;  Express</text>
      <!-- Living Harmonic Columns -->
      <g transform="translate(292, 8)">
        <rect class="bw1" x="0" y="14" width="7" height="24" rx="2" fill="{theme.cerulean}" fill-opacity="0.75"/>
        <rect class="bw2" x="12" y="4" width="7" height="34" rx="2" fill="{theme.gold}"/>
        <rect class="bw3" x="24" y="18" width="7" height="20" rx="2" fill="{theme.cerulean}" fill-opacity="0.65"/>
        <rect class="bw1" x="36" y="10" width="7" height="28" rx="2" fill="{theme.gold}" fill-opacity="0.85"/>
      </g>
    </g>

    <!-- Col 3: Atelier -->
    <g transform="translate(828, 72)">
      <text x="0" y="14" font-family="{FONT_SERIF}" font-size="11.5" font-weight="600" letter-spacing="2" fill="{theme.gold}">III  &#183;  ATELIER</text>
      <text x="0" y="46" font-family="{FONT_SERIF}" font-size="23" font-weight="600" fill="{theme.text_primary}">3D &amp; Creative Craft</text>
      <text x="0" y="74" font-family="{FONT_BODY}" font-size="13.5" fill="{theme.text_secondary}">Procedural Godot voxel realms, Three.js</text>
      <text x="0" y="94" font-family="{FONT_BODY}" font-size="13.5" fill="{theme.text_secondary}">visuals &amp; FFmpeg alpha video pipelines.</text>
      <text x="0" y="126" font-family="{FONT_SERIF}" font-size="12.5" font-style="italic" fill="{theme.text_muted}">Godot  &#183;  Three.js  &#183;  FFmpeg  &#183;  PowerShell</text>
      <!-- Rotating Astrolabe -->
      <g transform="translate(310, 26)" fill="none" stroke="{theme.gold}">
        <g>
          <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="18s" repeatCount="indefinite"/>
          <circle cx="0" cy="0" r="19" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="6 5"/>
          <circle cx="19" cy="0" r="2.5" fill="{theme.gold}" stroke="none"/>
        </g>
        <g>
          <animateTransform attributeName="transform" type="rotate" from="360 0 0" to="0 0 0" dur="12s" repeatCount="indefinite"/>
          <rect x="-10" y="-10" width="20" height="20" stroke="{theme.cerulean}" stroke-opacity="0.7" stroke-width="1.1"/>
        </g>
        <circle cx="0" cy="0" r="3" fill="{theme.gold}" stroke="none"/>
      </g>
    </g>
  </g>

{frame}
</svg>
"""


def _animated_emblem(kind: str, theme: Theme) -> str:
    g, c = theme.gold, theme.cerulean
    if kind == "vitruvian":
        return f"""  <g transform="translate(502, 102)" fill="none" stroke="{g}" opacity="0.9">
    <circle cx="0" cy="0" r="34" stroke-width="1.2" stroke-opacity="0.72"/>
    <rect x="-27" y="-21" width="54" height="54" stroke="{c}" stroke-width="1" stroke-opacity="0.45"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="28s" repeatCount="indefinite"/>
      <polygon points="0,-24 21,12 -21,12" stroke-width="1.15" stroke-opacity="0.8"/>
      <polygon points="0,24 21,-12 -21,-12" stroke="{c}" stroke-width="1" stroke-opacity="0.5"/>
    </g>
    {_star4(0, 0, 5.5, g)}
  </g>"""

    if kind == "astrolabe":
        return f"""  <g transform="translate(502, 102)" fill="none" stroke="{g}" opacity="0.92">
    <circle cx="0" cy="0" r="36" stroke-width="1.2" stroke-opacity="0.65"/>
    <circle cx="0" cy="0" r="24" stroke="{c}" stroke-width="1" stroke-opacity="0.45" stroke-dasharray="5 4"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="16s" repeatCount="indefinite"/>
      <ellipse cx="0" cy="0" rx="36" ry="13" transform="rotate(-25)" stroke-width="1.1" stroke-opacity="0.8"/>
      <circle cx="36" cy="0" r="3.2" fill="{g}" stroke="none"/>
    </g>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="360 0 0" to="0 0 0" dur="22s" repeatCount="indefinite"/>
      <ellipse cx="0" cy="0" rx="34" ry="12" transform="rotate(35)" stroke="{c}" stroke-width="1" stroke-opacity="0.6"/>
    </g>
    {_star4(0, 0, 5, g)}
  </g>"""

    if kind == "spiral":
        return f"""  <g transform="translate(502, 102)" fill="none" stroke="{g}" opacity="0.92">
    <rect x="-32" y="-20" width="64" height="40" stroke="{c}" stroke-width="0.9" stroke-opacity="0.38"/>
    <path d="M -32 20 A 40 40 0 0 1 8 -20 A 24 24 0 0 1 32 4 A 15 15 0 0 1 17 19 A 9 9 0 0 1 8 10 A 5 5 0 0 1 13 5"
          stroke-width="1.7" stroke-opacity="0.85" stroke-dasharray="180" stroke-dashoffset="0">
      <animate attributeName="stroke-dashoffset" values="180;0;0" dur="5.5s" repeatCount="indefinite"/>
    </path>
    {_star4(13, 5, 5.5, g)}
  </g>"""

    if kind == "arch":
        return f"""  <g transform="translate(502, 104)" fill="none" stroke="{g}" opacity="0.92">
    <path d="M -32 24 L -32 -4 A 32 32 0 0 1 32 -4 L 32 24" stroke-width="1.4" stroke-opacity="0.82"/>
    <path d="M -22 24 L -22 -4 A 22 22 0 0 1 22 -4 L 22 24" stroke="{c}" stroke-width="1.1" stroke-opacity="0.58"/>
    <line x1="-38" y1="24" x2="38" y2="24" stroke-width="1.2" stroke-opacity="0.7"/>
    <circle cx="0" cy="-4" r="10" stroke-width="1.1" stroke-opacity="0.7">
      <animate attributeName="r" values="8.5;11.5;8.5" dur="3.6s" repeatCount="indefinite"/>
    </circle>
    {_star4(0, -4, 5, g)}
  </g>"""

    if kind == "compass":
        return f"""  <g transform="translate(502, 102)" fill="none" stroke="{g}" opacity="0.92">
    <circle cx="0" cy="0" r="34" stroke="{c}" stroke-width="1" stroke-opacity="0.45" stroke-dasharray="4 4"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="20s" repeatCount="indefinite"/>
      <polygon points="0,-32 6,-6 32,0 6,6 0,32 -6,6 -32,0 -6,-6" fill="{g}" fill-opacity="0.14" stroke-width="1.2"/>
    </g>
    {_star4(0, 0, 5, g)}
  </g>"""

    # polyhedron
    return f"""  <g transform="translate(502, 102)" fill="none" stroke="{g}" opacity="0.92">
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 -4; 0 4; 0 -4" dur="4s" repeatCount="indefinite"/>
      <polygon points="0,-30 26,-15 0,0 -26,-15" fill="{g}" fill-opacity="0.18" stroke-width="1.3"/>
      <polygon points="-26,-15 0,0 0,30 -26,15" stroke="{c}" stroke-width="1.2" stroke-opacity="0.8"/>
      <polygon points="26,-15 0,0 0,30 26,15" stroke-width="1.25" stroke-opacity="0.9"/>
    </g>
  </g>"""


def render_opus_svg(painting: Image.Image, opus: OpusItem, stars: int, theme: Theme) -> str:
    w, h = 588, 228
    bg = region_crop(painting, opus.crop_box, w, h).filter(ImageFilter.GaussianBlur(radius=0.7))
    if theme.name == "dark":
        bg = ImageEnhance.Brightness(bg).enhance(0.46)
        s_l, s_r = "0.87", "0.52"
    else:
        bg = ImageEnhance.Color(ImageEnhance.Brightness(bg).enhance(1.18)).enhance(0.42)
        s_l, s_r = "0.91", "0.66"
    uri = img_to_data_uri(bg, quality=76)
    frame = _museum_frame_svg(w, h, theme, inset=7)
    emblem = _animated_emblem(opus.emblem, theme)
    seal = f"&#10022; {stars}" if stars > 0 else "&#10022; CODEX"

    tags: list[str] = []
    cx = 28
    for tag in opus.tags[:4]:
        tw = max(58, len(tag) * 7.2 + 22)
        tags.append(
            f'  <rect x="{cx:.0f}" y="176" width="{tw:.0f}" height="24" rx="5" fill="{theme.pill_bg}" fill-opacity="0.88" stroke="{theme.pill_border}" stroke-opacity="0.72"/>\n'
            f'  <text x="{cx + tw / 2:.1f}" y="192" text-anchor="middle" font-family="{FONT_SERIF}" font-size="11.5" font-style="italic" fill="{theme.text_secondary}">{_esc(tag)}</text>'
        )
        cx += tw + 8
    tags_block = "\n".join(tags)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(opus.title)}">
  <defs>
    <clipPath id="oc"><rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12"/></clipPath>
    <linearGradient id="oScrim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.scrim_rgb}" stop-opacity="{s_l}"/>
      <stop offset="62%" stop-color="{theme.scrim_rgb}" stop-opacity="0.78"/>
      <stop offset="100%" stop-color="{theme.scrim_rgb}" stop-opacity="{s_r}"/>
    </linearGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.gold}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{theme.gold}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{theme.gold}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes glide {{ 0% {{ transform: translateX(-160px); }} 100% {{ transform: translateX(680px); }} }}
    .glint {{ animation: glide 7s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#oc)">
    <image href="{uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#oScrim)"/>

    <!-- Subtle Gold-Leaf Glint Along Top Frame -->
    <rect class="glint" x="0" y="0" width="120" height="2.2" fill="url(#sheen)"/>

    <!-- Header Row -->
    <text x="28" y="38" font-family="{FONT_SERIF}" font-size="11.5" font-weight="700" letter-spacing="2.2" fill="{theme.gold}">{_esc(opus.roman)}</text>
    <text x="108" y="38" font-family="{FONT_SERIF}" font-size="11" letter-spacing="1.6" fill="{theme.text_muted}">&#183;  {_esc(opus.category)}</text>

    <rect x="{w - 102}" y="20" width="74" height="23" rx="6" fill="{theme.pill_bg}" fill-opacity="0.9" stroke="{theme.border}" stroke-opacity="0.55"/>
    <text x="{w - 65}" y="35.5" text-anchor="middle" font-family="{FONT_SERIF}" font-size="11" font-weight="600" letter-spacing="1" fill="{theme.gold}">{seal}</text>

    <!-- Title & Description -->
    <text x="28" y="80" font-family="{FONT_SERIF}" font-size="27" font-weight="700" fill="{theme.text_primary}">{_esc(opus.title)}</text>
    <text x="28" y="114" font-family="{FONT_BODY}" font-size="13.5" fill="{theme.text_secondary}">{_esc(opus.line1)}</text>
    <text x="28" y="135" font-family="{FONT_BODY}" font-size="13.5" fill="{theme.text_secondary}">{_esc(opus.line2)}</text>

    <!-- Animated Celestial Emblem -->
{emblem}

    <line x1="28" y1="160" x2="{w - 28}" y2="160" stroke="{theme.hairline}" stroke-opacity="0.32"/>
{tags_block}
    <text x="{w - 28}" y="192" text-anchor="end" font-family="{FONT_SERIF}" font-size="12" font-style="italic" fill="{theme.gold}">Explore &#8599;</text>
  </g>

{frame}
</svg>
"""


def render_stack_svg(painting: Image.Image, theme: Theme) -> str:
    w, h = 1200, 224
    bg = cover_crop(painting, w, h, anchor_y=0.62).filter(ImageFilter.GaussianBlur(radius=1.2))
    if theme.name == "dark":
        bg = ImageEnhance.Brightness(bg).enhance(0.38)
        veil_op = "0.78"
    else:
        bg = ImageEnhance.Color(ImageEnhance.Brightness(bg).enhance(1.18)).enhance(0.38)
        veil_op = "0.88"
    uri = img_to_data_uri(bg, quality=76)
    frame = _museum_frame_svg(w, h, theme, inset=8)

    cols = [
        ("LANGUAGES", [("Python", True), ("TypeScript", True), ("JavaScript", False), ("SQL", False), ("PowerShell", False), ("GDScript", False)]),
        ("INTELLIGENCE", [("RAG Agents", True), ("Scikit-Learn", False), ("XGBoost", False), ("Uzbek NLP", False), ("Jupyter", False)]),
        ("ARCHITECTURE", [("Next.js", True), ("FastAPI", True), ("React", False), ("Node.js", False), ("Express", False), ("PostgreSQL", True)]),
        ("ATELIER &amp; 3D", [("Three.js", True), ("Godot", False), ("FFmpeg", False), ("Docker", False), ("GitHub Actions", False)]),
    ]

    blocks: list[str] = []
    col_w = 288
    for c_idx, (title, items) in enumerate(cols):
        bx = 34 + c_idx * col_w
        if c_idx > 0:
            blocks.append(f'  <line x1="{bx - 15}" y1="24" x2="{bx - 15}" y2="{h - 24}" stroke="{theme.hairline}" stroke-opacity="0.26"/>')
        blocks.append(
            f'  {_star4(bx + 5, 36, 4.8, theme.gold, "tw")}\n'
            f'  <text x="{bx + 16}" y="40" font-family="{FONT_SERIF}" font-size="11.5" font-weight="700" letter-spacing="2.2" fill="{theme.gold}">{title}</text>'
        )
        cx, cy = bx, 62
        max_x = bx + col_w - 26
        for label, is_pri in items:
            pw = max(66, len(label) * 7.2 + (28 if is_pri else 20))
            if cx + pw > max_x:
                cx = bx
                cy += 38
            stroke = theme.pill_pri_border if is_pri else theme.pill_border
            stroke_op = "0.78" if is_pri else "0.55"
            txt_fill = theme.text_primary if is_pri else theme.text_secondary
            mark = _star4(cx + 12, cy + 14, 3.8, theme.gold, "tw") if is_pri else ""
            tx = cx + (22 if is_pri else 12)
            blocks.append(
                f'  <rect x="{cx:.0f}" y="{cy}" width="{pw:.0f}" height="28" rx="6" fill="{theme.pill_bg}" fill-opacity="0.88" stroke="{stroke}" stroke-opacity="{stroke_op}"/>\n'
                f'  {mark}\n'
                f'  <text x="{tx:.0f}" y="{cy + 18.5}" font-family="{FONT_SERIF}" font-size="12.5" font-weight="{"700" if is_pri else "400"}" fill="{txt_fill}">{_esc(label)}</text>'
            )
            cx += pw + 8

    body = "\n".join(blocks)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Instruments and Craft">
  <defs>
    <clipPath id="sc"><rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12"/></clipPath>
  </defs>
  <style>
    @keyframes tw {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .tw {{ animation: tw 3.2s ease-in-out infinite; }}
  </style>
  <g clip-path="url(#sc)">
    <image href="{uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="{theme.scrim_rgb}" fill-opacity="{veil_op}"/>
{body}
  </g>
{frame}
</svg>
"""


def render_footer_svg(painting: Image.Image, theme: Theme) -> str:
    w, h = 1200, 128
    bg = cover_crop(painting, w, h, anchor_y=0.78)
    if theme.name == "dark":
        veil_op = "0.64"
    else:
        bg = ImageEnhance.Brightness(bg).enhance(1.15)
        veil_op = "0.72"
    uri = img_to_data_uri(bg, quality=80)
    frame = _museum_frame_svg(w, h, theme, inset=8)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Starry Night Horizon Footer">
  <defs>
    <clipPath id="ftc"><rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12"/></clipPath>
    <linearGradient id="hWave" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.gold}" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFF2B8" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{theme.cerulean}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes flowH {{ from {{ stroke-dashoffset: 320; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes twF {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
    .fw {{ stroke-dasharray: 70 250; animation: flowH 5.5s linear infinite; }}
    .tw1 {{ animation: twF 2.8s ease-in-out infinite; }}
    .tw2 {{ animation: twF 3.6s ease-in-out 1.1s infinite; }}
  </style>

  <g clip-path="url(#ftc)">
    <image href="{uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="{theme.scrim_rgb}" fill-opacity="{veil_op}"/>

    <!-- Animated Golden Starlight Ribbon across Village Horizon -->
    <path class="fw" d="M 24 94 C 240 72, 420 112, 620 88 C 820 64, 980 106, 1176 84"
          fill="none" stroke="url(#hWave)" stroke-width="1.6" stroke-linecap="round"/>

    <!-- Twinkling Village & Sky Stars -->
    {_star4(760, 32, 4.5, "#FFF2B8", "tw1")}
    {_star4(835, 48, 3.5, theme.gold, "tw2")}
    {_star4(680, 44, 3.8, "#FFF7D6", "tw2")}

    {_star4(46, 62, 7.0, theme.gold, "tw1")}
    <text x="66" y="69" font-family="{FONT_SERIF}" font-size="22" font-style="italic" fill="{theme.text_primary}">&#8220;I dream my painting, and then I paint my dream.&#8221;</text>
    <text x="1156" y="67" text-anchor="end" font-family="{FONT_SERIF}" font-size="13" letter-spacing="2.2" fill="{theme.gold}">TASHKENT, UZBEKISTAN  &#183;  41.2995&#176; N</text>
  </g>
{frame}
</svg>
"""


def render_nav_and_headers(theme: Theme) -> None:
    navs = [
        ("starry-v2-nav-github", "GITHUB", 162),
        ("starry-v2-nav-telegram", "TELEGRAM", 176),
        ("starry-v2-nav-linkedin", "LINKEDIN", 172),
        ("starry-v2-nav-web", "ELEMENTPAINT", 204),
    ]
    for slug, label, width in navs:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="38" viewBox="0 0 {width} 38" role="img" aria-label="{_esc(label)}">
  <defs>
    <linearGradient id="nb" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg1}"/>
      <stop offset="100%" stop-color="{theme.bg2}"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes pulseS {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    .ps {{ animation: pulseS 2.8s ease-in-out infinite; }}
  </style>
  <rect x="0.75" y="0.75" width="{width-1.5}" height="36.5" rx="8" fill="url(#nb)" stroke="{theme.border}" stroke-opacity="0.62"/>
  <rect x="4" y="4" width="{width-8}" height="30" rx="5" fill="none" stroke="{theme.inner_border}" stroke-opacity="0.22"/>
  {_star4(19, 19, 5.2, theme.gold, "ps")}
  <text x="{width/2 + 6:.1f}" y="23.5" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12" font-weight="600" letter-spacing="2.2" fill="{theme.text_primary}">{_esc(label)}</text>
</svg>
"""
        write_and_validate(ASSETS_DIR / f"{slug}-{theme.name}.svg", svg)

    headers = [
        ("starry-v2-hdr-work", "II", "OPERA SELECTA", "Six Featured Works &amp; Experiments"),
        ("starry-v2-hdr-telemetry", "III", "ANNALS &amp; TELEMETRY", "Twelve-Month Ledger &#8212; Synced Daily"),
        ("starry-v2-hdr-stack", "IV", "INSTRUMENTS &amp; CRAFT", "Atelier Production Toolchain"),
    ]
    for slug, roman, title, sub in headers:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="56" viewBox="0 0 1200 56" role="img" aria-label="{roman} {title}">
  <style>
    @keyframes twH {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .th {{ animation: twH 3.2s ease-in-out infinite; }}
  </style>
  <line x1="20" y1="28" x2="1180" y2="28" stroke="{theme.hairline}" stroke-opacity="0.40" stroke-width="1"/>
  <line x1="20" y1="31" x2="1180" y2="31" stroke="{theme.gold}" stroke-opacity="0.18" stroke-width="1"/>
  <rect x="330" y="6" width="540" height="44" rx="8" fill="{theme.bg1}"/>
  {_star4(358, 28, 6.2, theme.gold, "th")}
  {_star4(842, 28, 6.2, theme.gold, "th")}
  <text x="600" y="25" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13.5" font-weight="700" letter-spacing="3.2" fill="{theme.gold}">{roman}  &#183;  {title}</text>
  <text x="600" y="43" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12" font-style="italic" letter-spacing="0.8" fill="{theme.text_muted}">{sub}</text>
</svg>
"""
        write_and_validate(ASSETS_DIR / f"{slug}-{theme.name}.svg", svg)


def write_and_validate(path: Path, svg: str) -> None:
    path.write_text(svg, encoding="utf-8", newline="\n")
    ET.parse(path)


def main() -> int:
    username = os.environ.get("GITHUB_USERNAME", "dilmurodmuxsinjonov").strip()
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    stats = fetch_repo_stats(username, token)

    painting = Image.open(STARRY_SRC).convert("RGB")
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    max_kb = 0.0
    total = 0
    for theme_key, theme in THEMES.items():
        outputs = [
            (ASSETS_DIR / f"starry-v2-hero-{theme_key}.svg", render_hero_svg(painting, theme)),
            (ASSETS_DIR / f"starry-v2-focus-{theme_key}.svg", render_focus_svg(painting, theme)),
            (ASSETS_DIR / f"starry-v2-stack-{theme_key}.svg", render_stack_svg(painting, theme)),
            (ASSETS_DIR / f"starry-v2-footer-{theme_key}.svg", render_footer_svg(painting, theme)),
        ]
        for opus in OPUS_ITEMS:
            outputs.append(
                (ASSETS_DIR / f"{opus.slug}-{theme_key}.svg", render_opus_svg(painting, opus, stats.get(opus.repo, 0), theme))
            )
        for path, svg in outputs:
            write_and_validate(path, svg)
            max_kb = max(max_kb, path.stat().st_size / 1024.0)
            total += 1
        render_nav_and_headers(theme)
        total += 7

    print(f"Built and XML-validated {total} animated Starry Night v2 SVGs (max file size: {max_kb:.1f} KB).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
