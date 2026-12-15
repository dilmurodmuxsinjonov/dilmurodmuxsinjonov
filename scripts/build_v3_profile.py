"""Cosmic Glassmorphism Developer Portfolio v3 — Pure Procedural SVG Generator.

100% Python 3 stdlib, ZERO pasted raster images. Every cosmic nebula, crescent
moon, swirling vortex, isometric 3D project stage, capability card, tech icon
tile, and twilight mountain horizon is handcrafted procedural animated SVG.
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
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    bg_deep: str
    bg_card: str
    bg_card2: str
    border: str
    border_op: str
    hairline: str
    text_primary: str
    text_secondary: str
    text_muted: str
    gold: str
    gold_light: str
    teal: str
    cyan: str
    violet: str
    pill_bg: str
    pill_border: str


THEMES: dict[str, Theme] = {
    "dark": Theme(
        name="dark",
        bg_deep="#0A111F",
        bg_card="#0E1729",
        bg_card2="#132038",
        border="#94A3B8",
        border_op="0.22",
        hairline="#94A3B8",
        text_primary="#F8FAFC",
        text_secondary="#CBD5E1",
        text_muted="#7E92AE",
        gold="#EAB95D",
        gold_light="#FDE68A",
        teal="#2DD4BF",
        cyan="#38BDF8",
        violet="#A78BFA",
        pill_bg="#14223B",
        pill_border="#2A3E61",
    ),
    "light": Theme(
        name="light",
        bg_deep="#F4F6FA",
        bg_card="#FFFFFF",
        bg_card2="#F1F5FB",
        border="#94A3B8",
        border_op="0.35",
        hairline="#CBD5E1",
        text_primary="#0F172A",
        text_secondary="#334155",
        text_muted="#64748B",
        gold="#C5881E",
        gold_light="#EAB95D",
        teal="#0D9488",
        cyan="#0284C7",
        violet="#7C3AED",
        pill_bg="#F1F5F9",
        pill_border="#CBD5E1",
    ),
}


@dataclass(frozen=True)
class ProjectSpec:
    slug: str
    repo: str
    badge: str
    title: str
    line1: str
    line2: str
    tags: tuple[str, ...]
    art: str
    glow: str
    accent_attr: str


PROJECTS: tuple[ProjectSpec, ...] = (
    ProjectSpec(
        slug="v3-card-01",
        repo="NetWatch",
        badge="Featured",
        title="NetWatch Shield",
        line1="Real-time ML phishing URL detector with",
        line2="FastAPI & bilingual UZ/EN Chrome Extension.",
        tags=("Python", "FastAPI", "XGBoost"),
        art="dashboard",
        glow="#7C3AED",
        accent_attr="violet",
    ),
    ProjectSpec(
        slug="v3-card-02",
        repo="KONSTITUTSIYA-AI-",
        badge="AI",
        title="Konstitutsiya AI",
        line1="100% offline legal AI agent grounded in the",
        line2="2026 official Constitution of Uzbekistan.",
        tags=("Python", "Offline RAG", "Legal AI"),
        art="holocube",
        glow="#14B8A6",
        accent_attr="teal",
    ),
    ProjectSpec(
        slug="v3-card-03",
        repo="ditroidshop",
        badge="&lt;/&gt;",
        title="DitroidShop",
        line1="Multi-game direct top-up commerce platform",
        line2="with double-entry ledger & Click/Payme.",
        tags=("Next.js", "TypeScript", "Three.js"),
        art="commerce",
        glow="#D97706",
        accent_attr="gold",
    ),
    ProjectSpec(
        slug="v3-card-04",
        repo="GuestPulse",
        badge="NLP",
        title="GuestPulse AI",
        line1="Uzbek customer review sentiment & business",
        line2="aspect analytics engine with live KPIs.",
        tags=("Python", "NLP", "FastAPI"),
        art="waveform",
        glow="#6366F1",
        accent_attr="violet",
    ),
    ProjectSpec(
        slug="v3-card-05",
        repo="my-game",
        badge="3D",
        title="Voxel Lord: Feudal Realm",
        line1="Procedural 3D voxel sandbox and colony",
        line2="simulation prototype built with Godot.",
        tags=("Godot", "GDScript", "Python"),
        art="layers",
        glow="#06B6D4",
        accent_attr="cyan",
    ),
    ProjectSpec(
        slug="v3-card-06",
        repo="antigravity-dynamic-skills",
        badge="CLI",
        title="Antigravity Skills",
        line1="Local AI skill library with on-demand lookup",
        line2="and PowerShell synchronization workflows.",
        tags=("PowerShell", "JavaScript", "AI"),
        art="blocks",
        glow="#EAB95D",
        accent_attr="gold",
    ),
)


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def fetch_profile_stats(username: str, token: str) -> tuple[int, int, dict[str, dict[str, Any]]]:
    """Return (public_repos, total_contributions_estimate, repo_map)."""
    if not token:
        return 26, 1480, {}
    repo_map: dict[str, dict[str, Any]] = {}
    public_repos = 26
    total_contribs = 1480
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar { totalContributions }
        }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
          totalCount
          nodes {
            name
            stargazerCount
            forkCount
            primaryLanguage { name }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"v3-portfolio-generator/{username}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        user = (data.get("data") or {}).get("user") or {}
        total_contribs = int(
            ((user.get("contributionsCollection") or {}).get("contributionCalendar") or {}).get("totalContributions", 1480)
        )
        repos = user.get("repositories") or {}
        public_repos = int(repos.get("totalCount", 26))
        for n in repos.get("nodes") or []:
            if isinstance(n, dict) and n.get("name"):
                repo_map[n["name"]] = {
                    "stars": int(n.get("stargazerCount", 0)),
                    "forks": int(n.get("forkCount", 0)),
                    "lang": ((n.get("primaryLanguage") or {}).get("name") or ""),
                }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        pass
    return public_repos, total_contribs, repo_map


def render_hero_svg(theme: Theme, public_repos: int, total_contribs: int) -> str:
    w, h = 1200, 356
    contrib_k = f"{total_contribs / 1000:.1f}K+" if total_contribs >= 1000 else str(total_contribs)
    bg_a = "#09101E" if theme.name == "dark" else "#F2F5FA"
    bg_b = "#111D35" if theme.name == "dark" else "#E6EEF8"
    nebula_op = "1" if theme.name == "dark" else "0.55"
    stat_bg = "#0C1526" if theme.name == "dark" else "#FFFFFF"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="ht hd">
  <title id="ht">Dilmurod Muhsinjonov — Developer Portfolio</title>
  <desc id="hd">Cosmic navy and warm gold developer portfolio hero with procedural animated swirling starlight nebula.</desc>
  <defs>
    <clipPath id="hc"><rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16"/></clipPath>
    <linearGradient id="heroBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg_a}"/>
      <stop offset="55%" stop-color="{bg_b}"/>
      <stop offset="100%" stop-color="{bg_a}"/>
    </linearGradient>
    <linearGradient id="goldBtn" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#E5B254"/>
      <stop offset="100%" stop-color="#F6D17A"/>
    </linearGradient>
    <radialGradient id="vortexCore" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFF4C2" stop-opacity="0.92"/>
      <stop offset="28%" stop-color="#F5B841" stop-opacity="0.62"/>
      <stop offset="60%" stop-color="#2563EB" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#0A111F" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nebulaBlue" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.45"/>
      <stop offset="55%" stop-color="#1D4ED8" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#0A111F" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="moonAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FDE68A" stop-opacity="0.7"/>
      <stop offset="55%" stop-color="#EAB95D" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#EAB95D" stop-opacity="0"/>
    </radialGradient>
    <filter id="softBlur" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="24"/>
    </filter>
    <filter id="glowSm" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="5"/>
    </filter>
  </defs>

  <style>
    @keyframes swirlFlow {{ from {{ stroke-dashoffset: 320; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes swirlRev {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: 260; }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.25; transform: scale(0.7); }} }}
    @keyframes pulseAura {{ 0%, 100% {{ opacity: 0.72; transform: scale(0.95); }} 50% {{ opacity: 1; transform: scale(1.08); }} }}
    .sw1 {{ stroke-dasharray: 52 268; animation: swirlFlow 7.5s linear infinite; }}
    .sw2 {{ stroke-dasharray: 38 222; animation: swirlRev 9.2s linear infinite; }}
    .tw1 {{ animation: twinkle 3.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .tw2 {{ animation: twinkle 4.4s ease-in-out 1.2s infinite; transform-box: fill-box; transform-origin: center; }}
    .aura {{ animation: pulseAura 5.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  </style>

  <g clip-path="url(#hc)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#heroBg)"/>

    <!-- Procedural Cosmic Starry Vortex & Nebula (Right Stage — 100% Pure SVG) -->
    <g opacity="{nebula_op}">
      <ellipse cx="910" cy="140" rx="280" ry="165" fill="url(#nebulaBlue)" filter="url(#softBlur)"/>
      <ellipse cx="760" cy="215" rx="220" ry="125" fill="url(#nebulaBlue)" filter="url(#softBlur)"/>
      <circle class="aura" cx="895" cy="128" r="138" fill="url(#vortexCore)"/>

      <!-- Swirling Procedural Galaxy Arms -->
      <g transform="translate(895, 128)" fill="none" stroke-linecap="round">
        <g>
          <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="44s" repeatCount="indefinite"/>
          <path d="M 0 0 C 32 -28, 86 -18, 108 26 C 134 78, 92 146, 22 158" stroke="#F6D17A" stroke-opacity="0.52" stroke-width="3.2"/>
          <path d="M 0 0 C -36 26, -92 12, -112 -32 C -136 -86, -86 -142, -12 -152" stroke="#38BDF8" stroke-opacity="0.52" stroke-width="2.8"/>
          <path d="M 0 0 C 18 36, -14 88, -62 96 C -114 104, -158 56, -150 -8" stroke="#EAB95D" stroke-opacity="0.36" stroke-width="2.2"/>
          <circle cx="0" cy="0" r="52" stroke="#FDE68A" stroke-opacity="0.28" stroke-width="1.4" stroke-dasharray="12 10"/>
        </g>
        <circle cx="0" cy="0" r="18" fill="#FFF7D6" filter="url(#glowSm)"/>
        <circle cx="0" cy="0" r="8" fill="#FFFFFF"/>
      </g>

      <!-- Flowing Starlight Streams across the Sky -->
      <path class="sw1" d="M 540 242 C 675 170, 770 112, 895 128 C 1010 144, 1095 102, 1188 52" fill="none" stroke="#FDE68A" stroke-width="2.2" stroke-opacity="0.72"/>
      <path class="sw2" d="M 590 288 C 720 228, 840 190, 965 198 C 1068 205, 1140 165, 1196 122" fill="none" stroke="#38BDF8" stroke-width="1.8" stroke-opacity="0.62"/>
      <path class="sw1" d="M 655 76 C 755 34, 865 44, 965 86" fill="none" stroke="#EAB95D" stroke-width="1.5" stroke-opacity="0.55"/>

      <!-- Glowing Crescent Moon (Upper Right) -->
      <g transform="translate(1078, 62)">
        <circle class="aura" cx="0" cy="0" r="46" fill="url(#moonAura)"/>
        <path d="M 8 -18 A 18 18 0 1 0 8 18 A 13 13 0 1 1 8 -18 Z" fill="#FDE68A"/>
      </g>

      <!-- Procedural Mountain Horizon Silhouette at Bottom Right -->
      <path d="M 500 356 Q 640 288 780 318 T 1040 282 L 1200 248 L 1200 356 Z" fill="#0A1426" fill-opacity="0.88"/>
      <path d="M 620 356 Q 760 302 900 326 T 1200 278 L 1200 356 Z" fill="#0E1C36" fill-opacity="0.72"/>

      <!-- Twinkling Starfield -->
      <circle class="tw1" cx="628" cy="64" r="2.2" fill="#FFF7D6"/>
      <circle class="tw2" cx="712" cy="96" r="1.8" fill="#38BDF8"/>
      <circle class="tw1" cx="792" cy="52" r="2.4" fill="#FDE68A"/>
      <circle class="tw2" cx="988" cy="64" r="2.0" fill="#FFF7D6"/>
      <circle class="tw1" cx="1142" cy="118" r="2.3" fill="#FDE68A"/>
      <circle class="tw2" cx="1020" cy="212" r="1.8" fill="#38BDF8"/>
      <circle class="tw1" cx="668" cy="216" r="2.0" fill="#FDE68A"/>
    </g>

    <!-- Left Typography Stage -->
    <text x="52" y="54" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" letter-spacing="2.8" fill="{theme.text_muted}">DEVELOPER PORTFOLIO</text>
    <line x1="230" y1="50" x2="278" y2="50" stroke="{theme.gold}" stroke-opacity="0.55" stroke-width="1.2"/>

    <text x="48" y="122" font-family="{FONT_SERIF}" font-size="58" font-weight="400" letter-spacing="-0.8" fill="{theme.text_primary}">Dilmurod</text>
    <text x="50" y="182" font-family="{FONT_SERIF}" font-size="54" font-style="italic" font-weight="400" fill="{theme.gold}">Muhsinjonov</text>

    <text x="52" y="218" font-family="{FONT_SANS}" font-size="16" font-weight="500" fill="{theme.text_primary}">Software, AI &amp; Creative Systems Developer</text>
    <text x="52" y="244" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">Building modern products at the intersection of</text>
    <text x="52" y="263" font-family="{FONT_SANS}" font-size="13.5" fill="{theme.text_secondary}">technology, design and intelligent engineering.</text>

    <!-- Hero Pill Buttons -->
    <rect x="52" y="286" width="166" height="38" rx="19" fill="url(#goldBtn)"/>
    <text x="135" y="309.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#0B1220">View My Work  &#8594;</text>

    <rect x="230" y="286" width="182" height="38" rx="19" fill="{stat_bg}" fill-opacity="0.72" stroke="{theme.border}" stroke-opacity="0.45"/>
    <text x="321" y="309.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="500" fill="{theme.text_primary}">Tashkent  &#183;  TIU IS</text>

    <!-- Bottom-Right Frosted Glass Live Metrics Bar -->
    <rect x="812" y="274" width="346" height="54" rx="12" fill="{stat_bg}" fill-opacity="0.78" stroke="{theme.gold}" stroke-opacity="0.32"/>
    <line x1="924" y1="286" x2="924" y2="316" stroke="{theme.hairline}" stroke-opacity="0.22"/>
    <line x1="1034" y1="286" x2="1034" y2="316" stroke="{theme.hairline}" stroke-opacity="0.22"/>

    <text x="868" y="300" text-anchor="middle" font-family="{FONT_SANS}" font-size="17" font-weight="700" fill="{theme.text_primary}">{public_repos}+</text>
    <text x="868" y="317" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" fill="{theme.text_muted}">Repositories</text>

    <text x="979" y="300" text-anchor="middle" font-family="{FONT_SANS}" font-size="17" font-weight="700" fill="{theme.gold}">3+</text>
    <text x="979" y="317" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" fill="{theme.text_muted}">Years Coding</text>

    <text x="1096" y="300" text-anchor="middle" font-family="{FONT_SANS}" font-size="17" font-weight="700" fill="{theme.teal}">{contrib_k}</text>
    <text x="1096" y="317" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" fill="{theme.text_muted}">Contributions</text>
  </g>

  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" fill="none" stroke="{theme.gold}" stroke-opacity="0.36" stroke-width="1.2"/>
</svg>
"""


def _render_isometric_stage(kind: str, glow: str, accent: str) -> str:
    """Custom 100% procedural isometric 3D vector art stage inside each project card."""
    if kind == "dashboard":
        return f"""    <!-- Isometric Analytics Screen + Shield -->
    <g transform="translate(195, 76)">
      <g transform="skewX(-24) rotate(-8)">
        <rect x="-86" y="-44" width="172" height="92" rx="10" fill="#131D38" stroke="{accent}" stroke-opacity="0.65" stroke-width="1.4"/>
        <rect x="-74" y="-32" width="148" height="12" rx="3" fill="#1F2E54"/>
        <rect x="-74" y="-12" width="66" height="48" rx="5" fill="#182546" stroke="#38BDF8" stroke-opacity="0.35"/>
        <rect x="-64" y="16" width="9" height="14" rx="2" fill="#38BDF8"/>
        <rect x="-50" y="6" width="9" height="24" rx="2" fill="{accent}"/>
        <rect x="-36" y="-2" width="9" height="32" rx="2" fill="#EAB95D"/>
        <rect x="-22" y="12" width="9" height="18" rx="2" fill="#2DD4BF"/>
        <rect x="2" y="-12" width="72" height="20" rx="4" fill="#182546"/>
        <path d="M 10 2 L 26 -5 L 42 0 L 64 -8" fill="none" stroke="#2DD4BF" stroke-width="2" stroke-linecap="round"/>
        <rect x="2" y="14" width="72" height="22" rx="4" fill="#182546"/>
      </g>
      <circle cx="88" cy="-26" r="14" fill="{glow}" fill-opacity="0.28" stroke="{accent}" stroke-width="1.2">
        <animate attributeName="r" values="12;16;12" dur="3.4s" repeatCount="indefinite"/>
      </circle>
    </g>"""

    if kind == "holocube":
        return f"""    <!-- Glowing Holographic AI Codex Cube -->
    <g transform="translate(195, 76)">
      <ellipse cx="0" cy="40" rx="74" ry="18" fill="none" stroke="{accent}" stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="6 5">
        <animateTransform attributeName="transform" type="rotate" from="0 0 40" to="360 0 40" dur="22s" repeatCount="indefinite"/>
      </ellipse>
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 -4; 0 4; 0 -4" dur="3.8s" repeatCount="indefinite"/>
        <polygon points="0,-42 42,-18 0,6 -42,-18" fill="{accent}" fill-opacity="0.32" stroke="{accent}" stroke-width="1.5"/>
        <polygon points="-42,-18 0,6 0,48 -42,24" fill="#0F2C38" fill-opacity="0.88" stroke="{accent}" stroke-opacity="0.75" stroke-width="1.3"/>
        <polygon points="42,-18 0,6 0,48 42,24" fill="#164E63" fill-opacity="0.72" stroke="#EAB95D" stroke-opacity="0.8" stroke-width="1.3"/>
        <circle cx="0" cy="-18" r="7" fill="#FFF7D6"/>
      </g>
    </g>"""

    if kind == "commerce":
        return f"""    <!-- Isometric Floating Gold & Navy Commerce Cards -->
    <g transform="translate(195, 78)">
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 -3; 0 3; 0 -3" dur="4.2s" repeatCount="indefinite"/>
        <g transform="translate(-44, 6) skewX(-28) rotate(-10)">
          <rect x="-42" y="-26" width="84" height="54" rx="8" fill="#152238" stroke="#EAB95D" stroke-opacity="0.8" stroke-width="1.4"/>
          <rect x="-32" y="-14" width="22" height="14" rx="3" fill="#EAB95D"/>
          <line x1="-32" y1="12" x2="26" y2="12" stroke="#94A3B8" stroke-opacity="0.5" stroke-width="2"/>
        </g>
        <g transform="translate(46, -6) skewX(-28) rotate(-10)">
          <rect x="-48" y="-28" width="96" height="58" rx="8" fill="#2A2116" stroke="#FDE68A" stroke-opacity="0.88" stroke-width="1.5"/>
          <rect x="-36" y="-16" width="72" height="10" rx="3" fill="#EAB95D" fill-opacity="0.75"/>
          <rect x="-36" y="2" width="44" height="16" rx="4" fill="#14223B"/>
          <circle cx="24" cy="10" r="8" fill="#EAB95D"/>
        </g>
      </g>
    </g>"""

    if kind == "waveform":
        return f"""    <!-- Isometric NLP Sentiment Signal Prisms -->
    <g transform="translate(195, 78)">
      <path d="M -98 18 Q -50 -28 0 8 T 98 -12" fill="none" stroke="{accent}" stroke-width="2.4" stroke-opacity="0.82"/>
      <path d="M -98 26 Q -45 -8 10 22 T 98 4" fill="none" stroke="#38BDF8" stroke-width="1.6" stroke-opacity="0.55"/>
      <rect x="-64" y="-8" width="16" height="44" rx="4" fill="#1E294D" stroke="{accent}" stroke-width="1.3"/>
      <rect x="-34" y="-26" width="16" height="62" rx="4" fill="{accent}" fill-opacity="0.72"/>
      <rect x="-4" y="-16" width="16" height="52" rx="4" fill="#38BDF8" fill-opacity="0.78"/>
      <rect x="26" y="-32" width="16" height="68" rx="4" fill="#EAB95D" fill-opacity="0.85"/>
      <rect x="56" y="-10" width="16" height="46" rx="4" fill="#2DD4BF" fill-opacity="0.75"/>
    </g>"""

    if kind == "layers":
        return f"""    <!-- Stacked Floating Holographic Voxel Layers -->
    <g transform="translate(195, 80)">
      <polygon points="0,4 58,28 0,52 -58,28" fill="#0C2A3B" fill-opacity="0.85" stroke="#38BDF8" stroke-opacity="0.55" stroke-width="1.2"/>
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 -2; 0 3; 0 -2" dur="3.6s" repeatCount="indefinite"/>
        <polygon points="0,-16 54,6 0,28 -54,6" fill="#0E3B52" fill-opacity="0.88" stroke="#2DD4BF" stroke-opacity="0.8" stroke-width="1.3"/>
      </g>
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 -6; 0 1; 0 -6" dur="3.6s" repeatCount="indefinite"/>
        <polygon points="0,-42 48,-20 0,2 -48,-20" fill="#22D3EE" fill-opacity="0.34" stroke="#67E8F9" stroke-width="1.5"/>
        <circle cx="0" cy="-20" r="6" fill="#FFF7D6"/>
      </g>
    </g>"""

    # blocks (modular AI skill cube grid)
    return f"""    <!-- Modular Isometric Skill Cube -->
    <g transform="translate(195, 78)">
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 -3; 0 3; 0 -3" dur="4s" repeatCount="indefinite"/>
        <polygon points="0,-40 40,-20 0,0 -40,-20" fill="#EAB95D" fill-opacity="0.38" stroke="#FDE68A" stroke-width="1.4"/>
        <polygon points="-40,-20 0,0 0,44 -40,24" fill="#182848" stroke="#38BDF8" stroke-opacity="0.75" stroke-width="1.3"/>
        <polygon points="40,-20 0,0 0,44 40,24" fill="#22355C" stroke="#EAB95D" stroke-opacity="0.85" stroke-width="1.3"/>
        <line x1="-20" y1="-10" x2="-20" y2="34" stroke="#38BDF8" stroke-opacity="0.38"/>
        <line x1="20" y1="-10" x2="20" y2="34" stroke="#EAB95D" stroke-opacity="0.45"/>
        <line x1="-40" y1="2" x2="0" y2="22" stroke="#38BDF8" stroke-opacity="0.38"/>
        <line x1="40" y1="2" x2="0" y2="22" stroke="#EAB95D" stroke-opacity="0.45"/>
      </g>
    </g>"""


def render_project_card_svg(spec: ProjectSpec, theme: Theme, stats: dict[str, Any] | None) -> str:
    w, h = 390, 314
    accent = getattr(theme, spec.accent_attr)
    stage = _render_isometric_stage(spec.art, spec.glow, accent)
    stars = int((stats or {}).get("stars", 0))
    forks = int((stats or {}).get("forks", 0))
    lang = str((stats or {}).get("lang", "") or spec.tags[0])
    stage_bg = "#0C1526" if theme.name == "dark" else "#0F1D35"

    tags_svg: list[str] = []
    cx = 20
    for tag in spec.tags[:3]:
        tw = max(56, len(tag) * 7.2 + 20)
        tags_svg.append(
            f'  <rect x="{cx:.0f}" y="236" width="{tw:.0f}" height="24" rx="6" fill="{theme.pill_bg}" stroke="{theme.pill_border}"/>\n'
            f'  <text x="{cx + tw / 2:.1f}" y="252" text-anchor="middle" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="{theme.text_secondary}">{_esc(tag)}</text>'
        )
        cx += tw + 8
    tags_block = "\n".join(tags_svg)

    badge_w = max(44, len(spec.badge.replace("&lt;", "<").replace("&gt;", ">")) * 7 + 22)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(spec.title)}">
  <defs>
    <clipPath id="cc"><rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="14"/></clipPath>
    <linearGradient id="cBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{theme.bg_card2}"/>
      <stop offset="100%" stop-color="{theme.bg_card}"/>
    </linearGradient>
    <radialGradient id="sGlow" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="{spec.glow}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{stage_bg}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#cc)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#cBg)"/>

    <!-- Top Isometric 3D Procedural Vector Stage -->
    <rect x="0" y="0" width="{w}" height="148" fill="{stage_bg}"/>
    <rect x="0" y="0" width="{w}" height="148" fill="url(#sGlow)"/>
{stage}

    <!-- Top-Left Badge & Top-Right Arrow -->
    <rect x="14" y="14" width="{badge_w}" height="24" rx="6" fill="#0B1324" fill-opacity="0.82" stroke="{accent}" stroke-opacity="0.55"/>
    <text x="{14 + badge_w / 2:.1f}" y="29.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="600" fill="{accent}">{spec.badge}</text>
    <text x="{w - 18}" y="30" text-anchor="end" font-family="{FONT_SANS}" font-size="13" fill="#CBD5E1">&#8599;</text>

    <line x1="0" y1="148" x2="{w}" y2="148" stroke="{theme.hairline}" stroke-opacity="0.18"/>

    <!-- Card Body -->
    <text x="20" y="180" font-family="{FONT_SERIF}" font-size="21" font-weight="700" fill="{theme.text_primary}">{_esc(spec.title)}</text>
    <text x="20" y="203" font-family="{FONT_SANS}" font-size="12.5" fill="{theme.text_secondary}">{_esc(spec.line1)}</text>
    <text x="20" y="221" font-family="{FONT_SANS}" font-size="12.5" fill="{theme.text_secondary}">{_esc(spec.line2)}</text>

{tags_block}

    <!-- Footer Stats Strip -->
    <line x1="20" y1="274" x2="{w - 20}" y2="274" stroke="{theme.hairline}" stroke-opacity="0.16"/>
    <text x="20" y="297" font-family="{FONT_MONO}" font-size="11.5" fill="{theme.gold}">&#9733; {stars}</text>
    <text x="78" y="297" font-family="{FONT_MONO}" font-size="11.5" fill="{theme.text_muted}">&#9906; {forks}</text>
    <circle cx="{w - 26 - len(lang) * 6.8:.0f}" cy="293" r="3.5" fill="{accent}"/>
    <text x="{w - 20}" y="297" text-anchor="end" font-family="{FONT_SANS}" font-size="11.5" fill="{theme.text_secondary}">{_esc(lang)}</text>
  </g>

  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="{theme.border}" stroke-opacity="{theme.border_op}"/>
</svg>
"""


def render_section_header_svg(title: str, subtitle: str, right_text: str, icon: str, theme: Theme) -> str:
    w, h = 1200, 52
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(title)}">
  <text x="6" y="24" font-family="{FONT_SANS}" font-size="18" fill="{theme.gold}">{icon}</text>
  <text x="34" y="24" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{theme.text_primary}">{_esc(title)}</text>
  <text x="34" y="44" font-family="{FONT_SANS}" font-size="12.5" fill="{theme.text_muted}">{_esc(subtitle)}</text>
  <text x="1194" y="26" text-anchor="end" font-family="{FONT_SANS}" font-size="12.5" font-weight="500" fill="{theme.gold}">{_esc(right_text)}</text>
</svg>
"""


def render_capabilities_svg(theme: Theme) -> str:
    w, h = 1200, 146
    cards = [
        ("AI Integration", "Offline RAG agents, Uzbek NLP,", "automation & intelligent tools.", theme.teal, "#14B8A6", "AI"),
        ("Full-Stack Systems", "Modern, scalable & production-", "ready web & ledger platforms.", theme.gold, "#D97706", "</>"),
        ("UI/UX & 3D Craft", "Editorial interfaces, Three.js", "scenes & Godot 3D worlds.", theme.violet, "#7C3AED", "3D"),
        ("DevOps & Pipelines", "FFmpeg alpha video, Docker", "& GitHub Actions automation.", theme.cyan, "#0284C7", "CI"),
    ]
    cw = 286
    gap = 18
    parts: list[str] = []
    for i, (title, l1, l2, acc, glow, sym) in enumerate(cards):
        x = i * (cw + gap)
        parts.append(f"""  <defs>
    <radialGradient id="cg{i}" cx="15%" cy="15%" r="85%">
      <stop offset="0%" stop-color="{glow}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{theme.bg_card}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="{x + 0.75}" y="0.75" width="{cw - 1.5}" height="{h - 1.5}" rx="14" fill="{theme.bg_card}" stroke="{acc}" stroke-opacity="0.34"/>
  <rect x="{x + 0.75}" y="0.75" width="{cw - 1.5}" height="{h - 1.5}" rx="14" fill="url(#cg{i})"/>
  <rect x="{x + 20}" y="20" width="38" height="34" rx="9" fill="{theme.pill_bg}" stroke="{acc}" stroke-opacity="0.5"/>
  <text x="{x + 39}" y="41.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{acc}">{_esc(sym)}</text>
  <text x="{x + 20}" y="80" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" fill="{theme.text_primary}">{_esc(title)}</text>
  <text x="{x + 20}" y="103" font-family="{FONT_SANS}" font-size="12.5" fill="{theme.text_secondary}">{_esc(l1)}</text>
  <text x="{x + 20}" y="121" font-family="{FONT_SANS}" font-size="12.5" fill="{theme.text_secondary}">{_esc(l2)}</text>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="AI, Tools and Capabilities">
{"".join(parts)}
</svg>
"""


def render_skills_svg(theme: Theme) -> str:
    w, h = 1200, 126
    groups = [
        ("Frontend", theme.cyan, [("Next", "#F8FAFC"), ("React", "#38BDF8"), ("TS", "#3178C6"), ("TW", "#2DD4BF")]),
        ("Backend", theme.gold, [("Py", "#FACC15"), ("Fast", "#2DD4BF"), ("Node", "#4ADE80"), ("PG", "#60A5FA")]),
        ("AI & Data", theme.violet, [("RAG", "#A78BFA"), ("XGB", "#F59E0B"), ("NLP", "#34D399"), ("ML", "#38BDF8")]),
        ("Tools & 3D", theme.teal, [("3JS", "#F8FAFC"), ("Godot", "#38BDF8"), ("FFm", "#4ADE80"), ("GHA", "#EAB95D")]),
    ]
    cw = 286
    gap = 18
    parts: list[str] = []
    for i, (title, acc, items) in enumerate(groups):
        x = i * (cw + gap)
        parts.append(
            f'  <rect x="{x + 0.75}" y="0.75" width="{cw - 1.5}" height="{h - 1.5}" rx="14" fill="{theme.bg_card}" stroke="{theme.border}" stroke-opacity="{theme.border_op}"/>\n'
            f'  <circle cx="{x + 24}" cy="28" r="4" fill="{acc}"/>\n'
            f'  <text x="{x + 38}" y="33" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="{theme.text_primary}">{_esc(title)}</text>\n'
            f'  <line x1="{x + 18}" y1="46" x2="{x + cw - 18}" y2="46" stroke="{theme.hairline}" stroke-opacity="0.16"/>'
        )
        for j, (sym, col) in enumerate(items):
            bx = x + 20 + j * 63
            parts.append(
                f'  <rect x="{bx}" y="60" width="54" height="44" rx="10" fill="{theme.pill_bg}" stroke="{col}" stroke-opacity="0.42"/>\n'
                f'  <text x="{bx + 27}" y="87" text-anchor="middle" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{col}">{_esc(sym)}</text>'
            )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Skills and Technologies">
{"".join(parts)}
</svg>
"""


def render_footer_svg(theme: Theme) -> str:
    w, h = 1200, 126
    bg = "#0A111F" if theme.name == "dark" else "#EFF4FA"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Build, learn, ship, repeat">
  <defs>
    <clipPath id="fc"><rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="14"/></clipPath>
    <radialGradient id="sunGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFF7D6" stop-opacity="0.95"/>
      <stop offset="35%" stop-color="#EAB95D" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{bg}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    @keyframes sunPulse {{ 0%, 100% {{ opacity: 0.78; transform: scale(0.95); }} 50% {{ opacity: 1; transform: scale(1.08); }} }}
    .sp {{ animation: sunPulse 5s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  </style>
  <g clip-path="url(#fc)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{bg}"/>

    <!-- Procedural Glowing Twilight Horizon & Mountain Peaks (Right) -->
    <circle class="sp" cx="980" cy="86" r="110" fill="url(#sunGlow)"/>
    <circle cx="980" cy="84" r="16" fill="#FFF7D6"/>
    <path d="M 620 126 L 780 68 L 895 102 L 1030 46 L 1140 88 L 1200 66 L 1200 126 Z" fill="#13223D" fill-opacity="0.88"/>
    <path d="M 740 126 L 910 78 L 1050 106 L 1160 72 L 1200 94 L 1200 126 Z" fill="#0B1528" fill-opacity="0.95"/>

    <!-- Opening Quote Mark & Classical Italic Quote -->
    <text x="42" y="76" font-family="{FONT_SERIF}" font-size="48" fill="{theme.gold}" fill-opacity="0.65">&#8220;</text>
    <text x="82" y="60" font-family="{FONT_SERIF}" font-size="22" font-style="italic" fill="{theme.text_primary}">Build, learn, ship, repeat &#8212; and turn ideas into</text>
    <text x="82" y="88" font-family="{FONT_SERIF}" font-size="22" font-style="italic" fill="{theme.gold}">real value.</text>

    <text x="1162" y="108" text-anchor="end" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.8" fill="{theme.text_muted}">TASHKENT, UZ &#183; 41.2995&#176; N</text>
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="{theme.gold}" stroke-opacity="0.34"/>
</svg>
"""


def render_nav_pills(theme: Theme) -> None:
    navs = [
        ("v3-nav-github", "GitHub", False, 136),
        ("v3-nav-telegram", "Telegram", False, 148),
        ("v3-nav-linkedin", "LinkedIn", False, 146),
        ("v3-nav-web", "Get in Touch  &#9992;", True, 178),
    ]
    for slug, label, is_gold, w in navs:
        fill = "url(#gBtn)" if is_gold else theme.bg_card
        txt = "#0B1220" if is_gold else theme.text_primary
        stroke = theme.gold if is_gold else theme.border
        stroke_op = "0.8" if is_gold else theme.border_op
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="36" viewBox="0 0 {w} 36" role="img" aria-label="{_esc(label)}">
  <defs>
    <linearGradient id="gBtn" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#E5B254"/>
      <stop offset="100%" stop-color="#F6D17A"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="34.5" rx="17" fill="{fill}" stroke="{stroke}" stroke-opacity="{stroke_op}"/>
  <text x="{w/2:.1f}" y="22.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" font-weight="{"700" if is_gold else "500"}" fill="{txt}">{label}</text>
</svg>
"""
        write_and_validate(ASSETS_DIR / f"{slug}-{theme.name}.svg", svg)


def write_and_validate(path: Path, svg: str) -> None:
    path.write_text(svg, encoding="utf-8", newline="\n")
    ET.parse(path)


def main() -> int:
    username = os.environ.get("GITHUB_USERNAME", "dilmurodmuxsinjonov").strip()
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    public_repos, total_contribs, repo_map = fetch_profile_stats(username, token)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for tk, theme in THEMES.items():
        write_and_validate(ASSETS_DIR / f"v3-hero-{tk}.svg", render_hero_svg(theme, public_repos, total_contribs))
        write_and_validate(
            ASSETS_DIR / f"v3-hdr-projects-{tk}.svg",
            render_section_header_svg("Featured Projects", "A selection of my recent and most impactful work.", "View All Repositories  ->", "&#10022;", theme),
        )
        write_and_validate(
            ASSETS_DIR / f"v3-hdr-capabilities-{tk}.svg",
            render_section_header_svg("AI, Tools & Capabilities", "The tools I use and the areas where I create the most value.", "Core Focus", "&#9889;", theme),
        )
        write_and_validate(
            ASSETS_DIR / f"v3-hdr-analytics-{tk}.svg",
            render_section_header_svg("Analytics & Contribution Activity", "Live 12-month telemetry, monthly cadence, heatmap & streak.", "Auto-Synced Daily", "&#9636;", theme),
        )
        write_and_validate(
            ASSETS_DIR / f"v3-hdr-skills-{tk}.svg",
            render_section_header_svg("Skills & Technologies", "The tools, frameworks and technologies I work with.", "Production Stack", "&#9670;", theme),
        )
        write_and_validate(ASSETS_DIR / f"v3-capabilities-{tk}.svg", render_capabilities_svg(theme))
        write_and_validate(ASSETS_DIR / f"v3-skills-{tk}.svg", render_skills_svg(theme))
        write_and_validate(ASSETS_DIR / f"v3-footer-{tk}.svg", render_footer_svg(theme))
        render_nav_pills(theme)
        for spec in PROJECTS:
            write_and_validate(
                ASSETS_DIR / f"{spec.slug}-{tk}.svg",
                render_project_card_svg(spec, theme, repo_map.get(spec.repo)),
            )
        count += 18

    print(f"Generated and XML-validated {count} pure procedural v3 portfolio SVGs for {username}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
