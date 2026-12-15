"""Build the animated "contribution squares" profile README.

    python scripts/build_svgs.py            # refresh GitHub numbers with the gh CLI, then build
    python scripts/build_svgs.py --offline  # rebuild from scripts/data.json

Writes assets/git/<section>-dark.svg and <section>-light.svg, plus README.md.
Everything is SVG + CSS/SMIL animation, so GitHub renders it with no hosting.
"""
from __future__ import annotations

import hashlib
import io
import os
import json
import math
import random
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "assets" / "git"
DATA = HERE / "data.json"
USER = "RodrinexusIA"
W = 960
FONT = "'JetBrains Mono','Fira Code','SFMono-Regular',ui-monospace,Menlo,Consolas,monospace"

THEMES = {
    "dark": {
        "text": "#e6edf3", "muted": "#7d8590", "soft": "#c9d1d9", "line": "#30363d", "chip": "#161b22", "page": "#0d1117",
        "reds": ["#161b22", "#3d0b0e", "#6b1016", "#a3161e", "#e01f28", "#ff4d55"],
        "accent": "#ff3b44",
    },
    "light": {
        "text": "#1f2328", "muted": "#59636e", "soft": "#31373d", "line": "#d1d9e0", "chip": "#f6f8fa", "page": "#ffffff",
        "reds": ["#ebedf0", "#ffd3d5", "#ff9ca1", "#f2555c", "#d81e27", "#a0121a"],
        "accent": "#d81e27",
    },
}
T: dict = THEMES["dark"]
_uid = 0


def uid(p: str = "c") -> str:
    global _uid
    _uid += 1
    return f"{p}{_uid}"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def R(i: int) -> str:
    return T["reds"][i]


RM = ""  # animations always run (reduced-motion fallback disabled on purpose)


# ---------------------------------------------------------------- primitives
def svg(w: int, h: int, body: str, css: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<style>
text{{font-family:{FONT}}}
.t{{fill:{T['text']}}}.m{{fill:{T['muted']}}}.s{{fill:{T['soft']}}}.a{{fill:{T['accent']}}}
.b{{font-weight:700}}
.blink{{animation:blink 1.4s steps(2) infinite}}
@keyframes blink{{50%{{opacity:.2}}}}
.pop{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .42s cubic-bezier(.3,1.6,.5,1) both}}
@keyframes pop{{from{{opacity:0;transform:scale(0)}}to{{opacity:1;transform:scale(1)}}}}
.fade{{opacity:0;animation:fade .7s ease-out both}}
@keyframes fade{{to{{opacity:1}}}}
.rise{{opacity:0;animation:rise .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes rise{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
.slide{{opacity:0;animation:slide .55s cubic-bezier(.2,.8,.2,1) both}}
@keyframes slide{{from{{opacity:0;transform:translateX(-16px)}}to{{opacity:1;transform:none}}}}
.lit{{opacity:0;animation:lit .9s ease-out both}}
@keyframes lit{{0%{{opacity:0;fill:{R(1)}}}45%{{opacity:1;fill:{R(2)}}}100%{{opacity:1}}}}
.fly{{opacity:0;animation:fly 1.5s cubic-bezier(.2,.75,.25,1) both}}
@keyframes fly{{0%{{opacity:0;transform:translate(var(--x),var(--y))}}15%{{opacity:.55;transform:translate(var(--x),var(--y))}}100%{{opacity:1;transform:none}}}}
.draw{{animation:draw 1.2s ease-out both}}
@keyframes draw{{from{{stroke-dashoffset:var(--l)}}to{{stroke-dashoffset:0}}}}
{css}
{RM}
</style>
{body}
</svg>
"""


def typed(x: float, y: float, text: str, size: float, fill: str, delay: float, weight: int = 400,
          cps: float = 45) -> tuple[str, float]:
    """Typewriter: SMIL clip that grows one character at a time. Returns (svg, end_time)."""
    n = max(len(text), 1)
    cw = size * 0.602
    cid = uid("ty")
    dur = n / cps
    vals = ";".join(f"{i * cw:.1f}" for i in range(n + 1)) + f";{n * cw + 40:.1f}"
    s = (f'<clipPath id="{cid}"><rect x="{x - 1}" y="{y - size * 1.1:.1f}" width="0" height="{size * 1.5:.1f}">'
         f'<animate attributeName="width" values="{vals}" dur="{dur:.2f}s" begin="{delay:.2f}s" fill="freeze" calcMode="discrete"/></rect></clipPath>'
         f'<text x="{x:.1f}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" clip-path="url(#{cid})">{esc(text)}</text>')
    return s, delay + dur


def head(label: str, cmd: str = "", y: int = 26, x: float = 4, delay: float = 0) -> str:
    out = (f'<rect class="pop" x="{x}" y="{y - 11}" width="11" height="11" rx="2" fill="{T["accent"]}" style="animation-delay:{delay:.2f}s"/>'
           f'<text class="t b fade" x="{x + 20}" y="{y}" font-size="16" style="animation-delay:{delay:.2f}s">{esc(label)}</text>')
    if cmd:
        s, _ = typed(x + 20 + len(label) * 9.7 + 14, y, cmd, 12.5, T["muted"], delay + 0.25, cps=40)
        out += s
    return out


def wrap(s: str, n: int) -> list[str]:
    out, line = [], ""
    for w in s.split():
        if len(line) + len(w) + 1 > n and line:
            out.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    return out + ([line] if line else [])


def chips(items: list[str], x: float, y: float, t0: float) -> str:
    out = ""
    for i, c in enumerate(items):
        w = len(c) * 6.8 + 30
        out += (f'<g class="pop" style="animation-delay:{t0 + i * .1:.2f}s"><rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="24" rx="5" fill="{T["chip"]}" stroke="{T["line"]}"/>'
                f'<rect x="{x + 9:.0f}" y="{y + 9}" width="6" height="6" rx="1" fill="{T["accent"]}"/><text class="t" x="{x + 21:.0f}" y="{y + 16}" font-size="11">{esc(c)}</text></g>')
        x += w + 9
        if i + 1 < len(items) and x + len(items[i + 1]) * 6.8 + 30 > W - 4:
            x, y = 4, y + 32
    chips.bottom = y + 24
    return out


# ---------------------------------------------------------------- data
def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8").stdout


def load_data(offline: bool) -> dict:
    if offline and DATA.exists():
        return json.loads(DATA.read_text(encoding="utf-8"))
    q = ("{viewer{avatarUrl pullRequests{totalCount} repositories(ownerAffiliations:OWNER){totalCount} "
         "contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}")
    v = json.loads(gh("api", "graphql", "-f", f"query={q}"))["data"]["viewer"]
    repos = json.loads(gh("repo", "list", USER, "--limit", "100", "--json", "name,isFork"))
    langs: dict[str, int] = {}
    for r in repos:
        if not r["isFork"]:
            for k, b in json.loads(gh("api", f"repos/{USER}/{r['name']}/languages")).items():
                langs[k] = langs.get(k, 0) + b
    cal = v["contributionsCollection"]["contributionCalendar"]
    data = {
        "avatar": v["avatarUrl"], "total": cal["totalContributions"], "prs": v["pullRequests"]["totalCount"],
        "repos": v["repositories"]["totalCount"],
        "days": [d for w in cal["weeks"] for d in w["contributionDays"]], "langs": langs,
    }
    DATA.write_text(json.dumps(data), encoding="utf-8")
    return data


def streaks(days: list[dict]) -> dict:
    counts = [d["contributionCount"] for d in days]
    longest = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    seq = [d for d in days if d["date"] <= date.today().isoformat()]
    if seq and not seq[-1]["contributionCount"]:
        seq = seq[:-1]
    current = 0
    for d in reversed(seq):
        if not d["contributionCount"]:
            break
        current += 1
    best = max(days, key=lambda d: d["contributionCount"])
    return {"longest": longest, "current": current, "active": sum(1 for c in counts if c), "best": best}


# ---------------------------------------------------------------- pixel font 5x7
G = {
    "R": "11110 10001 10001 11110 10100 10010 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110", "I": "11111 00100 00100 00100 00100 00100 11111",
    "G": "01110 10001 10000 10111 10001 10001 01111", "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00010 00100 01000 11111",
    "5": "11111 10000 11110 00001 00001 10001 01110", "6": "00110 01000 10000 11110 10001 10001 01110",
    ",": "00 00 00 00 00 01 10", "+": "00000 00100 00100 11111 00100 00100 00000",
}


def pixel_cols(word: str) -> list[str]:
    cols: list[str] = []
    for i, ch in enumerate(word):
        rows = G[ch].split()
        if i:
            cols.append("0" * 7)
        for c in range(len(rows[0])):
            cols.append("".join(r[c] for r in rows))
    return cols


def pixel_word(word: str, x0: float, y0: float, cell: float, sq: float, t0: float, area: tuple, spread: float = 1.4) -> tuple[str, float]:
    """Pixel letters whose squares fly in from random spots of `area` and lock into place."""
    ax, ay, aw, ah = area
    parts, last = [], t0
    for c, col in enumerate(pixel_cols(word)):
        for r, bit in enumerate(col):
            if bit != "1":
                continue
            x, y = x0 + c * cell, y0 + r * cell
            sx, sy = ax + random.random() * aw, ay + random.random() * ah
            d = t0 + random.random() * spread
            last = max(last, d + 1.5)
            lv = random.choice([3, 4, 4, 4, 5])
            parts.append(f'<rect class="fly" x="{x:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="{sq * .18:.1f}" fill="{R(lv)}" '
                         f'style="--x:{sx - x:.0f}px;--y:{sy - y:.0f}px;animation-delay:{d:.2f}s"/>')
    return "".join(parts), last


# ---------------------------------------------------------------- sections
_avatar: Image.Image | None = None


def subject_mask(img: Image.Image, n: int) -> list[list[bool]]:
    """Flood-fill the cool grey photo background from the borders; what remains is the person."""
    from collections import deque
    px = img.resize((n, n), Image.LANCZOS).load()

    def is_bg(p):
        r, _, b = p
        return b - r >= 10 and 95 < r < 215

    bg = [[False] * n for _ in range(n)]
    q = deque([(i, 0) for i in range(n)] + [(0, i) for i in range(n)] + [(n - 1, i) for i in range(n)])
    while q:
        x, y = q.popleft()
        if bg[y][x] or not is_bg(px[x, y]):
            continue
        bg[y][x] = True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < n and 0 <= y + dy < n:
                q.append((x + dx, y + dy))
    keep = [[not bg[y][x] for x in range(n)] for y in range(n)]
    for _ in range(2):  # close small gaps along the silhouette
        nxt = [row[:] for row in keep]
        for y in range(1, n - 1):
            for x in range(1, n - 1):
                if not keep[y][x] and sum(keep[y + j][x + i] for i in (-1, 0, 1) for j in (-1, 0, 1)) >= 5:
                    nxt[y][x] = True
        keep = nxt
    return keep


def hero(data: dict) -> str:
    global _avatar
    H = 330
    parts = []
    parts.append(cube(150, 168, 78))
    nx, ny, cell = 336, 34, 14.6
    word, t = pixel_word("RODRIGO", nx, ny, cell, 12.4, 0.2, (nx, ny - 10, 600, 130), spread=1.6)
    parts.append(word)
    ty = ny + 7 * cell + 44
    s, t2 = typed(nx, ty, "Founder & Applied AI Engineer @ JURISCAN", 17, T["text"], t - 0.4, 700, cps=48)
    parts.append(s)
    for i, line in enumerate(["Explainable AI over Brazilian court data,", "built end to end: data, AI, agents, product."]):
        parts.append(f'<text class="s fade" x="{nx}" y="{ty + 30 + i * 21}" font-size="13.5" style="animation-delay:{t2 + .1 + i * .15:.2f}s">{esc(line)}</text>')
    yy = ty + 92
    loc = "Brasília, Brazil · juriscan.com.br"
    parts.append(f'<g class="fade" style="animation-delay:{t2 + .5:.2f}s"><rect x="{nx}" y="{yy - 10}" width="10" height="10" rx="2" fill="{T["accent"]}"/>'
                 f'<text class="m" x="{nx + 18}" y="{yy}" font-size="12.5">{loc}</text></g>')
    parts.append(f'<rect class="blink" x="{nx + 22 + len(loc) * 7.53:.0f}" y="{yy - 11}" width="8" height="13" fill="{T["accent"]}"/>')
    return svg(W, H, "\n".join(parts), cube.css)



def cube(cx: float, cy: float, scale: float, n: int = 5, frames: int = 18, period: float = 4.2, start: float = 2.6) -> str:
    """Voxel-style cube made of contribution squares: tiles pop in, then it spins for real.

    Each rotation step is a pre-projected frame; CSS shows one frame at a time in a loop.
    A cube repeats every 90 degrees, so the loop is seamless.
    """
    rng = random.Random(5)
    side_tex = [[rng.choice([-1, 0, 0, 0, 1]) for _ in range(n)] for _ in range(n)]
    q = [[rng.choice([-1, 0, 0, 1]) for _ in range(n)] for _ in range(n)]
    top_tex = [[0] * n for _ in range(n)]
    for i in range(n):  # 90-degree symmetric texture for the top face
        for j in range(n):
            top_tex[i][j] = max(q[i][j], q[j][n - 1 - i], q[n - 1 - i][n - 1 - j], q[n - 1 - j][i])
    tilt = math.radians(28)
    light = (-0.35, 0.75, 0.56)

    def rot(p, th):
        x, y, z = p
        x, z = x * math.cos(th) + z * math.sin(th), -x * math.sin(th) + z * math.cos(th)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        return x, y, z

    # faces: (origin, u axis, v axis, normal, texture)
    faces = []
    for k in range(4):
        a = k * math.pi / 2
        nx_, nz_ = math.sin(a), math.cos(a)
        ux, uz = math.cos(a), -math.sin(a)
        faces.append(((nx_ - ux, 1, nz_ - uz), (2 * ux, 0, 2 * uz), (0, -2, 0), (nx_, 0, nz_), side_tex))
    faces.append(((-1, 1, -1), (2, 0, 0), (0, 0, 2), (0, 1, 0), top_tex))

    def frame(th: float, intro: bool) -> str:
        out = []
        for org, u, v, nrm, tex in faces:
            rn = rot(nrm, th)
            if rn[2] <= 0.02:
                continue
            lam = max(0.0, sum(a * b for a, b in zip(rn, light)))
            base = 2 + round(lam * 3.2)
            for i in range(n):
                for j in range(n):
                    g = 0.09
                    pts = []
                    for du, dv in ((g, g), (1 - g, g), (1 - g, 1 - g), (g, 1 - g)):
                        p3 = tuple(o + (i + du) / n * uu + (j + dv) / n * vv for o, uu, vv in zip(org, u, v))
                        x, y, _ = rot(p3, th)
                        pts.append(f"{cx + x * scale:.1f},{cy - y * scale:.1f}")
                    lv = min(5, max(1, base + tex[i][j]))
                    if intro:
                        d = 0.15 + rng.random() * 2.1
                        out.append(f'<polygon class="pop" points="{" ".join(pts)}" fill="{R(lv)}" style="animation-delay:{d:.2f}s"/>')
                    else:
                        out.append(f'<polygon points="{" ".join(pts)}" fill="{R(lv)}"/>')
        return "".join(out)

    th0 = math.radians(20)
    parts = [f'<g class="cube-intro">{frame(th0, True)}</g>']
    for f in range(frames):
        th = th0 + (math.pi / 2) * f / frames
        parts.append(f'<g class="cube-f" style="animation-delay:{start + period * f / frames:.3f}s">{frame(th, False)}</g>')
    # floor shadow made of faint squares
    for k in range(-6, 7):
        w = 1 - abs(k) / 7
        parts.append(f'<rect x="{cx + k * 13 - 4:.0f}" y="{cy + scale * 1.62:.0f}" width="8" height="4" rx="1" fill="{R(1)}" opacity="{0.25 + 0.6 * w:.2f}" class="fade" style="animation-delay:2s"/>')
    pct = 100 / frames
    css = (f".cube-intro{{animation:hideintro 0s linear {start:.2f}s forwards}}@keyframes hideintro{{to{{visibility:hidden}}}}"
           f".cube-f{{visibility:hidden;animation:spin {period}s step-end infinite}}"
           f"@keyframes spin{{0%{{visibility:visible}}{pct:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}")
    cube.css = css
    return "".join(parts)


ABOUT = ("I build AI systems over Brazilian court data, and I ship them to paying clients. I'm the founder and only "
         "engineer of JURISCAN, an intelligence platform for court-ordered government debts (precatórios and RPVs). "
         "It reads 60 public DataJud/CNJ indices (27 state, 6 federal, 24 labor and 3 superior courts), matches each case "
         "to a buyer's investment thesis, and delivers an explained score through a CRM, exports and a B2B REST API. "
         "I designed and built it end to end: data pipeline, AI layer, agents, backend, frontend, billing, security and deploy.")

COMMITS = [
    ("a1f9e02", True, "golden set for engine metrics: client, official and staff claims"),
    ("7c3d5b1", False, "independent auditor blocks lot approval before any paid lookup"),
    ("e48a0c7", False, "opportunity engine: conversion score + contact outcome tracking"),
    ("52bd916", False, "operator agent: read-only plan, human approval, spend caps"),
    ("9f07ac3", False, "official sources: TRF1, TRF3, TRF5, TJRJ, TJRS, TJBA, TJES"),
    ("3ae6d48", False, "\"paid but not withdrawn\" triage from official payment data"),
    ("c25f1e8", False, "direct link from every case to the court's own system"),
    ("8e1d3a2", False, "new institutional site with engineering and security pages"),
    ("d61c2f0", False, "explained score over 60 DataJud/CNJ indices"),
    ("0b4e7a9", False, "init: founder & only engineer of JURISCAN, Brasília"),
]


def about() -> str:
    lines = wrap(ABOUT, 112)
    top = 54
    parts = [head("about", "git log --graph --oneline   # latest: November 2026")]
    for i, ln in enumerate(lines):
        parts.append(f'<text class="s fade" x="4" y="{top + i * 20}" font-size="12.6" style="animation-delay:{.4 + i * .12:.2f}s">{esc(ln)}</text>')
    gy = top + len(lines) * 20 + 24
    step, gx = 27, 14
    h = (len(COMMITS) - 1) * step
    t0 = 0.6 + len(lines) * .12
    parts.append(f'<line class="draw" x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + h}" stroke="{R(4)}" stroke-width="2.4" '
                 f'stroke-dasharray="{h}" style="--l:{h}px;animation-duration:{len(COMMITS) * .22:.2f}s;animation-delay:{t0:.2f}s"/>')
    for i, (sha, headref, msg) in enumerate(COMMITS):
        y = gy + i * step
        d = t0 + i * 0.22
        if headref:
            parts.append(f'<rect class="pop" x="{gx - 6}" y="{y - 6}" width="12" height="12" rx="2.5" fill="{T["page"]}" stroke="{R(4)}" stroke-width="2.2" style="animation-delay:{d:.2f}s"/>')
        else:
            parts.append(f'<rect class="pop" x="{gx - 5.5}" y="{y - 5.5}" width="11" height="11" rx="2" fill="{R(4)}" style="animation-delay:{d:.2f}s"/>')
        ref = '<tspan class="a b">(HEAD → main) </tspan>' if headref else ""
        parts.append(f'<text class="slide" x="{gx + 22}" y="{y + 4.5}" font-size="12.5" style="animation-delay:{d + .05:.2f}s">'
                     f'<tspan class="m">{sha}  </tspan>{ref}<tspan class="t b">{esc(msg)}</tspan></text>')
    return svg(W, gy + h + 24, "\n".join(parts))


STACK = [
    ("python", "Python"), ("fastapi", "FastAPI"), ("celery", "Celery"), ("postgresql", "Postgres"), ("redis", "Redis"),
    ("sqlalchemy", "SQLAlchemy"), ("pydantic", "Pydantic"), ("pytest", "pytest"), ("anthropic", "LLM APIs"),
    ("nextdotjs", "Next.js"), ("react", "React"), ("typescript", "TypeScript"), ("tailwindcss", "Tailwind"),
    ("docker", "Docker"), ("linux", "Linux"), ("git", "Git"), ("railway", "Railway"), ("sentry", "Sentry"),
]


def icon(slug: str, x: float, y: float, size: float) -> str:
    s = (HERE / "icons" / f"{slug}.svg").read_text(encoding="utf-8")
    color = re.search(r'fill="(#[0-9A-Fa-f]{6})"', s).group(1)
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if (T is THEMES["dark"] and lum < 70) or (T is THEMES["light"] and lum > 200):
        color = T["text"]
    inner = "".join(re.findall(r"<path[^>]*/>", s))
    return f'<g transform="translate({x:.1f},{y}) scale({size / 24:.3f})" fill="{color}">{inner}</g>'


def stack() -> str:
    cols, cw, ch = 9, 106, 84
    parts = [head("stack", f"ls ~/stack | wc -l    {len(STACK)}")]
    for i, (slug, label) in enumerate(STACK):
        r, c = divmod(i, cols)
        x, y = 4 + c * cw, 48 + r * ch
        d = 0.5 + i * 0.07
        parts.append(f'<g class="rise" style="animation-delay:{d:.2f}s">'
                     f'{icon(slug, x + (cw - 10) / 2 - 14, y + 12, 28)}'
                     f'<text class="t" x="{x + (cw - 10) / 2}" y="{y + 60}" font-size="11" text-anchor="middle">{esc(label)}</text></g>')
    return svg(W, 48 + 2 * ch, "\n".join(parts))


def stats(data: dict) -> str:
    st = streaks(data["days"])
    bars = [(data["total"], "contribs"), (data["prs"], "PRs"), (st["active"], "active days"),
            (st["longest"], "best streak"), (data["repos"], "repos")]
    H = 270
    parts = [head("stats", "gh api user")]
    base, cell, maxh = 236, 11, 15
    mx = math.log10(max(v for v, _ in bars) + 1)
    for i, (v, lab) in enumerate(bars):
        n = max(2, round(math.log10(v + 1) / mx * maxh))
        x0 = 8 + i * 84
        for j in range(n):
            lv = 5 if j == n - 1 else (4 if j >= n - 3 else 3 if j > n * .35 else 2)
            d = 0.4 + i * 0.15 + j * 0.045
            for c in range(5):
                parts.append(f'<rect class="pop" x="{x0 + c * cell}" y="{base - (j + 1) * cell}" width="{cell - 2}" height="{cell - 2}" rx="1.5" fill="{R(lv)}" style="animation-delay:{d:.2f}s"/>')
        d = 0.4 + i * 0.15 + n * 0.045
        parts.append(f'<text class="t b fade" x="{x0 + 26}" y="{base - n * cell - 9}" font-size="14" text-anchor="middle" style="animation-delay:{d:.2f}s">{v:,}</text>')
        parts.append(f'<text class="m" x="{x0 + 26}" y="{base + 18}" font-size="11" text-anchor="middle">{lab}</text>')
    skip = {"Dockerfile", "Shell", "PowerShell", "Batchfile", "Mako", "Procfile", "Makefile"}
    langs = {k: v for k, v in data["langs"].items() if k not in skip}
    tot = sum(langs.values())
    rows = [(k, v / tot) for k, v in sorted(langs.items(), key=lambda kv: -kv[1])[:5]]
    rows.append(("Other", max(0.0, 1 - sum(p for _, p in rows))))
    shades = [5, 4, 3, 2, 1, 0]
    lx = 470
    parts.append(head("languages", "linguist --breakdown", x=lx))
    fills: list[int] = []
    for i, (_, p) in enumerate(rows):
        fills += [i] * round(p * 100)
    fills = (fills + [len(rows) - 1] * 100)[:100]
    order = list(range(100))
    random.shuffle(order)
    wc = 17
    for k in range(100):
        r, c = divmod(k, 10)
        fill = R(shades[fills[k]]) if shades[fills[k]] else T["line"]
        parts.append(f'<rect class="pop" x="{lx + c * wc}" y="{56 + r * wc}" width="14" height="14" rx="2.5" fill="{fill}" style="animation-delay:{1 + order[k] * .012:.2f}s"/>')
    for i, (k, p) in enumerate(rows):
        y = 68 + i * 26
        fill = R(shades[i]) if shades[i] else T["line"]
        parts.append(f'<g class="slide" style="animation-delay:{1.5 + i * .12:.2f}s"><rect x="{lx + 196}" y="{y - 10}" width="11" height="11" rx="2" fill="{fill}"/>'
                     f'<text class="t" x="{lx + 216}" y="{y}" font-size="12.5">{esc(k)}</text>'
                     f'<text class="m" x="{lx + 400}" y="{y}" font-size="12.5" text-anchor="end">{p * 100:.1f}%</text></g>')
    return svg(W, H, "\n".join(parts))


def metrics() -> str:
    H = 170
    parts = [head("juriscan", "cat metrics.json")]
    items = [("60", "court data indices", "DataJud / CNJ"), ("2,200+", "automated tests", "backend suite"),
             ("5", "engine layers", "source to delivery"), ("1", "engineer", "design to deploy")]
    cw = W / 4
    for i, (num, a, b) in enumerate(items):
        x0 = 4 + i * cw
        word, t = pixel_word(num, x0, 52, 6.2, 5.2, 0.3 + i * .25, (x0, 40, cw - 30, 70), spread=.8)
        parts.append(word)
        parts.append(f'<text class="t b fade" x="{x0}" y="{52 + 7 * 6.2 + 30}" font-size="13.5" style="animation-delay:{t - .3:.2f}s">{a}</text>')
        parts.append(f'<text class="m fade" x="{x0}" y="{52 + 7 * 6.2 + 49}" font-size="11.5" style="animation-delay:{t - .2:.2f}s">{b}</text>')
    return svg(W, H, "\n".join(parts))


def streak(data: dict) -> str:
    days = data["days"]
    st = streaks(days)
    nz = sorted(d["contributionCount"] for d in days if d["contributionCount"])
    q = [nz[int(len(nz) * f)] for f in (0.25, 0.5, 0.75, 0.92)] if nz else [1, 2, 3, 4]
    cell, sq = 16.4, 13.4
    ox, oy = 40, 66
    first = date.fromisoformat(days[0]["date"])
    start = first - timedelta(days=(first.weekday() + 1) % 7)
    parts = [head("streak", f"git shortlog -s --since=1.year    {data['total']:,} contributions")]
    for lab, r in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        parts.append(f'<text class="m" x="4" y="{oy + r * cell + 10}" font-size="10">{lab}</text>')
    seen = set()
    for d in days:
        dt = date.fromisoformat(d["date"])
        wk, dow = (dt - start).days // 7, (dt.weekday() + 1) % 7
        x, y = ox + wk * cell, oy + dow * cell
        if dow == 0 and dt.day <= 7 and dt.month not in seen:
            seen.add(dt.month)
            parts.append(f'<text class="m" x="{x:.1f}" y="{oy - 9}" font-size="10">{dt.strftime("%b")}</text>')
        c = d["contributionCount"]
        lv = 0 if not c else 1 + sum(c > v for v in q)
        dl = 0.3 + wk * 0.04 + dow * 0.012
        parts.append(f'<rect class="{"lit" if lv else "fade"}" x="{x:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="2.4" fill="{R(lv)}" style="animation-delay:{dl:.2f}s"><title>{c} on {d["date"]}</title></rect>')
    sy = oy + 7 * cell + 36
    vals = [(f"{data['total']:,}", "contributions"), (f"{st['current']} day{'s' * (st['current'] != 1)}", "current streak"),
            (f"{st['longest']} days", "longest streak"), (f"{st['active']}", "active days"),
            (f"{st['best']['contributionCount']}", f"best day · {st['best']['date']}")]
    for i, (v, k) in enumerate(vals):
        x = ox + i * 176
        parts.append(f'<g class="rise" style="animation-delay:{2.6 + i * .15:.2f}s"><text class="{"a" if i == 0 else "t"} b" x="{x}" y="{sy}" font-size="18">{v}</text>'
                     f'<text class="m" x="{x}" y="{sy + 17}" font-size="11">{k}</text></g>')
    return svg(W, sy + 28, "\n".join(parts))


ARCH = [
    ("01", "SOURCES", "Public court data", [("DataJud / CNJ API", "60 indices"), ("Official precatório lists", "TJs · TRFs"),
                                             ("Case movements & capa", "origin + requisition"), ("Third-party legal data", "metered, budget-capped")]),
    ("02", "INGESTION", "Capture pipeline", [("Celery workers", "Redis broker · retries"), ("Buyer-thesis filters", "class · phase · value"),
                                             ("Dedup: one case, one read", "idempotent jobs"), ("PostgreSQL + lineage", "source on every field")]),
    ("03", "INTELLIGENCE", "Scoring & AI", [("Explained score", "per-factor reasons"), ("Predictive engine", "anticipates issuances"),
                                           ("Opportunity engine", "conversion score 0–100"), ("JURIS IA (LLM)", "case reading · drafting")]),
    ("04", "AGENTS & QA", "Trust layer", [("Operator agent", "plan → approve → run"), ("Independent auditor", "separate code path"),
                                         ("Golden set evals", "before/after metrics"), ("Curation integrity gates", "block before delivery")]),
    ("05", "DELIVERY", "Where clients act", [("Next.js CRM", "pipeline · dashboards"), ("B2B REST API", "API keys · quotas"),
                                            ("Alerts & e-mail", "daily · watchlists"), ("Qualified exports", "spreadsheets · links")]),
]
CROSS = ["Security & LGPD", "Audit log & lineage", "Observability (Sentry)", "Billing & quotas", "Docker · Railway", "2,200+ tests"]


def architecture() -> str:
    parts = [head("architecture", "tree juriscan/ --source-to-decision")]
    parts.append(f'<text class="m fade" x="4" y="56" font-size="12.5" style="animation-delay:.4s">From public court data to an explained, auditable decision. Every field keeps its source.</text>')
    cw, gap, top = 178, 17.5, 76
    for i, (num, tag, title, items) in enumerate(ARCH):
        x = 4 + i * (cw + gap)
        d = 0.6 + i * 0.35
        parts.append(f'<g class="rise" style="animation-delay:{d:.2f}s">'
                     f'<rect x="{x:.1f}" y="{top}" width="{cw}" height="272" rx="8" fill="{T["chip"]}" stroke="{T["line"]}"/>'
                     f'<text class="a b" x="{x + 12:.1f}" y="{top + 24}" font-size="10.5">{num} · {esc(tag)}</text>'
                     f'<text class="t b" x="{x + 12:.1f}" y="{top + 45}" font-size="14">{esc(title)}</text></g>')
        for j, (a, b) in enumerate(items):
            y = top + 78 + j * 50
            dj = d + 0.25 + j * 0.12
            parts.append(f'<g class="slide" style="animation-delay:{dj:.2f}s"><rect x="{x + 12:.1f}" y="{y - 9}" width="8" height="8" rx="1.5" fill="{R(4 - (j % 2))}"/>'
                         f'<text class="t" x="{x + 26:.1f}" y="{y}" font-size="11.3">{esc(a)}</text>'
                         f'<text class="m" x="{x + 26:.1f}" y="{y + 16}" font-size="10.5">{esc(b)}</text></g>')
        if i < len(ARCH) - 1:
            fx = x + cw + 1
            for k in range(3):
                parts.append(f'<rect class="flow" x="{fx:.1f}" y="{top + 130 + k * 6}" width="4" height="4" fill="{R(5 - k)}" style="animation-delay:{d + 1 + k * .3:.2f}s"/>')
    by = top + 296
    parts.append(f'<text class="a b fade" x="4" y="{by}" font-size="10.5" style="animation-delay:2.6s">PLATFORM · CROSS-CUTTING</text>')
    parts.append(chips(CROSS, 4, by + 12, 2.8))
    css = (".flow{opacity:0;animation:flow 1.6s linear infinite}"
           "@keyframes flow{0%{opacity:0;transform:translateX(0)}20%{opacity:1}80%{opacity:1}100%{opacity:0;transform:translateX(12px)}}")
    return svg(W, int(chips.bottom) + 6, "\n".join(parts), css)


AGENT = [
    ("01", "REQUEST", "Plain-language ask", ['"TRF6, INSS,', 'R$150–700k, paid,', '20 creditors"']),
    ("02", "PLAN", "Read-only tools", ["Official lists, case", "cover, cached contacts.", "Nothing spent yet."]),
    ("03", "APPROVE", "Human in the loop", ["A person approves the", "plan before any paid", "call runs."]),
    ("04", "EXECUTE", "Budget-capped run", ["Spend ceilings per", "provider. Over the cap,", "it pauses and asks."]),
    ("05", "AUDIT", "Independent auditor", ["Separate code path", "re-checks a sample on", "official data only."]),
    ("06", "MEASURE", "Golden set", ["No engine change", "ships without before/", "after numbers."]),
]
GUARDS = ["plan-then-act", "read-only planning", "explicit approval", "per-provider spend caps", "real tool costs logged", "draft, never auto-deliver"]


def agentic() -> str:
    parts = [head("agents", "juriscan-operator --plan --approve --run")]
    parts.append('<text class="m fade" x="4" y="56" font-size="12.5" style="animation-delay:.4s">An operator agent turns a request in Portuguese into a curated lot. It plans first, spends only after</text>'
                 '<text class="m fade" x="4" y="74" font-size="12.5" style="animation-delay:.5s">approval, and a separate auditor checks the result.</text>')
    sw = W / 6
    ly = 110
    L = sw * 5
    parts.append(f'<line x1="12" y1="{ly}" x2="{12 + L:.0f}" y2="{ly}" stroke="{T["line"]}" stroke-width="2"/>'
                 f'<line class="draw" x1="12" y1="{ly}" x2="{12 + L:.0f}" y2="{ly}" stroke="{R(4)}" stroke-width="2.4" stroke-dasharray="{L:.0f}" style="--l:{L:.0f}px;animation-duration:2.4s;animation-delay:.8s"/>')
    parts.append(f'<rect class="packet" x="6" y="{ly - 6}" width="12" height="12" rx="2" fill="{R(5)}"/>')
    for i, (num, tag, title, desc) in enumerate(AGENT):
        x = 4 + i * sw
        d = 0.8 + i * 0.4
        human = tag == "APPROVE"
        parts.append(f'<rect class="pop" x="{x + 2:.1f}" y="{ly - 10}" width="20" height="20" rx="3" fill="{T["page"] if human else R(4)}" stroke="{R(4)}" stroke-width="2" style="animation-delay:{d:.2f}s"/>')
        parts.append(f'<g class="rise" style="animation-delay:{d + .1:.2f}s"><text class="a b" x="{x:.1f}" y="{ly + 40}" font-size="10.5">{num} {tag}</text>'
                     f'<text class="t b" x="{x:.1f}" y="{ly + 60}" font-size="13">{esc(title)}</text>'
                     + "".join(f'<text class="m" x="{x:.1f}" y="{ly + 82 + k * 17}" font-size="11">{esc(l)}</text>' for k, l in enumerate(desc)) + "</g>")
    gy = ly + 160
    parts.append(f'<text class="a b fade" x="4" y="{gy}" font-size="10.5" style="animation-delay:3.4s">GUARDRAILS</text>')
    parts.append(chips(GUARDS, 4, gy + 12, 3.5))
    css = (f".packet{{opacity:0;animation:packet 4.8s cubic-bezier(.6,0,.4,1) 3.6s infinite}}"
           f"@keyframes packet{{0%{{opacity:0;transform:translateX(0)}}8%{{opacity:1}}92%{{opacity:1}}100%{{opacity:0;transform:translateX({L:.0f}px)}}}}")
    return svg(W, int(chips.bottom) + 6, "\n".join(parts), css)


HIGHLIGHTS = [
    ("SCORING", "Explained score", "Ranks every case and shows the factors behind the number.", "Auditable by legal buyers"),
    ("FORECAST", "Predictive engine", "Flags cases likely to be issued soon, with watchlists and alerts.", "Reach the creditor first"),
    ("CONVERSION", "Opportunity engine", "Conversion score 0–100 with reasons read from movements.", "True data vs. closable deal"),
    ("AGENT", "Operator agent", "Request to curated lot: plan, approve, run under spend caps.", "Human control over cost"),
    ("ASSURANCE", "Independent auditor", "A separate code path re-checks every lot before delivery.", "Builder never grades itself"),
    ("EVALS", "Golden set", "Client, official and staff claims consolidated with evidence.", "Before/after on every change"),
    ("LLM", "JURIS IA", "LLM assistant for case reading and legal drafting.", "Court records, readable"),
    ("NATURAL LANGUAGE", "Smart search", "Portuguese queries parsed by tested rules, never guessed.", "User sees what was understood"),
]


def highlights() -> str:
    parts = [head("highlights", "grep -r 'in production' juriscan/")]
    cw, ch, gap = 231, 150, 12
    for i, (tag, title, desc, why) in enumerate(HIGHLIGHTS):
        r, c = divmod(i, 4)
        x, y = 4 + c * (cw + gap), 46 + r * (ch + gap)
        d = 0.4 + i * 0.16
        body = (f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="8" fill="{T["chip"]}" stroke="{T["line"]}"/>'
                f'<rect x="{x + cw - 34}" y="{y + 13}" width="6" height="6" rx="1" fill="{R(3)}"/><rect x="{x + cw - 25}" y="{y + 13}" width="6" height="6" rx="1" fill="{R(4)}"/><rect x="{x + cw - 16}" y="{y + 13}" width="6" height="6" rx="1" fill="{R(5)}"/>'
                f'<text class="a b" x="{x + 14}" y="{y + 22}" font-size="10.5">{esc(tag)}</text>'
                f'<text class="t b" x="{x + 14}" y="{y + 46}" font-size="14">{esc(title)}</text>')
        for k, ln in enumerate(wrap(desc, 30)[:3]):
            body += f'<text class="s" x="{x + 14}" y="{y + 70 + k * 17}" font-size="11.3">{esc(ln)}</text>'
        body += f'<text class="m" x="{x + 14}" y="{y + ch - 14}" font-size="10.8">→ {esc(why)}</text>'
        parts.append(f'<g class="rise" style="animation-delay:{d:.2f}s">{body}</g>')
    return svg(W, 46 + 2 * ch + gap + 6, "\n".join(parts))


PRINCIPLES = [
    ("Evidence over opinion.", "A number without a source does not ship; engine changes come with before/after", "metrics."),
    ("Agents with brakes.", "Plan first, spend after approval, audit with code that did not build the result.", ""),
    ("Privacy by design.", "LGPD, least privilege, audit trails, secrets out of git.", ""),
    ("AI-assisted engineering.", "I run parallel coding agents for review, audits and research, and I own every", "merge."),
]


def principles() -> str:
    parts = [head("how I work", "cat HOW_I_WORK.md")]
    t, y = 0.6, 58
    for a, b, c in PRINCIPLES:
        parts.append(f'<rect class="pop" x="4" y="{y - 10}" width="10" height="10" rx="2" fill="{R(4)}" style="animation-delay:{t:.2f}s"/>')
        s, t2 = typed(24, y, a, 13, T["text"], t, 700, cps=60)
        parts.append(s)
        parts.append(f'<text class="s fade" x="24" y="{y + 19}" font-size="12.3" style="animation-delay:{t2:.2f}s">{esc(b + (" " + c if c else ""))}</text>')
        t, y = t2 + 0.25, y + 46
    parts.append(f'<text class="m fade" x="4" y="{y + 4}" font-size="12" style="animation-delay:{t:.2f}s">BR · Fundador e engenheiro de IA da JURISCAN: inteligência sobre precatórios e RPVs com dados oficiais do CNJ.</text>')
    parts.append(f'<text class="m fade" x="4" y="{y + 24}" font-size="12" style="animation-delay:{t + .2:.2f}s">Practicing English every day, feedback welcome.</text>')
    return svg(W, y + 36, "\n".join(parts))


def section(label: str, cmd: str) -> str:
    return svg(W, 40, head(label, cmd))


PROJECTS = [
    ("juriscan", "Showcase", "AI engine over 60 Brazilian court data indices (DataJud/CNJ): LLM case reading, explained scoring and a B2B REST API.", ["Python", "FastAPI", "LLM"]),
    ("verified-autonomy-thesis", "Public", "The Verified Autonomy Thesis: engineering trustworthy agentic infrastructure for the next economy. Research monograph.", ["Research", "Agents", "EN/PT"]),
    ("rat-defensive-analysis-lab", "Public", "Defensive lab for malware analysis and threat detection, with YARA and Sigma rules.", ["YARA", "Sigma", "DFIR"]),
    ("safe-exploit-education-lab", "Public", "Educational, defensive security project: vulnerability analysis and detection engineering.", ["Security", "Detection"]),
]


def card(name: str, badge: str, desc: str, tags: list[str], idx: int) -> str:
    w, h = 470, 168
    d = 0.2 + idx * 0.3
    p = [f'<g class="rise" style="animation-delay:{d:.2f}s"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="8" fill="{T["chip"]}" stroke="{T["line"]}"/>'
         f'<rect x="{w - 46}" y="18" width="7" height="7" rx="1.5" fill="{R(3)}"/><rect x="{w - 35}" y="18" width="7" height="7" rx="1.5" fill="{R(4)}"/><rect x="{w - 24}" y="18" width="7" height="7" rx="1.5" fill="{R(5)}"/>'
         f'<rect x="18" y="20" width="11" height="13" rx="2" fill="none" stroke="{T["muted"]}" stroke-width="1.4"/>']
    s, t = typed(38, 32, name, 15, T["accent"], d + .3, 700, cps=32)
    p.append(s)
    bx = 38 + len(name) * 15 * .602 + 10
    p.append(f'<g class="fade" style="animation-delay:{t:.2f}s"><rect x="{bx:.0f}" y="19" width="{len(badge) * 6.6 + 14:.0f}" height="18" rx="9" fill="none" stroke="{T["line"]}"/>'
             f'<text class="m" x="{bx + 7:.0f}" y="32" font-size="10.5">{badge}</text></g>')
    for i, ln in enumerate(wrap(desc, 60)[:3]):
        p.append(f'<text class="s fade" x="18" y="{64 + i * 19}" font-size="12" style="animation-delay:{t + .1 + i * .1:.2f}s">{esc(ln)}</text>')
    x = 18
    for i, tg in enumerate(tags):
        p.append(f'<g class="fade" style="animation-delay:{t + .45 + i * .1:.2f}s"><circle cx="{x + 5}" cy="{h - 24}" r="5" fill="{R(4 - i % 2)}"/>'
                 f'<text class="t" x="{x + 15}" y="{h - 20}" font-size="11.5">{esc(tg)}</text></g>')
        x += len(tg) * 7 + 34
    p.append("</g>")
    return svg(w, h, "".join(p))


LINKS = [("linkedin", "LinkedIn", "rodrigo-fabricio-velozo"), ("website", "juriscan.com.br", "product · engineering"),
         ("showcase", "showcase", "github.com/RodrinexusIA/juriscan")]


def button(label: str, sub: str, idx: int) -> str:
    w, h = 300, 58
    d = 0.2 + idx * .18
    return svg(w, h, f'<g class="rise" style="animation-delay:{d:.2f}s"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="8" fill="{T["chip"]}" stroke="{T["line"]}"/>'
                     f'<rect class="blink" x="16" y="22" width="14" height="14" rx="3" fill="{T["accent"]}"/>'
                     f'<text class="t b" x="42" y="26" font-size="13.5">{esc(label)}</text><text class="m" x="42" y="43" font-size="10.5">{esc(sub)}</text>'
                     f'<text class="a" x="{w - 18}" y="35" font-size="15" text-anchor="end">↗</text></g>')


# ---------------------------------------------------------------- README
def asset(stem: str) -> str:
    """Files carry a content hash in their name, so browsers never show a stale cached copy."""
    return next(OUT.glob(f"{stem}.*.svg")).name


def pic(name: str, alt: str, width: str = "100%") -> str:
    lt, dk = asset(f"{name}-light"), asset(f"{name}-dark")
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="./assets/git/{lt}" />'
            f'<img src="./assets/git/{dk}" width="{width}" alt="{esc(alt)}" /></picture>')


def readme() -> str:
    cards = "\n  ".join(f'<a href="https://github.com/{USER}/{n}">{pic("card-" + n, n, "49%")}</a>' for n, *_ in PROJECTS)
    links = {"linkedin": "https://www.linkedin.com/in/rodrigo-fabricio-velozo-63256b37b", "website": "https://www.juriscan.com.br",
             "showcase": f"https://github.com/{USER}/juriscan"}
    btns = "\n  ".join(f'<a href="{links[s]}">{pic("btn-" + s, a, "32%")}</a>' for s, a, _ in LINKS)
    blocks = [
        pic("hero", "Rodrigo Fabrício Velozo · Founder & Applied AI Engineer @ JURISCAN"),
        pic("about", "About: founder and only engineer of JURISCAN, with recent engineering updates as a git log"),
        pic("metrics", "60 court data indices, 2,200+ automated tests, 5 engine layers, 1 engineer"),
        pic("stack", "Stack: Python, FastAPI, Celery, PostgreSQL, Redis, SQLAlchemy, Pydantic, pytest, LLM APIs, Next.js, React, TypeScript, Tailwind, Docker, Linux, Git, Railway, Sentry"),
        pic("stats", "GitHub stats and language breakdown"),
        pic("streak", "Contribution calendar and streaks"),
        pic("architecture", "JURISCAN architecture: sources, ingestion, intelligence, agents and QA, delivery"),
        pic("agentic", "Operator agent flow: request, read-only plan, human approval, budget-capped execution, independent audit, golden-set measurement"),
        pic("highlights", "Engineering highlights running in production at JURISCAN"),
        pic("product", "Product"),
        '<img src="./assets/engineering.png" width="100%" alt="JURISCAN engineering overview from juriscan.com.br" />',
        '<sub>Engineering section of <a href="https://www.juriscan.com.br">juriscan.com.br</a>. Product code is private to protect IP and personal data; the <a href="https://github.com/RodrinexusIA/juriscan">showcase repository</a> documents the engine.</sub>',
        pic("projects", "Projects"),
        cards,
        pic("principles", "How I work"),
        pic("connect", "Connect"),
        btns,
    ]
    return "\n\n".join(f'<p align="center">\n  {b}\n</p>' for b in blocks) + "\n"


def main() -> None:
    global T
    data = load_data("--offline" in sys.argv)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    total = 0
    for theme, pal in THEMES.items():
        T = pal
        random.seed(11)
        files = {
            "hero": hero(data), "about": about(), "metrics": metrics(), "stack": stack(), "stats": stats(data),
            "streak": streak(data), "architecture": architecture(), "agentic": agentic(), "highlights": highlights(),
            "principles": principles(), "product": section("product", "open https://www.juriscan.com.br"),
            "projects": section("projects", "gh repo list --pinned"), "connect": section("connect", "ssh rodrigo@juriscan"),
        }
        for i, p in enumerate(PROJECTS):
            files["card-" + p[0]] = card(*p, idx=i % 2)
        for i, (slug, a, b) in enumerate(LINKS):
            files["btn-" + slug] = button(a, b, i)
        for name, s in files.items():
            h = hashlib.sha1(s.encode("utf-8")).hexdigest()[:8]
            (OUT / f"{name}-{theme}.{h}.svg").write_text(s, encoding="utf-8")
            total += len(s)
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    print(f"{len(list(OUT.glob('*.svg')))} svgs, {total / 1024:.0f} KB total; README.md written")


if __name__ == "__main__":
    main()
