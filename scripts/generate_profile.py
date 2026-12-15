"""Kinetic Observatory GitHub Profile SVG Generator (Python 3 stdlib only).

Generates Dark & Light theme animated SVG assets for the GitHub profile README:
- Hero Observatory HUD with counter-rotating astrolabe & animated signal paths
- Technical command navigation pills
- 3-column animated Capabilities Bento
- Section headers
- 6 Featured Mission cards with bespoke animated geometric emblems & live repo stats
- Architectural Core Stack matrix
- Animated telemetry waveform footer
"""

from __future__ import annotations

import html
import json
import os
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"

FONT_DISPLAY = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    bg_start: str
    bg_end: str
    surface: str
    border: str
    border_opacity: str
    hairline: str
    hairline_opacity: str
    grid_color: str
    grid_opacity: str
    text_primary: str
    text_secondary: str
    text_muted: str
    accent_cyan: str
    accent_amber: str
    accent_emerald: str
    accent_indigo: str
    pill_bg: str
    pill_border: str
    emblem_muted: str


THEMES: dict[str, Theme] = {
    "dark": Theme(
        name="dark",
        bg_start="#06090F",
        bg_end="#0B111C",
        surface="#0E1624",
        border="#38BDF8",
        border_opacity="0.22",
        hairline="#94A3B8",
        hairline_opacity="0.14",
        grid_color="#38BDF8",
        grid_opacity="0.055",
        text_primary="#F1F5F9",
        text_secondary="#94A3B8",
        text_muted="#64748B",
        accent_cyan="#22D3EE",
        accent_amber="#F59E0B",
        accent_emerald="#10B981",
        accent_indigo="#818CF8",
        pill_bg="#0F172A",
        pill_border="#1E293B",
        emblem_muted="#1E293B",
    ),
    "light": Theme(
        name="light",
        bg_start="#F8FAFC",
        bg_end="#EFF4F9",
        surface="#FFFFFF",
        border="#0284C7",
        border_opacity="0.22",
        hairline="#94A3B8",
        hairline_opacity="0.24",
        grid_color="#0284C7",
        grid_opacity="0.06",
        text_primary="#0F172A",
        text_secondary="#475569",
        text_muted="#64748B",
        accent_cyan="#0284C7",
        accent_amber="#D97706",
        accent_emerald="#059669",
        accent_indigo="#4F46E5",
        pill_bg="#FFFFFF",
        pill_border="#CBD5E1",
        emblem_muted="#CBD5E1",
    ),
}


@dataclass(frozen=True)
class ProjectCard:
    slug: str
    repo: str
    code: str
    category: str
    title: str
    line1: str
    line2: str
    tags: tuple[str, ...]
    emblem: str
    accent_attr: str = "accent_cyan"


FEATURED_PROJECTS: tuple[ProjectCard, ...] = (
    ProjectCard(
        slug="card-01-konstitutsiya",
        repo="KONSTITUTSIYA-AI-",
        code="SYS-01",
        category="LEGAL AI AGENT",
        title="Konstitutsiya AI",
        line1="100% offline legal AI agent grounded in the 2026",
        line2="official Constitution of Uzbekistan with deterministic citations.",
        tags=("Python", "Offline RAG", "Legal AI"),
        emblem="neural",
        accent_attr="accent_cyan",
    ),
    ProjectCard(
        slug="card-02-netwatch",
        repo="NetWatch",
        code="SYS-02",
        category="ML CYBERSECURITY",
        title="NetWatch Shield",
        line1="Real-time phishing URL detector using 4 ML models,",
        line2="FastAPI inference, and a bilingual UZ/EN Chrome Extension.",
        tags=("Python", "XGBoost", "FastAPI", "MV3"),
        emblem="radar",
        accent_attr="accent_emerald",
    ),
    ProjectCard(
        slug="card-03-guestpulse",
        repo="GuestPulse",
        code="SYS-03",
        category="UZBEK NLP ANALYTICS",
        title="GuestPulse AI",
        line1="Uzbek customer review sentiment & business-aspect",
        line2="analytics engine with interactive KPI dashboard.",
        tags=("Python", "NLP", "TF-IDF", "FastAPI"),
        emblem="equalizer",
        accent_attr="accent_amber",
    ),
    ProjectCard(
        slug="card-04-ditroidshop",
        repo="ditroidshop",
        code="SYS-04",
        category="FULL-STACK COMMERCE",
        title="DitroidShop",
        line1="Multi-game direct top-up platform with double-entry",
        line2="ledger, transactional outbox & Click/Payme integration.",
        tags=("Next.js", "TypeScript", "Three.js", "Express"),
        emblem="ledger",
        accent_attr="accent_cyan",
    ),
    ProjectCard(
        slug="card-05-antigravity",
        repo="antigravity-dynamic-skills",
        code="SYS-05",
        category="AI DEV TOOLING",
        title="Antigravity Skills",
        line1="Local AI skill library engineered for on-demand lookup",
        line2="and automated PowerShell synchronization workflows.",
        tags=("PowerShell", "JavaScript", "AI Tooling"),
        emblem="orbit",
        accent_attr="accent_indigo",
    ),
    ProjectCard(
        slug="card-06-voxellord",
        repo="my-game",
        code="SYS-06",
        category="3D VOXEL ENGINE",
        title="Voxel Lord: Feudal Realm",
        line1="Procedural 3D voxel sandbox and colony simulation",
        line2="prototype exploring emergent world systems.",
        tags=("Godot", "GDScript", "Python", "3D"),
        emblem="voxel",
        accent_attr="accent_amber",
    ),
)


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def _corner_marks(w: int, h: int, color: str, opacity: str = "0.55") -> str:
    """Crisp aerospace blueprint registration crosshairs in the 4 corners."""
    m = 14
    s = 6
    return f"""  <g stroke="{color}" stroke-width="1.2" stroke-opacity="{opacity}" fill="none">
    <path d="M{m} {m+s} L{m} {m} L{m+s} {m}"/>
    <path d="M{w-m-s} {m} L{w-m} {m} L{w-m} {m+s}"/>
    <path d="M{m} {h-m-s} L{m} {h-m} L{m+s} {h-m}"/>
    <path d="M{w-m-s} {h-m} L{w-m} {h-m} L{w-m} {h-m-s}"/>
  </g>"""


def fetch_repo_stats(username: str, token: str) -> dict[str, dict[str, Any]]:
    """Fetch live stars and primary language for featured repositories (best-effort)."""
    if not token:
        return {}
    url = f"https://api.github.com/users/{username}/repos?per_page=100&type=owner"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"profile-svg-generator/{username}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
        return {
            r["name"]: {
                "stars": int(r.get("stargazers_count", 0)),
                "language": r.get("language") or "",
            }
            for r in repos
            if isinstance(r, dict) and r.get("name")
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return {}


def render_hero_svg(theme: Theme) -> str:
    """Render the animated Kinetic Observatory Hero Banner (1200x360)."""
    w, h = 1200, 360
    corners = _corner_marks(w, h, theme.accent_cyan, "0.6")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="hero-title hero-desc">
  <title id="hero-title">Dilmurod Muhsinjonov — Kinetic Observatory</title>
  <desc id="hero-desc">Software, AI agents, ML cybersecurity, full-stack systems, and 3D creative engineering from Tashkent, Uzbekistan.</desc>
  <defs>
    <linearGradient id="heroBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
    <linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.accent_cyan}"/>
      <stop offset="55%" stop-color="{theme.accent_amber}"/>
      <stop offset="100%" stop-color="{theme.accent_cyan}"/>
    </linearGradient>
    <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{theme.accent_cyan}" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="{theme.accent_amber}" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="{theme.accent_cyan}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="scanGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.accent_cyan}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{theme.accent_cyan}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{theme.accent_cyan}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="bpGrid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{theme.grid_color}" stroke-opacity="{theme.grid_opacity}" stroke-width="1"/>
    </pattern>
    <clipPath id="heroClip">
      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12"/>
    </clipPath>
  </defs>

  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.12; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.95; transform: scale(1); }} 50% {{ opacity: 0.35; transform: scale(0.85); }} }}
    @keyframes dashFlow {{ from {{ stroke-dashoffset: 48; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes scanMove {{ 0% {{ transform: translateX(-180px); }} 100% {{ transform: translateX(1320px); }} }}
    @keyframes floatY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-5px); }} }}
    .cursor {{ animation: blink 1.1s infinite; }}
    .live-dot {{ animation: pulse 2.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .flow-line {{ stroke-dasharray: 6 6; animation: dashFlow 2.6s linear infinite; }}
    .scan-beam {{ animation: scanMove 9s linear infinite; }}
    .float-node {{ animation: floatY 4.5s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#heroClip)">
    <!-- Background & Blueprint Grid -->
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#heroBg)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#bpGrid)"/>

    <!-- Subtle Radar Scan Beam -->
    <rect class="scan-beam" x="0" y="0" width="140" height="{h}" fill="url(#scanGrad)"/>

    <!-- Ambient Core Glow behind Astrolabe -->
    <circle cx="955" cy="186" r="158" fill="url(#coreGlow)"/>

    <!-- Top Telemetry Bar -->
    <circle class="live-dot" cx="44" cy="34" r="4.5" fill="{theme.accent_emerald}"/>
    <text x="58" y="38" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="1.8" fill="{theme.accent_emerald}">ONLINE</text>
    <text x="122" y="38" font-family="{FONT_MONO}" font-size="11" font-weight="500" letter-spacing="1.6" fill="{theme.text_muted}">// TASHKENT · 41.2995&#176; N, 69.2401&#176; E</text>

    <text x="1156" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="500" letter-spacing="1.8" fill="{theme.text_muted}">OBSERVATORY.HUD // TIU · IS</text>
    <line x1="36" y1="54" x2="1164" y2="54" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}"/>

    <!-- Left Typography Stage -->
    <rect x="44" y="88" width="22" height="2" rx="1" fill="{theme.accent_amber}"/>
    <text x="76" y="93" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="2.4" fill="{theme.accent_amber}">AI AGENTS · FULL-STACK SYSTEMS · 3D &amp; ML</text>

    <text x="42" y="162" font-family="{FONT_DISPLAY}" font-size="60" font-weight="800" letter-spacing="-1.6" fill="{theme.text_primary}">DILMUROD</text>
    <text x="42" y="222" font-family="{FONT_DISPLAY}" font-size="56" font-weight="800" letter-spacing="-1.4" fill="url(#nameGrad)">MUHSINJONOV</text>

    <!-- Terminal Subtitle with Blinking Cursor -->
    <text x="44" y="266" font-family="{FONT_MONO}" font-size="14" font-weight="500" fill="{theme.text_secondary}">&gt; Engineering deliberate software, local AI &amp; interactive worlds</text>
    <rect class="cursor" x="546" y="253" width="9" height="16" rx="1.5" fill="{theme.accent_cyan}"/>

    <!-- Bottom Coordinate Badges -->
    <g transform="translate(44, 294)">
      <rect x="0" y="0" width="144" height="30" rx="6" fill="{theme.pill_bg}" stroke="{theme.pill_border}"/>
      <circle cx="16" cy="15" r="3" fill="{theme.accent_cyan}"/>
      <text x="28" y="19" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{theme.text_secondary}">BUILDER MODE</text>

      <rect x="156" y="0" width="166" height="30" rx="6" fill="{theme.pill_bg}" stroke="{theme.pill_border}"/>
      <circle cx="172" cy="15" r="3" fill="{theme.accent_amber}"/>
      <text x="184" y="19" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{theme.text_secondary}">OFFLINE-FIRST AI</text>

      <rect x="334" y="0" width="168" height="30" rx="6" fill="{theme.pill_bg}" stroke="{theme.pill_border}"/>
      <circle cx="350" cy="15" r="3" fill="{theme.accent_emerald}"/>
      <text x="362" y="19" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{theme.text_secondary}">OPEN TO COLLAB</text>
    </g>

    <!-- Vertical Divider -->
    <line x1="736" y1="74" x2="736" y2="332" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}" stroke-dasharray="3 5"/>

    <!-- Right Stage: Kinetic Orbital Astrolabe -->
    <g transform="translate(955, 194)">
      <!-- Static Crosshair Axes -->
      <line x1="-152" y1="0" x2="152" y2="0" stroke="{theme.hairline}" stroke-opacity="0.22"/>
      <line x1="0" y1="-132" x2="0" y2="132" stroke="{theme.hairline}" stroke-opacity="0.22"/>

      <!-- Outer Slow Rotating Ring -->
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="36s" repeatCount="indefinite"/>
        <circle cx="0" cy="0" r="118" fill="none" stroke="{theme.accent_cyan}" stroke-opacity="0.32" stroke-width="1.2" stroke-dasharray="10 8 2 8"/>
        <circle cx="118" cy="0" r="4.5" fill="{theme.accent_cyan}"/>
        <circle cx="-118" cy="0" r="3" fill="{theme.accent_amber}"/>
      </g>

      <!-- Middle Counter-Rotating Ring -->
      <g>
        <animateTransform attributeName="transform" type="rotate" from="360 0 0" to="0 0 0" dur="22s" repeatCount="indefinite"/>
        <circle cx="0" cy="0" r="84" fill="none" stroke="{theme.accent_amber}" stroke-opacity="0.45" stroke-width="1.3" stroke-dasharray="28 14"/>
        <circle cx="0" cy="-84" r="4" fill="{theme.accent_amber}"/>
        <circle cx="0" cy="84" r="3" fill="{theme.accent_emerald}"/>
      </g>

      <!-- Tilted Elliptical Gyroscope Rings -->
      <g transform="rotate(-24)">
        <ellipse cx="0" cy="0" rx="104" ry="40" fill="none" stroke="{theme.accent_cyan}" stroke-opacity="0.45" stroke-width="1.1" class="flow-line"/>
      </g>
      <g transform="rotate(32)">
        <ellipse cx="0" cy="0" rx="96" ry="34" fill="none" stroke="{theme.accent_indigo}" stroke-opacity="0.4" stroke-width="1.1"/>
      </g>

      <!-- Inner Geometric Core -->
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="16s" repeatCount="indefinite"/>
        <polygon points="0,-38 33,-19 33,19 0,38 -33,19 -33,-19" fill="{theme.surface}" fill-opacity="0.82" stroke="{theme.accent_cyan}" stroke-width="1.4"/>
      </g>
      <circle cx="0" cy="0" r="14" fill="{theme.accent_cyan}" fill-opacity="0.18" stroke="{theme.accent_cyan}" stroke-width="1.4"/>
      <circle class="live-dot" cx="0" cy="0" r="5" fill="{theme.accent_amber}"/>

      <!-- 4 Domain Telemetry Callouts -->
      <g class="float-node">
        <rect x="-164" y="-92" width="52" height="22" rx="5" fill="{theme.pill_bg}" stroke="{theme.accent_cyan}" stroke-opacity="0.5"/>
        <text x="-138" y="-77" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{theme.accent_cyan}">AI</text>
        <line x1="-112" y1="-81" x2="-74" y2="-56" stroke="{theme.accent_cyan}" stroke-opacity="0.38" stroke-dasharray="3 3"/>
      </g>

      <g class="float-node">
        <rect x="112" y="-92" width="56" height="22" rx="5" fill="{theme.pill_bg}" stroke="{theme.accent_emerald}" stroke-opacity="0.5"/>
        <text x="140" y="-77" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{theme.accent_emerald}">ML</text>
        <line x1="112" y1="-81" x2="74" y2="-56" stroke="{theme.accent_emerald}" stroke-opacity="0.38" stroke-dasharray="3 3"/>
      </g>

      <g class="float-node">
        <rect x="-168" y="72" width="58" height="22" rx="5" fill="{theme.pill_bg}" stroke="{theme.accent_indigo}" stroke-opacity="0.5"/>
        <text x="-139" y="87" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{theme.accent_indigo}">WEB</text>
        <line x1="-110" y1="83" x2="-74" y2="56" stroke="{theme.accent_indigo}" stroke-opacity="0.38" stroke-dasharray="3 3"/>
      </g>

      <g class="float-node">
        <rect x="112" y="72" width="56" height="22" rx="5" fill="{theme.pill_bg}" stroke="{theme.accent_amber}" stroke-opacity="0.5"/>
        <text x="140" y="87" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{theme.accent_amber}">3D</text>
        <line x1="112" y1="83" x2="74" y2="56" stroke="{theme.accent_amber}" stroke-opacity="0.38" stroke-dasharray="3 3"/>
      </g>
    </g>

{corners}
  </g>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="none" stroke="{theme.border}" stroke-opacity="{theme.border_opacity}"/>
</svg>
"""


def render_nav_pill_svg(label: str, tag: str, accent: str, theme: Theme, width: int = 166) -> str:
    """Render a sleek command-bar navigation pill."""
    h = 38
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img" aria-label="{_esc(label)}">
  <defs>
    <linearGradient id="pillBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.surface}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{width-1}" height="{h-1}" rx="8" fill="url(#pillBg)" stroke="{accent}" stroke-opacity="0.38"/>
  <circle cx="18" cy="19" r="3.5" fill="{accent}"/>
  <text x="31" y="23" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="{theme.text_primary}">{_esc(label)}</text>
  <text x="{width - 14}" y="22.5" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{accent}">{_esc(tag)}</text>
</svg>
"""


def render_section_header_svg(index: str, title: str, right_label: str, theme: Theme) -> str:
    """Render an architectural section divider header (1200x48)."""
    w, h = 1200, 48
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(index)} {_esc(title)}">
  <style>
    @keyframes blinkDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
    .dot {{ animation: blinkDot 2.4s ease-in-out infinite; }}
  </style>
  <line x1="0" y1="24" x2="1200" y2="24" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}"/>
  <rect x="0" y="6" width="380" height="36" rx="6" fill="{theme.bg_start}"/>
  <circle class="dot" cx="16" cy="24" r="3.5" fill="{theme.accent_cyan}"/>
  <text x="30" y="28" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="2" fill="{theme.accent_cyan}">{_esc(index)}</text>
  <text x="64" y="28" font-family="{FONT_MONO}" font-size="12" font-weight="600" letter-spacing="2" fill="{theme.text_primary}">// {_esc(title)}</text>

  <rect x="920" y="6" width="280" height="36" rx="6" fill="{theme.bg_start}"/>
  <text x="1194" y="28" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="500" letter-spacing="1.6" fill="{theme.text_muted}">{_esc(right_label)}</text>
</svg>
"""


def render_bento_focus_svg(theme: Theme) -> str:
    """Render 3-column animated Capabilities Bento (1200x220)."""
    w, h = 1200, 220
    corners = _corner_marks(w, h, theme.accent_cyan, "0.45")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Core Engineering Focus">
  <defs>
    <linearGradient id="bentoBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes pulseNode {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes barGrow {{ 0%, 100% {{ transform: scaleY(1); }} 50% {{ transform: scaleY(0.45); }} }}
    .p1 {{ animation: pulseNode 2.2s ease-in-out infinite; }}
    .p2 {{ animation: pulseNode 2.2s ease-in-out 0.7s infinite; }}
    .p3 {{ animation: pulseNode 2.2s ease-in-out 1.4s infinite; }}
    .b1 {{ animation: barGrow 2.0s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom; }}
    .b2 {{ animation: barGrow 2.0s ease-in-out 0.4s infinite; transform-box: fill-box; transform-origin: bottom; }}
    .b3 {{ animation: barGrow 2.0s ease-in-out 0.8s infinite; transform-box: fill-box; transform-origin: bottom; }}
  </style>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="url(#bentoBg)" stroke="{theme.border}" stroke-opacity="{theme.border_opacity}"/>
  <line x1="400" y1="22" x2="400" y2="{h-22}" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}"/>
  <line x1="800" y1="22" x2="800" y2="{h-22}" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}"/>

  <!-- Module 1: AI & ML Systems -->
  <g transform="translate(34, 30)">
    <text x="0" y="14" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.8" fill="{theme.accent_cyan}">01 // AI &amp; ML SYSTEMS</text>
    <text x="0" y="54" font-family="{FONT_DISPLAY}" font-size="22" font-weight="700" fill="{theme.text_primary}">Applied Intelligence</text>
    <text x="0" y="84" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">Offline legal RAG agents, Uzbek NLP</text>
    <text x="0" y="105" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">pipelines, and real-time ML classifiers.</text>
    <text x="0" y="150" font-family="{FONT_MONO}" font-size="11" fill="{theme.text_muted}">RAG · XGBoost · NLP · Local Agents</text>

    <!-- Animated Neural Micro-Diagram -->
    <g transform="translate(274, 4)">
      <line x1="8" y1="12" x2="36" y2="26" stroke="{theme.accent_cyan}" stroke-opacity="0.45" stroke-width="1.2"/>
      <line x1="8" y1="40" x2="36" y2="26" stroke="{theme.accent_cyan}" stroke-opacity="0.45" stroke-width="1.2"/>
      <line x1="36" y1="26" x2="62" y2="14" stroke="{theme.accent_amber}" stroke-opacity="0.55" stroke-width="1.2"/>
      <line x1="36" y1="26" x2="62" y2="38" stroke="{theme.accent_cyan}" stroke-opacity="0.45" stroke-width="1.2"/>
      <circle class="p1" cx="8" cy="12" r="4" fill="{theme.accent_cyan}"/>
      <circle class="p2" cx="8" cy="40" r="4" fill="{theme.accent_cyan}"/>
      <circle class="p3" cx="36" cy="26" r="5" fill="{theme.accent_amber}"/>
      <circle class="p1" cx="62" cy="14" r="3.5" fill="{theme.accent_emerald}"/>
      <circle class="p2" cx="62" cy="38" r="3.5" fill="{theme.accent_cyan}"/>
    </g>
  </g>

  <!-- Module 2: Full-Stack Architecture -->
  <g transform="translate(434, 30)">
    <text x="0" y="14" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.8" fill="{theme.accent_emerald}">02 // FULL-STACK SYSTEMS</text>
    <text x="0" y="54" font-family="{FONT_DISPLAY}" font-size="22" font-weight="700" fill="{theme.text_primary}">Resilient Platforms</text>
    <text x="0" y="84" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">Double-entry commerce ledgers, async</text>
    <text x="0" y="105" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">FastAPI backends &amp; campus systems.</text>
    <text x="0" y="150" font-family="{FONT_MONO}" font-size="11" fill="{theme.text_muted}">Next.js · FastAPI · PostgreSQL · Express</text>

    <!-- Animated Throughput Bars -->
    <g transform="translate(284, 8)">
      <rect class="b1" x="0" y="14" width="9" height="28" rx="2" fill="{theme.accent_emerald}" fill-opacity="0.7"/>
      <rect class="b2" x="15" y="4" width="9" height="38" rx="2" fill="{theme.accent_cyan}" fill-opacity="0.85"/>
      <rect class="b3" x="30" y="18" width="9" height="24" rx="2" fill="{theme.accent_amber}" fill-opacity="0.8"/>
      <rect class="b1" x="45" y="9" width="9" height="33" rx="2" fill="{theme.accent_emerald}"/>
    </g>
  </g>

  <!-- Module 3: 3D & Creative Tech -->
  <g transform="translate(834, 30)">
    <text x="0" y="14" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.8" fill="{theme.accent_amber}">03 // 3D &amp; AUTOMATION</text>
    <text x="0" y="54" font-family="{FONT_DISPLAY}" font-size="22" font-weight="700" fill="{theme.text_primary}">Creative Engineering</text>
    <text x="0" y="84" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">Godot voxel worlds, Three.js WebGL,</text>
    <text x="0" y="105" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">FFmpeg alpha video &amp; CLI tooling.</text>
    <text x="0" y="150" font-family="{FONT_MONO}" font-size="11" fill="{theme.text_muted}">Godot · Three.js · FFmpeg · PowerShell</text>

    <!-- Animated Rotating Wireframe Diamond/Cube -->
    <g transform="translate(310, 28)">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="18s" repeatCount="indefinite"/>
        <rect x="-16" y="-16" width="32" height="32" rx="3" fill="none" stroke="{theme.accent_amber}" stroke-width="1.4"/>
      </g>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="45 0 0" to="-315 0 0" dur="14s" repeatCount="indefinite"/>
        <rect x="-11" y="-11" width="22" height="22" rx="2" fill="none" stroke="{theme.accent_cyan}" stroke-width="1.2" stroke-opacity="0.75"/>
      </g>
      <circle cx="0" cy="0" r="3" fill="{theme.accent_amber}"/>
    </g>
  </g>

{corners}
</svg>
"""


def _render_card_emblem(kind: str, accent: str, theme: Theme) -> str:
    """Return a crisp, subtly animated geometric emblem positioned on the card's right side."""
    if kind == "neural":
        return f"""  <g transform="translate(492, 92)" opacity="0.88">
    <circle cx="0" cy="0" r="42" fill="none" stroke="{accent}" stroke-opacity="0.16" stroke-dasharray="4 4"/>
    <line x1="-22" y1="-16" x2="0" y2="0" stroke="{accent}" stroke-opacity="0.5" stroke-width="1.3"/>
    <line x1="-22" y1="18" x2="0" y2="0" stroke="{accent}" stroke-opacity="0.5" stroke-width="1.3"/>
    <line x1="24" y1="-14" x2="0" y2="0" stroke="{accent}" stroke-opacity="0.5" stroke-width="1.3"/>
    <line x1="24" y1="16" x2="0" y2="0" stroke="{accent}" stroke-opacity="0.5" stroke-width="1.3"/>
    <circle cx="-22" cy="-16" r="4.5" fill="{accent}"/>
    <circle cx="-22" cy="18" r="4" fill="{theme.accent_amber}"/>
    <circle cx="24" cy="-14" r="4" fill="{theme.accent_emerald}"/>
    <circle cx="24" cy="16" r="4.5" fill="{accent}"/>
    <circle cx="0" cy="0" r="7" fill="{theme.surface}" stroke="{accent}" stroke-width="2">
      <animate attributeName="r" values="6.5;8.5;6.5" dur="2.8s" repeatCount="indefinite"/>
    </circle>
  </g>"""

    if kind == "radar":
        return f"""  <g transform="translate(492, 92)" opacity="0.9">
    <circle cx="0" cy="0" r="38" fill="none" stroke="{accent}" stroke-opacity="0.22" stroke-width="1.2"/>
    <circle cx="0" cy="0" r="24" fill="none" stroke="{accent}" stroke-opacity="0.32" stroke-width="1.1"/>
    <circle cx="0" cy="0" r="10" fill="none" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.1"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="5.5s" repeatCount="indefinite"/>
      <line x1="0" y1="0" x2="0" y2="-38" stroke="{accent}" stroke-width="2"/>
      <path d="M0 0 L0 -38 A38 38 0 0 1 28 -25 Z" fill="{accent}" fill-opacity="0.16"/>
    </g>
    <circle cx="16" cy="-14" r="3" fill="{theme.accent_amber}">
      <animate attributeName="opacity" values="1;0.2;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="0" cy="0" r="3.5" fill="{accent}"/>
  </g>"""

    if kind == "equalizer":
        return f"""  <g transform="translate(458, 66)" opacity="0.9">
    <rect x="0" y="24" width="9" height="32" rx="2.5" fill="{accent}" fill-opacity="0.55">
      <animate attributeName="height" values="18;38;18" dur="2.1s" repeatCount="indefinite"/>
      <animate attributeName="y" values="38;18;38" dur="2.1s" repeatCount="indefinite"/>
    </rect>
    <rect x="15" y="10" width="9" height="46" rx="2.5" fill="{accent}">
      <animate attributeName="height" values="46;20;46" dur="2.4s" repeatCount="indefinite"/>
      <animate attributeName="y" values="10;36;10" dur="2.4s" repeatCount="indefinite"/>
    </rect>
    <rect x="30" y="18" width="9" height="38" rx="2.5" fill="{theme.accent_cyan}">
      <animate attributeName="height" values="26;48;26" dur="1.9s" repeatCount="indefinite"/>
      <animate attributeName="y" values="30;8;30" dur="1.9s" repeatCount="indefinite"/>
    </rect>
    <rect x="45" y="28" width="9" height="28" rx="2.5" fill="{accent}" fill-opacity="0.75">
      <animate attributeName="height" values="34;16;34" dur="2.6s" repeatCount="indefinite"/>
      <animate attributeName="y" values="22;40;22" dur="2.6s" repeatCount="indefinite"/>
    </rect>
    <rect x="60" y="16" width="9" height="40" rx="2.5" fill="{theme.accent_emerald}">
      <animate attributeName="height" values="20;42;20" dur="2.2s" repeatCount="indefinite"/>
      <animate attributeName="y" values="36;14;36" dur="2.2s" repeatCount="indefinite"/>
    </rect>
  </g>"""

    if kind == "ledger":
        return f"""  <g transform="translate(492, 92)" opacity="0.9">
    <rect x="-32" y="-26" width="26" height="18" rx="4" fill="{theme.surface}" stroke="{accent}" stroke-width="1.3"/>
    <rect x="6" y="-26" width="26" height="18" rx="4" fill="{theme.surface}" stroke="{theme.accent_amber}" stroke-width="1.3"/>
    <rect x="-14" y="10" width="28" height="18" rx="4" fill="{theme.surface}" stroke="{theme.accent_emerald}" stroke-width="1.3"/>
    <path d="M-6 -17 L6 -17 M-19 -8 L-19 19 L-14 19 M19 -8 L19 19 L14 19" fill="none" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.3" stroke-dasharray="3 3">
      <animate attributeName="stroke-dashoffset" from="12" to="0" dur="1.8s" repeatCount="indefinite"/>
    </path>
  </g>"""

    if kind == "orbit":
        return f"""  <g transform="translate(492, 92)" opacity="0.9">
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="12s" repeatCount="indefinite"/>
      <circle cx="0" cy="0" r="32" fill="none" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.3" stroke-dasharray="8 6"/>
      <circle cx="32" cy="0" r="4" fill="{accent}"/>
      <circle cx="-32" cy="0" r="3.5" fill="{theme.accent_cyan}"/>
    </g>
    <polygon points="0,-14 12,-7 12,7 0,14 -12,7 -12,-7" fill="{theme.surface}" stroke="{accent}" stroke-width="1.5"/>
    <circle cx="0" cy="0" r="3.5" fill="{theme.accent_amber}"/>
  </g>"""

    # voxel (isometric cube)
    return f"""  <g transform="translate(492, 92)" opacity="0.92">
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 -4; 0 4; 0 -4" dur="3.4s" repeatCount="indefinite"/>
      <polygon points="0,-30 28,-14 0,2 -28,-14" fill="{accent}" fill-opacity="0.22" stroke="{accent}" stroke-width="1.4"/>
      <polygon points="-28,-14 0,2 0,32 -28,16" fill="{theme.surface}" stroke="{accent}" stroke-opacity="0.7" stroke-width="1.3"/>
      <polygon points="28,-14 0,2 0,32 28,16" fill="{theme.accent_cyan}" fill-opacity="0.12" stroke="{accent}" stroke-opacity="0.85" stroke-width="1.3"/>
    </g>
  </g>"""


def render_project_card_svg(card: ProjectCard, theme: Theme, live_stats: dict[str, Any] | None) -> str:
    """Render a 588x216 animated project mission card."""
    w, h = 588, 216
    accent = getattr(theme, card.accent_attr)
    emblem = _render_card_emblem(card.emblem, accent, theme)
    stars = int((live_stats or {}).get("stars", 0))
    stat_badge = f"&#9733; {stars}" if stars > 0 else "ACTIVE"

    # Render tech pills neatly
    tag_svg_parts: list[str] = []
    cx = 28
    for tag in card.tags[:4]:
        tw = max(56, len(tag) * 7 + 20)
        tag_svg_parts.append(
            f'  <rect x="{cx}" y="168" width="{tw}" height="24" rx="5" fill="{theme.pill_bg}" stroke="{theme.pill_border}"/>\n'
            f'  <text x="{cx + tw / 2:.1f}" y="183.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="500" fill="{theme.text_secondary}">{_esc(tag)}</text>'
        )
        cx += tw + 8

    tags_block = "\n".join(tag_svg_parts)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(card.title)} — {_esc(card.category)}">
  <defs>
    <linearGradient id="cardBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="url(#cardBg)" stroke="{theme.border}" stroke-opacity="{theme.border_opacity}"/>
  <!-- Left Accent Bar -->
  <rect x="0.5" y="24" width="3" height="44" rx="1.5" fill="{accent}"/>

  <!-- Header Row -->
  <text x="28" y="34" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{accent}">{_esc(card.code)}</text>
  <text x="80" y="34" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="1.5" fill="{theme.text_muted}">// {_esc(card.category)}</text>

  <rect x="{w - 92}" y="18" width="66" height="22" rx="5" fill="{theme.pill_bg}" stroke="{accent}" stroke-opacity="0.4"/>
  <text x="{w - 59}" y="32.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{accent}">{stat_badge}</text>

  <!-- Title & Description -->
  <text x="28" y="74" font-family="{FONT_DISPLAY}" font-size="25" font-weight="700" letter-spacing="-0.4" fill="{theme.text_primary}">{_esc(card.title)}</text>
  <text x="28" y="106" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">{_esc(card.line1)}</text>
  <text x="28" y="126" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">{_esc(card.line2)}</text>

  <!-- Animated Vector Emblem -->
{emblem}

  <!-- Divider & Tags -->
  <line x1="28" y1="152" x2="{w - 28}" y2="152" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}"/>
{tags_block}
  <text x="{w - 28}" y="184" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{accent}">INSPECT &#8599;</text>
</svg>
"""


def render_stack_svg(theme: Theme) -> str:
    """Render the Architectural Core Stack Matrix (1200x216)."""
    w, h = 1200, 216
    corners = _corner_marks(w, h, theme.accent_amber, "0.45")

    columns = [
        ("LANGUAGES", theme.accent_cyan, [("Python", True), ("TypeScript", True), ("JavaScript", False), ("SQL", False), ("PowerShell", False), ("GDScript", False)]),
        ("AI &amp; DATA", theme.accent_emerald, [("RAG Agents", True), ("Scikit-Learn", False), ("XGBoost", False), ("NLP / TF-IDF", False), ("Jupyter", False)]),
        ("WEB &amp; SYSTEMS", theme.accent_indigo, [("Next.js", True), ("FastAPI", True), ("React", False), ("Node.js", False), ("Express", False), ("PostgreSQL", True)]),
        ("3D &amp; TOOLING", theme.accent_amber, [("Three.js", True), ("Godot", False), ("FFmpeg", False), ("Docker", False), ("GitHub Actions", False)]),
    ]

    col_blocks: list[str] = []
    col_w = 290
    for c_idx, (title, accent, items) in enumerate(columns):
        base_x = 34 + c_idx * col_w
        if c_idx > 0:
            col_blocks.append(
                f'  <line x1="{base_x - 16}" y1="24" x2="{base_x - 16}" y2="{h - 24}" stroke="{theme.hairline}" stroke-opacity="{theme.hairline_opacity}"/>'
            )
        col_blocks.append(
            f'  <rect x="{base_x}" y="30" width="8" height="8" rx="2" fill="{accent}"/>\n'
            f'  <text x="{base_x + 16}" y="38" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.8" fill="{theme.text_secondary}">{title}</text>'
        )
        cx, cy = base_x, 62
        max_x = base_x + col_w - 30
        for label, is_primary in items:
            pw = max(66, len(label) * 7 + (28 if is_primary else 20))
            if cx + pw > max_x:
                cx = base_x
                cy += 38
            stroke = accent if is_primary else theme.pill_border
            stroke_op = "0.55" if is_primary else "1"
            txt_color = theme.text_primary if is_primary else theme.text_secondary
            dot = f'<circle cx="{cx + 12}" cy="{cy + 14}" r="3" fill="{accent}"/>' if is_primary else ""
            tx = cx + (22 if is_primary else 12)
            col_blocks.append(
                f'  <rect x="{cx}" y="{cy}" width="{pw}" height="28" rx="6" fill="{theme.pill_bg}" stroke="{stroke}" stroke-opacity="{stroke_op}"/>\n'
                f'  {dot}\n'
                f'  <text x="{tx}" y="{cy + 18}" font-family="{FONT_MONO}" font-size="11.5" font-weight="{"600" if is_primary else "500"}" fill="{txt_color}">{_esc(label)}</text>'
            )
            cx += pw + 8

    body = "\n".join(col_blocks)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Core Engineering Stack">
  <defs>
    <linearGradient id="stackBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="url(#stackBg)" stroke="{theme.border}" stroke-opacity="{theme.border_opacity}"/>
{body}
{corners}
</svg>
"""


def render_footer_svg(theme: Theme) -> str:
    """Render an animated telemetry waveform footer (1200x76)."""
    w, h = 1200, 76
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Footer — Tashkent, Uzbekistan">
  <defs>
    <linearGradient id="footBg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="50%" stop-color="{theme.surface}"/>
      <stop offset="100%" stop-color="{theme.bg_start}"/>
    </linearGradient>
    <linearGradient id="waveGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.accent_cyan}" stop-opacity="0.1"/>
      <stop offset="50%" stop-color="{theme.accent_cyan}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{theme.accent_amber}" stop-opacity="0.1"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes waveFlow {{ from {{ stroke-dashoffset: 240; }} to {{ stroke-dashoffset: 0; }} }}
    .wave {{ stroke-dasharray: 60 180; animation: waveFlow 4.2s linear infinite; }}
  </style>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="url(#footBg)" stroke="{theme.border}" stroke-opacity="{theme.border_opacity}"/>

  <!-- Subtle Animated Telemetry Pulse Line -->
  <path d="M 36 38 L 430 38 L 444 24 L 456 52 L 468 30 L 478 38 L 722 38 L 734 26 L 746 50 L 758 38 L 1164 38"
        fill="none" stroke="{theme.hairline}" stroke-opacity="0.22" stroke-width="1.2"/>
  <path class="wave" d="M 36 38 L 430 38 L 444 24 L 456 52 L 468 30 L 478 38 L 722 38 L 734 26 L 746 50 L 758 38 L 1164 38"
        fill="none" stroke="url(#waveGrad)" stroke-width="1.8" stroke-linecap="round"/>

  <rect x="34" y="24" width="380" height="28" rx="4" fill="{theme.bg_start}" fill-opacity="0.85"/>
  <circle cx="48" cy="38" r="3.5" fill="{theme.accent_amber}"/>
  <text x="62" y="42" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{theme.text_primary}">CRAFTING SYSTEMS THAT STAND OUT.</text>

  <rect x="816" y="24" width="350" height="28" rx="4" fill="{theme.bg_start}" fill-opacity="0.85"/>
  <text x="1156" y="42" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="500" letter-spacing="1.4" fill="{theme.text_muted}">TASHKENT, UZ · 41.2995&#176; N · 69.2401&#176; E</text>
</svg>
"""


def write_and_validate(path: Path, svg_content: str) -> None:
    path.write_text(svg_content, encoding="utf-8", newline="\n")
    ET.parse(path)


def main() -> int:
    username = os.environ.get("GITHUB_USERNAME", "dilmurodmuxsinjonov").strip()
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    repo_stats = fetch_repo_stats(username, token)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    generated = 0

    for theme_key, theme in THEMES.items():
        write_and_validate(ASSETS_DIR / f"hero-{theme_key}.svg", render_hero_svg(theme))
        write_and_validate(ASSETS_DIR / f"bento-focus-{theme_key}.svg", render_bento_focus_svg(theme))
        write_and_validate(
            ASSETS_DIR / f"header-work-{theme_key}.svg",
            render_section_header_svg("02", "SHIPPED SYSTEMS & LABS", "6 FEATURED MISSIONS", theme),
        )
        write_and_validate(
            ASSETS_DIR / f"header-telemetry-{theme_key}.svg",
            render_section_header_svg("03", "LIVE ENGINEERING TELEMETRY", "AUTO-SYNCED DAILY", theme),
        )
        write_and_validate(
            ASSETS_DIR / f"header-stack-{theme_key}.svg",
            render_section_header_svg("04", "CORE TOOLCHAIN MATRIX", "PRODUCTION STACK", theme),
        )
        write_and_validate(ASSETS_DIR / f"stack-{theme_key}.svg", render_stack_svg(theme))
        write_and_validate(ASSETS_DIR / f"footer-{theme_key}.svg", render_footer_svg(theme))

        nav_items = [
            ("nav-github", "GITHUB", "@DM", theme.accent_cyan, 152),
            ("nav-telegram", "TELEGRAM", "MSG", theme.accent_amber, 166),
            ("nav-linkedin", "LINKEDIN", "IN", theme.accent_indigo, 162),
            ("nav-web", "LIVE SITE", "UZ", theme.accent_emerald, 164),
        ]
        for slug, label, tag, accent, width in nav_items:
            write_and_validate(
                ASSETS_DIR / f"{slug}-{theme_key}.svg",
                render_nav_pill_svg(label, tag, accent, theme, width),
            )

        for card in FEATURED_PROJECTS:
            write_and_validate(
                ASSETS_DIR / f"{card.slug}-{theme_key}.svg",
                render_project_card_svg(card, theme, repo_stats.get(card.repo)),
            )

        generated += 17

    print(f"Generated and XML-validated {generated} animated profile SVGs for {username}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
