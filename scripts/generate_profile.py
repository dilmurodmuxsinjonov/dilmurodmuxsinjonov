"""Da Vinci Renaissance Folio SVG Generator (Python 3 stdlib only).

Generates harmonious chiaroscuro (dark) & Codex Atlanticus vellum (light) SVGs:
- Classical brass/vellum navigation plates
- Ornate Roman-numeral section book-plate dividers
- 6 Illuminated Opus project plates with Da Vinci ink-line geometric studies & live star stats
- 4-column Renaissance Atelier Core Stack plate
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

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"

FONT_SERIF = "'Palatino Linotype', 'Book Antiqua', Palatino, Georgia, 'Times New Roman', serif"
FONT_SANS = "Georgia, 'Palatino Linotype', 'Times New Roman', serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    bg_start: str
    bg_end: str
    surface: str
    border: str
    border_opacity: str
    inner_border: str
    inner_opacity: str
    hairline: str
    hairline_opacity: str
    text_primary: str
    text_secondary: str
    text_muted: str
    accent_gold: str
    accent_sienna: str
    accent_sage: str
    pill_bg: str
    pill_border: str


THEMES: dict[str, Theme] = {
    "dark": Theme(
        name="dark",
        bg_start="#16110D",
        bg_end="#1E1711",
        surface="#231B14",
        border="#C99B52",
        border_opacity="0.48",
        inner_border="#C99B52",
        inner_opacity="0.18",
        hairline="#C99B52",
        hairline_opacity="0.22",
        text_primary="#F4EBDA",
        text_secondary="#CFC0A6",
        text_muted="#9A8870",
        accent_gold="#D4A962",
        accent_sienna="#C4744A",
        accent_sage="#87A38B",
        pill_bg="#1F1812",
        pill_border="#4A3A28",
    ),
    "light": Theme(
        name="light",
        bg_start="#F7F0E3",
        bg_end="#EDE2CE",
        surface="#FBF6EC",
        border="#9A6E28",
        border_opacity="0.52",
        inner_border="#9A6E28",
        inner_opacity="0.20",
        hairline="#9A6E28",
        hairline_opacity="0.25",
        text_primary="#231A12",
        text_secondary="#524030",
        text_muted="#826C55",
        accent_gold="#9A6E28",
        accent_sienna="#984928",
        accent_sage="#4B6950",
        pill_bg="#FAF4E8",
        pill_border="#CBB799",
    ),
}


@dataclass(frozen=True)
class ProjectOpus:
    slug: str
    repo: str
    roman: str
    category: str
    title: str
    line1: str
    line2: str
    tags: tuple[str, ...]
    sketch: str
    accent_attr: str = "accent_gold"


OPUS_LIST: tuple[ProjectOpus, ...] = (
    ProjectOpus(
        slug="card-01-konstitutsiya",
        repo="KONSTITUTSIYA-AI-",
        roman="OPUS I",
        category="LEGAL AI AGENT",
        title="Konstitutsiya AI",
        line1="100% offline legal AI agent grounded in the 2026",
        line2="official Constitution of Uzbekistan with exact citations.",
        tags=("Python", "Offline RAG", "Legal AI"),
        sketch="vitruvian",
        accent_attr="accent_gold",
    ),
    ProjectOpus(
        slug="card-02-netwatch",
        repo="NetWatch",
        roman="OPUS II",
        category="ML CYBERSECURITY",
        title="NetWatch Shield",
        line1="Real-time phishing URL detector using 4 ML models,",
        line2="FastAPI inference & bilingual UZ/EN Chrome Extension.",
        tags=("Python", "XGBoost", "FastAPI", "MV3"),
        sketch="astrolabe",
        accent_attr="accent_sage",
    ),
    ProjectOpus(
        slug="card-03-guestpulse",
        repo="GuestPulse",
        roman="OPUS III",
        category="UZBEK NLP ANALYTICS",
        title="GuestPulse AI",
        line1="Uzbek customer review sentiment & business-aspect",
        line2="analytics engine with interactive executive dashboard.",
        tags=("Python", "NLP", "TF-IDF", "FastAPI"),
        sketch="spiral",
        accent_attr="accent_sienna",
    ),
    ProjectOpus(
        slug="card-04-ditroidshop",
        repo="ditroidshop",
        roman="OPUS IV",
        category="FULL-STACK COMMERCE",
        title="DitroidShop",
        line1="Multi-game direct top-up platform with double-entry",
        line2="ledger, transactional outbox & Click/Payme integration.",
        tags=("Next.js", "TypeScript", "Three.js", "Express"),
        sketch="arch",
        accent_attr="accent_gold",
    ),
    ProjectOpus(
        slug="card-05-antigravity",
        repo="antigravity-dynamic-skills",
        roman="OPUS V",
        category="AI DEV TOOLING",
        title="Antigravity Skills",
        line1="Local AI skill library engineered for on-demand lookup",
        line2="and automated PowerShell synchronization workflows.",
        tags=("PowerShell", "JavaScript", "AI Tooling"),
        sketch="compass",
        accent_attr="accent_sage",
    ),
    ProjectOpus(
        slug="card-06-voxellord",
        repo="my-game",
        roman="OPUS VI",
        category="3D VOXEL ENGINE",
        title="Voxel Lord: Feudal Realm",
        line1="Procedural 3D voxel sandbox and colony simulation",
        line2="prototype exploring emergent world architecture.",
        tags=("Godot", "GDScript", "Python", "3D"),
        sketch="polyhedron",
        accent_attr="accent_sienna",
    ),
)


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def fetch_repo_stats(username: str, token: str) -> dict[str, dict[str, Any]]:
    if not token:
        return {}
    url = f"https://api.github.com/users/{username}/repos?per_page=100&type=owner"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"davinci-folio-generator/{username}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
        return {
            r["name"]: {"stars": int(r.get("stargazers_count", 0))}
            for r in repos
            if isinstance(r, dict) and r.get("name")
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return {}


def _corner_diamonds(w: int, h: int, color: str, m: int = 12) -> str:
    pts = []
    for cx, cy in ((m, m), (w - m, m), (m, h - m), (w - m, h - m)):
        pts.append(f'<polygon points="{cx},{cy-3} {cx+3},{cy} {cx},{cy+3} {cx-3},{cy}" fill="{color}" fill-opacity="0.72"/>')
    return "  " + "\n  ".join(pts)


def render_nav_plate_svg(label: str, accent: str, theme: Theme, width: int = 172) -> str:
    h = 38
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img" aria-label="{_esc(label)}">
  <defs>
    <linearGradient id="navBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="{width-1.5}" height="{h-1.5}" rx="8" fill="url(#navBg)" stroke="{theme.border}" stroke-opacity="{theme.border_opacity}"/>
  <rect x="4" y="4" width="{width-8}" height="{h-8}" rx="5" fill="none" stroke="{theme.inner_border}" stroke-opacity="{theme.inner_opacity}"/>
  <polygon points="18,16 21,19 18,22 15,19" fill="{accent}"/>
  <text x="{width/2 + 4:.1f}" y="23.5" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12" font-weight="600" letter-spacing="2" fill="{theme.text_primary}">{_esc(label)}</text>
</svg>
"""


def render_section_divider_svg(roman: str, title: str, subtitle: str, theme: Theme) -> str:
    w, h = 1200, 56
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(roman)} {_esc(title)}">
  <line x1="20" y1="28" x2="1180" y2="28" stroke="{theme.hairline}" stroke-opacity="0.38" stroke-width="1"/>
  <line x1="20" y1="31" x2="1180" y2="31" stroke="{theme.hairline}" stroke-opacity="0.14" stroke-width="1"/>
  <rect x="330" y="6" width="540" height="44" rx="8" fill="{theme.bg_start}"/>
  <polygon points="354,28 360,23 366,28 360,33" fill="{theme.accent_gold}" fill-opacity="0.8"/>
  <polygon points="834,28 840,23 846,28 840,33" fill="{theme.accent_gold}" fill-opacity="0.8"/>
  <text x="600" y="25" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13.5" font-weight="700" letter-spacing="3.2" fill="{theme.accent_gold}">{_esc(roman)}  &#183;  {_esc(title)}</text>
  <text x="600" y="43" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12" font-style="italic" letter-spacing="0.8" fill="{theme.text_muted}">{_esc(subtitle)}</text>
</svg>
"""


def _render_davinci_sketch(kind: str, accent: str, theme: Theme) -> str:
    """Fine sepia/gold-ink Leonardo da Vinci geometric study with subtle painterly motion."""
    if kind == "vitruvian":
        return f"""  <g transform="translate(494, 96)" opacity="0.82" fill="none" stroke="{accent}">
    <circle cx="0" cy="0" r="36" stroke-width="1.2" stroke-opacity="0.72"/>
    <rect x="-29" y="-23" width="58" height="58" stroke-width="1.0" stroke-opacity="0.45"/>
    <line x1="-42" y1="0" x2="42" y2="0" stroke-width="0.8" stroke-opacity="0.3" stroke-dasharray="3 3"/>
    <line x1="0" y1="-42" x2="0" y2="42" stroke-width="0.8" stroke-opacity="0.3" stroke-dasharray="3 3"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="42s" repeatCount="indefinite"/>
      <polygon points="0,-24 21,12 -21,12" stroke-width="1.1" stroke-opacity="0.65"/>
      <polygon points="0,24 21,-12 -21,-12" stroke-width="1.0" stroke-opacity="0.38"/>
    </g>
    <circle cx="0" cy="0" r="3.5" fill="{accent}"/>
  </g>"""

    if kind == "astrolabe":
        return f"""  <g transform="translate(494, 96)" opacity="0.84" fill="none" stroke="{accent}">
    <circle cx="0" cy="0" r="38" stroke-width="1.3" stroke-opacity="0.72"/>
    <circle cx="0" cy="0" r="28" stroke-width="0.9" stroke-opacity="0.42" stroke-dasharray="6 4"/>
    <ellipse cx="0" cy="0" rx="38" ry="15" transform="rotate(-25)" stroke-width="1.0" stroke-opacity="0.6"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="30s" repeatCount="indefinite"/>
      <ellipse cx="0" cy="0" rx="36" ry="14" transform="rotate(35)" stroke-width="1.0" stroke-opacity="0.52"/>
      <circle cx="36" cy="0" r="3" fill="{theme.accent_gold}" stroke="none"/>
    </g>
    <circle cx="0" cy="0" r="4" fill="{accent}"/>
  </g>"""

    if kind == "spiral":
        return f"""  <g transform="translate(494, 96)" opacity="0.84" fill="none" stroke="{accent}">
    <rect x="-34" y="-22" width="68" height="44" stroke-width="0.9" stroke-opacity="0.35"/>
    <line x1="8" y1="-22" x2="8" y2="22" stroke-width="0.8" stroke-opacity="0.3"/>
    <line x1="8" y1="4" x2="34" y2="4" stroke-width="0.8" stroke-opacity="0.3"/>
    <path d="M -34 22 A 42 42 0 0 1 8 -20 A 26 26 0 0 1 34 6 A 16 16 0 0 1 18 22 A 10 10 0 0 1 8 12 A 6 6 0 0 1 14 6"
          stroke-width="1.5" stroke-opacity="0.85"/>
    <circle cx="14" cy="6" r="3" fill="{theme.accent_gold}" stroke="none"/>
  </g>"""

    if kind == "arch":
        return f"""  <g transform="translate(494, 98)" opacity="0.84" fill="none" stroke="{accent}">
    <path d="M -34 26 L -34 -4 A 34 34 0 0 1 34 -4 L 34 26" stroke-width="1.4" stroke-opacity="0.78"/>
    <path d="M -24 26 L -24 -4 A 24 24 0 0 1 24 -4 L 24 26" stroke-width="1.0" stroke-opacity="0.48"/>
    <line x1="-40" y1="26" x2="40" y2="26" stroke-width="1.2" stroke-opacity="0.65"/>
    <line x1="0" y1="-38" x2="0" y2="26" stroke-width="0.8" stroke-opacity="0.3" stroke-dasharray="3 3"/>
    <circle cx="0" cy="-4" r="10" stroke-width="1.0" stroke-opacity="0.55"/>
    <circle cx="0" cy="-4" r="3" fill="{accent}" stroke="none"/>
  </g>"""

    if kind == "compass":
        return f"""  <g transform="translate(494, 96)" opacity="0.84" fill="none" stroke="{accent}">
    <circle cx="0" cy="0" r="35" stroke-width="1.0" stroke-opacity="0.35" stroke-dasharray="4 4"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="38s" repeatCount="indefinite"/>
      <polygon points="0,-34 6,-6 34,0 6,6 0,34 -6,6 -34,0 -6,-6" stroke-width="1.2" stroke-opacity="0.78"/>
    </g>
    <circle cx="0" cy="0" r="4" fill="{theme.accent_gold}" stroke="none"/>
  </g>"""

    # polyhedron (Da Vinci / Luca Pacioli Platonic solid study)
    return f"""  <g transform="translate(494, 96)" opacity="0.86" fill="none" stroke="{accent}">
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 -3; 0 3; 0 -3" dur="5s" repeatCount="indefinite"/>
      <polygon points="0,-32 28,-16 0,0 -28,-16" fill="{accent}" fill-opacity="0.10" stroke-width="1.3"/>
      <polygon points="-28,-16 0,0 0,32 -28,16" stroke-width="1.2" stroke-opacity="0.75"/>
      <polygon points="28,-16 0,0 0,32 28,16" stroke-width="1.2" stroke-opacity="0.85"/>
      <line x1="0" y1="-32" x2="0" y2="32" stroke-width="0.8" stroke-opacity="0.32" stroke-dasharray="3 3"/>
    </g>
  </g>"""


def render_opus_card_svg(opus: ProjectOpus, theme: Theme, live_stats: dict[str, Any] | None) -> str:
    w, h = 588, 224
    accent = getattr(theme, opus.accent_attr)
    sketch = _render_davinci_sketch(opus.sketch, accent, theme)
    diamonds = _corner_diamonds(w, h, theme.accent_gold, m=11)
    stars = int((live_stats or {}).get("stars", 0))
    seal = f"&#10022; {stars}" if stars > 0 else "CODEX"

    tag_parts: list[str] = []
    cx = 30
    for tag in opus.tags[:4]:
        tw = max(58, len(tag) * 7.2 + 22)
        tag_parts.append(
            f'  <rect x="{cx:.0f}" y="172" width="{tw:.0f}" height="24" rx="5" fill="{theme.pill_bg}" stroke="{theme.pill_border}"/>\n'
            f'  <text x="{cx + tw / 2:.1f}" y="188" text-anchor="middle" font-family="{FONT_SERIF}" font-size="11.5" font-style="italic" fill="{theme.text_secondary}">{_esc(tag)}</text>'
        )
        cx += tw + 8

    tags_block = "\n".join(tag_parts)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(opus.title)}">
  <defs>
    <linearGradient id="opusBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
  </defs>

  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12" fill="url(#opusBg)" stroke="{theme.border}" stroke-opacity="{theme.border_opacity}"/>
  <rect x="7" y="7" width="{w-14}" height="{h-14}" rx="7" fill="none" stroke="{theme.inner_border}" stroke-opacity="{theme.inner_opacity}"/>
{diamonds}

  <!-- Folio Header -->
  <text x="30" y="38" font-family="{FONT_SERIF}" font-size="11.5" font-weight="700" letter-spacing="2.2" fill="{accent}">{_esc(opus.roman)}</text>
  <text x="108" y="38" font-family="{FONT_SERIF}" font-size="11" letter-spacing="1.8" fill="{theme.text_muted}">&#183;  {_esc(opus.category)}</text>

  <rect x="{w - 98}" y="21" width="68" height="22" rx="5" fill="{theme.pill_bg}" stroke="{theme.border}" stroke-opacity="0.45"/>
  <text x="{w - 64}" y="36" text-anchor="middle" font-family="{FONT_SERIF}" font-size="11" font-weight="600" letter-spacing="1" fill="{accent}">{seal}</text>

  <!-- Title & Description -->
  <text x="30" y="80" font-family="{FONT_SERIF}" font-size="27" font-weight="700" fill="{theme.text_primary}">{_esc(opus.title)}</text>
  <text x="30" y="112" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">{_esc(opus.line1)}</text>
  <text x="30" y="133" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">{_esc(opus.line2)}</text>

  <!-- Da Vinci Ink Geometric Study -->
{sketch}

  <!-- Divider & Craft Tags -->
  <line x1="30" y1="156" x2="{w - 30}" y2="156" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}"/>
{tags_block}
  <text x="{w - 30}" y="188" text-anchor="end" font-family="{FONT_SERIF}" font-size="11.5" font-style="italic" letter-spacing="0.6" fill="{accent}">Explore &#8599;</text>
</svg>
"""


def render_stack_folio_svg(theme: Theme) -> str:
    w, h = 1200, 224
    diamonds = _corner_diamonds(w, h, theme.accent_gold, m=12)

    columns = [
        ("LANGUAGES", theme.accent_gold, [("Python", True), ("TypeScript", True), ("JavaScript", False), ("SQL", False), ("PowerShell", False), ("GDScript", False)]),
        ("INTELLIGENCE", theme.accent_sage, [("RAG Agents", True), ("Scikit-Learn", False), ("XGBoost", False), ("Uzbek NLP", False), ("Jupyter", False)]),
        ("ARCHITECTURE", theme.accent_sienna, [("Next.js", True), ("FastAPI", True), ("React", False), ("Node.js", False), ("Express", False), ("PostgreSQL", True)]),
        ("ATELIER &amp; 3D", theme.accent_gold, [("Three.js", True), ("Godot", False), ("FFmpeg", False), ("Docker", False), ("GitHub Actions", False)]),
    ]

    blocks: list[str] = []
    col_w = 288
    for c_idx, (title, accent, items) in enumerate(columns):
        bx = 36 + c_idx * col_w
        if c_idx > 0:
            blocks.append(
                f'  <line x1="{bx - 16}" y1="26" x2="{bx - 16}" y2="{h - 26}" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}"/>'
            )
        blocks.append(
            f'  <polygon points="{bx+4},34 {bx+8},38 {bx+4},42 {bx},38" fill="{accent}"/>\n'
            f'  <text x="{bx + 16}" y="42" font-family="{FONT_SERIF}" font-size="11.5" font-weight="700" letter-spacing="2.2" fill="{accent}">{title}</text>'
        )
        cx, cy = bx, 64
        max_x = bx + col_w - 28
        for label, is_primary in items:
            pw = max(66, len(label) * 7.2 + (28 if is_primary else 20))
            if cx + pw > max_x:
                cx = bx
                cy += 38
            stroke = accent if is_primary else theme.pill_border
            stroke_op = "0.7" if is_primary else "0.85"
            txt_fill = theme.text_primary if is_primary else theme.text_secondary
            mark = f'<polygon points="{cx+12},{cy+11} {cx+15},{cy+14} {cx+12},{cy+17} {cx+9},{cy+14}" fill="{accent}"/>' if is_primary else ""
            tx = cx + (22 if is_primary else 12)
            blocks.append(
                f'  <rect x="{cx:.0f}" y="{cy}" width="{pw:.0f}" height="28" rx="6" fill="{theme.pill_bg}" stroke="{stroke}" stroke-opacity="{stroke_op}"/>\n'
                f'  {mark}\n'
                f'  <text x="{tx:.0f}" y="{cy + 18.5}" font-family="{FONT_SERIF}" font-size="12.5" font-weight="{"700" if is_primary else "400"}" fill="{txt_fill}">{_esc(label)}</text>'
            )
            cx += pw + 8

    body = "\n".join(blocks)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Instruments and Craft — Core Stack">
  <defs>
    <linearGradient id="stackBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12" fill="url(#stackBg)" stroke="{theme.border}" stroke-opacity="{theme.border_opacity}"/>
  <rect x="7" y="7" width="{w-14}" height="{h-14}" rx="7" fill="none" stroke="{theme.inner_border}" stroke-opacity="{theme.inner_opacity}"/>
{diamonds}
{body}
</svg>
"""


def write_and_validate(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")
    ET.parse(path)


def main() -> int:
    username = os.environ.get("GITHUB_USERNAME", "dilmurodmuxsinjonov").strip()
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    stats = fetch_repo_stats(username, token)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for theme_key, theme in THEMES.items():
        write_and_validate(
            ASSETS_DIR / f"header-work-{theme_key}.svg",
            render_section_divider_svg("II", "OPERA SELECTA", "Six Featured Works & Experiments", theme),
        )
        write_and_validate(
            ASSETS_DIR / f"header-telemetry-{theme_key}.svg",
            render_section_divider_svg("III", "ANNALS & TELEMETRY", "Twelve-Month Ledger — Synced Daily", theme),
        )
        write_and_validate(
            ASSETS_DIR / f"header-stack-{theme_key}.svg",
            render_section_divider_svg("IV", "INSTRUMENTS & CRAFT", "Atelier Production Toolchain", theme),
        )
        write_and_validate(ASSETS_DIR / f"stack-{theme_key}.svg", render_stack_folio_svg(theme))

        nav_items = [
            ("nav-github", "GITHUB", theme.accent_gold, 160),
            ("nav-telegram", "TELEGRAM", theme.accent_sienna, 174),
            ("nav-linkedin", "LINKEDIN", theme.accent_sage, 170),
            ("nav-web", "ELEMENTPAINT", theme.accent_gold, 198),
        ]
        for slug, label, accent, width in nav_items:
            write_and_validate(
                ASSETS_DIR / f"{slug}-{theme_key}.svg",
                render_nav_plate_svg(label, accent, theme, width),
            )

        for opus in OPUS_LIST:
            write_and_validate(
                ASSETS_DIR / f"{opus.slug}-{theme_key}.svg",
                render_opus_card_svg(opus, theme, stats.get(opus.repo)),
            )
        count += 14

    print(f"Generated and XML-validated {count} Da Vinci Renaissance folio SVGs for {username}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
