"""H · Minimal. One restrained layout in three finishes: Midnight, Ivory and Obsidian, each with a light
and a dark variant. Depth comes from light (soft radial glows), glass edges and fine grain, never from
ornament. Few elements, generous space, type does the work."""
from types import SimpleNamespace

from content import model
from core import (PULSE_CSS, Svg, about_md, arrow, avatar, esc, fit, fmt_k, header_comment, icon, initials,
                  line, pulse, rect, smooth_path, truncate, tw, wrap)

ASSET_DIR = "assets/cards"
W = 1200

PRESETS = {
    "midnight": {
        "label": "Midnight", "display": "geist_sb", "dtrack": -0.035,
        "dark": {"bg": "#06080F", "panel": ("#FFFFFF", 0.035), "edge": (("#FFFFFF", 0.20), ("#FFFFFF", 0.04)),
                 "t1": "#F4F6FB", "t2": "#A7B0C5", "t3": "#6A7390", "line": "#1B2133",
                 "glows": [("#2F5BFF", 0.34, 0.12, -0.15, 0.62), ("#7FB3FF", 0.12, 0.86, 0.05, 0.42),
                           ("#FFB27A", 0.13, 0.98, 1.15, 0.5)],
                 "accents": ["#86A8FF", "#8FE3CF", "#FFC4A0", "#C9BCFF", "#FFA3B5"], "dot": "#3DDC97",
                 "btn": ("#F4F6FB", "#06080F"), "grain": (1, 0.035), "name": ["#FFFFFF", "#C9D2EA"],
                 "glow_card": 0.22},
        "light": {"bg": "#F7F8FC", "panel": ("#FFFFFF", 0.75), "edge": (("#0B1220", 0.09), ("#0B1220", 0.06)),
                  "t1": "#0B1220", "t2": "#4A5368", "t3": "#8890A3", "line": "#E4E7EF",
                  "glows": [("#3B6BFF", 0.16, 0.12, -0.15, 0.62), ("#8EC5FF", 0.18, 0.86, 0.05, 0.42),
                            ("#FFB27A", 0.16, 0.98, 1.15, 0.5)],
                  "accents": ["#3557D6", "#0F8F78", "#C2653A", "#6D4BD8", "#C23B5A"], "dot": "#16A34A",
                  "btn": ("#0B1220", "#FFFFFF"), "grain": (0, 0.03), "name": ["#0B1220", "#3B4459"],
                  "glow_card": 0.14},
    },
    "ivory": {
        "label": "Ivory", "display": "serif", "dtrack": -0.005,
        "light": {"bg": "#F5F0E8", "panel": ("#FFFDF9", 0.72), "edge": (("#3B2F25", 0.10), ("#3B2F25", 0.06)),
                  "t1": "#1F1A16", "t2": "#5B5148", "t3": "#9A8F84", "line": "#E5DCCF",
                  "glows": [("#E6CFAE", 0.75, 0.08, -0.1, 0.6), ("#EFC9BB", 0.5, 0.96, 0.15, 0.45),
                            ("#CFDFCB", 0.6, 0.72, 1.2, 0.55)],
                  "accents": ["#8B5E3C", "#5E7B5A", "#9A4F4F", "#4F6A8A", "#7A6A4F"], "dot": "#5E7B5A",
                  "btn": ("#1F1A16", "#F5F0E8"), "grain": (0, 0.045), "name": None, "glow_card": 0.45},
        "dark": {"bg": "#13100D", "panel": ("#FFFFFF", 0.035), "edge": (("#FFFFFF", 0.16), ("#FFFFFF", 0.035)),
                 "t1": "#F3ECE2", "t2": "#BDB2A5", "t3": "#857B6F", "line": "#2A241E",
                 "glows": [("#6B4E33", 0.45, 0.08, -0.1, 0.6), ("#5A3430", 0.32, 0.96, 0.15, 0.45),
                           ("#34463A", 0.38, 0.72, 1.2, 0.55)],
                 "accents": ["#D9B38C", "#A9C4A2", "#E0A39A", "#A8BCD9", "#D8C9A8"], "dot": "#A9C4A2",
                 "btn": ("#F3ECE2", "#13100D"), "grain": (1, 0.04), "name": None, "glow_card": 0.30},
    },
    "obsidian": {
        "label": "Obsidian", "display": "geist_sb", "dtrack": -0.04,
        "dark": {"bg": "#000000", "panel": ("#FFFFFF", 0.03), "edge": (("#FFFFFF", 0.16), ("#FFFFFF", 0.03)),
                 "t1": "#FAFAFA", "t2": "#A1A1AA", "t3": "#6B6B74", "line": "#1C1C1F",
                 "glows": [("#FFFFFF", 0.07, 0.5, -0.45, 0.75)],
                 "accents": ["#6EE7F9", "#A78BFA", "#FCA5A5", "#86EFAC", "#FDE68A"], "dot": "#86EFAC",
                 "btn": ("#FAFAFA", "#000000"), "grain": (1, 0.03), "name": ["#FFFFFF", "#8E8E96", "#E9E9EE"],
                 "edge_light": ["#6EE7F9", "#A78BFA", "#FCA5A5"], "glow_card": 0.16, "metal": True},
        "light": {"bg": "#FFFFFF", "panel": ("#FAFAFA", 1.0), "edge": (("#000000", 0.09), ("#000000", 0.07)),
                  "t1": "#09090B", "t2": "#52525B", "t3": "#9A9AA3", "line": "#EDEDEF",
                  "glows": [("#000000", 0.035, 0.5, -0.45, 0.75)],
                  "accents": ["#0891B2", "#7C3AED", "#DC2626", "#16A34A", "#CA8A04"], "dot": "#16A34A",
                  "btn": ("#09090B", "#FFFFFF"), "grain": (0, 0.025), "name": ["#09090B", "#5A5A63", "#27272A"],
                  "edge_light": ["#0891B2", "#7C3AED", "#DC2626"], "glow_card": 0.10, "metal": True},
    },
}
CSS = (PULSE_CSS +
       "@keyframes drift{from{transform:translate(0,0)}to{transform:translate(46px,18px)}}"
       ".drift{animation:drift 22s ease-in-out infinite alternate}"
       "@keyframes breathe{from{opacity:.55}to{opacity:1}}"
       ".breathe{animation:breathe 7s ease-in-out infinite alternate}"
       "@keyframes roll{from{transform:translateY(0)}}"
       "@keyframes rise{from{opacity:0;transform:translateY(10px)}}"
       "@keyframes flowl{to{transform:translateX(-1200px)}}@keyframes flowr{from{transform:translateX(-1200px)}}"
       "@keyframes sheen{0%{transform:translateX(0)}22%,100%{transform:translateX(var(--d))}}"
       "@keyframes nudge{0%,70%,100%{transform:translate(0,0)}80%{transform:translate(2px,-2px)}}"
       "@keyframes slide{from{transform:translateX(-140px)}to{transform:translateX(140px)}}"
       "@keyframes trace{from{stroke-dashoffset:var(--L)}}")


def odometer(s, key, text, x, y, size, fill, delay=0.2, step=0.07, ident="o", tracking=0.0):
    """Draw a number whose digits roll up from 0 to their value once. The resting state (no animation)
    is the final number; non-digits stay still. Returns the end x."""
    lh = size * 1.2
    total = sum(tw(key, ch, size) + tracking for ch in text)
    s.defs.append(f'<clipPath id="od-{ident}"><rect x="{x - 4:.1f}" y="{y - size * 0.86:.1f}" width="{total + 8:.1f}" '
                  f'height="{size * 1.08:.1f}"/></clipPath>')
    parts, xx, k = [], x, 0
    for ch in text:
        w = tw(key, ch, size)
        if ch.isdigit():
            d = int(ch)
            strip = "".join(s.t(key, str(n), xx + w / 2, y + n * lh, size, fill, anchor="middle") for n in range(d + 1))
            if d:
                parts.append(f'<g transform="translate(0 {-d * lh:.1f})" style="animation:roll 1.5s '
                             f'{delay + k * step:.2f}s cubic-bezier(.2,.75,.15,1) backwards">{strip}</g>')
            else:
                parts.append(strip)
            k += 1
        else:
            parts.append(s.t(key, ch, xx, y, size, fill))
        xx += w + tracking
    s.add(f'<g clip-path="url(#od-{ident})">{"".join(parts)}</g>')
    return xx


def sheen(s, ident, x, y, w, h, color="#FFFFFF", alpha=0.35, every=7.0, delay=0.0, band=220, clip=None):
    """A soft band of light that glides across (x, y, w, h) every few seconds."""
    s.defs.append(f'<linearGradient id="sh-{ident}" x1="0" x2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/>'
                  f'<stop offset=".5" stop-color="{color}" stop-opacity="{alpha}"/><stop offset="1" stop-color="{color}" '
                  f'stop-opacity="0"/></linearGradient>')
    cp = clip or f"shc-{ident}"
    if not clip:
        s.defs.append(f'<clipPath id="{cp}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(h / 2, 24)}"/></clipPath>')
    s.add(f'<g clip-path="url(#{cp})"><rect x="{x - band - 20:.0f}" y="{y}" width="{band}" height="{h}" '
          f'fill="url(#sh-{ident})" transform="skewX(-18)" style="--d:{w + band * 2 + 80:.0f}px;'
          f'animation:sheen {every}s {delay}s ease-in-out infinite"/></g>')


def waves(s, t, w, h, ident):
    """Flowing data lines: long smooth waves drifting in opposite directions, looping seamlessly."""
    import math
    out = []
    specs = [(0.58, 26, 600, 0.0, "flowl", 38, t["accents"][0]), (0.66, 18, 400, 1.3, "flowr", 52, t["accents"][1]),
             (0.74, 12, 300, 2.1, "flowl", 70, t["accents"][2])]
    a = 0.16 if t["bg"] < "#8" else 0.13
    for k, (fy, amp, period, ph, anim, dur, col) in enumerate(specs):
        pts = []
        for xx in range(0, 2 * w + 1, 20):
            pts.append(f"{xx},{h * fy + amp * math.sin(2 * math.pi * xx / period + ph):.1f}")
        out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="1.3" '
                   f'stroke-opacity="{a}" style="animation:{anim} {dur}s linear infinite"/>')
    s.add(f'<g clip-path="url(#cl-{ident})">{"".join(out)}</g>')


def glyph(name, x, y, size, fill, bg):
    """Generic marks for tools without a public logo, drawn on a 24-unit grid to sit beside Simple Icons."""
    k = size / 24
    def R(a, b, w, h, r=1.5):
        return f'<rect x="{x + a * k:.1f}" y="{y + b * k:.1f}" width="{w * k:.1f}" height="{h * k:.1f}" rx="{r * k:.1f}" fill="{fill}"/>'
    def C(a, b, r, f=None):
        return f'<circle cx="{x + a * k:.1f}" cy="{y + b * k:.1f}" r="{r * k:.1f}" fill="{f or fill}"/>'
    def S(d, wdt=2.2):
        return (f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" d="{d}" fill="none" stroke="{fill}" '
                f'stroke-width="{wdt}" stroke-linecap="round" stroke-linejoin="round"/>')
    if name == "db":
        return R(3, 3, 18, 5, 2.5) + R(3, 9.5, 18, 5, 2.5) + R(3, 16, 18, 5, 2.5)
    if name == "code":
        return S("M8 6 2.5 12 8 18M16 6l5.5 6-5.5 6M13.5 4.5l-3 15")
    if name == "bars":
        return R(3, 13, 4.5, 8) + R(9.75, 8, 4.5, 13) + R(16.5, 3, 4.5, 18)
    if name == "grid":
        return "".join(R(3 + i * 6.5, 3 + j * 6.5, 5, 5, 1) for i in range(3) for j in range(3))
    if name == "cloud":
        return C(8.5, 13.5, 5) + C(14, 10, 6.5) + C(18.5, 14.5, 4) + R(4, 14, 17, 6, 3)
    if name == "sigma":
        return S("M18 4H6l7 8-7 8h12", 2.4)
    if name == "funnel":
        return f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" d="M3 4h18l-7 8.5V20l-4-2v-5.5z" fill="{fill}"/>'
    if name == "pivot":
        return R(3, 3, 18, 4.5, 1) + R(3, 9, 4.5, 12, 1) + R(9, 9, 12, 12, 1.5)
    if name == "flow":
        return S("M6 7.5 12 16.5 18 7.5", 2) + C(6, 6, 3) + C(18, 6, 3) + C(12, 18, 3)
    if name == "check":
        return C(12, 12, 9.5) + (f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" d="M7.5 12.2l3 3 6-6.4" '
                                 f'fill="none" stroke="{bg}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    if name == "schema":
        return R(2.5, 3, 9, 7, 1.5) + R(12.5, 14, 9, 7, 1.5) + S("M7 10v7.5h5.5", 2)
    if name == "board":
        return C(5, 12, 3) + C(12, 12, 3) + C(19, 12, 3)
    if name == "globe":
        return S("M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M3 12h18M12 3c2.6 2.7 3.8 5.7 3.8 9s-1.2 6.3-3.8 9M12 3c-2.6 2.7-3.8 5.7-3.8 9s1.2 6.3 3.8 9", 1.8)
    return C(12, 12, 4)


# name -> (kind, value, brand colour). Simple Icons hexes, with readable stand-ins where the official
# colour is near-black (pandas, NumPy, AWS) and recognisable product colours for the drawn marks.
TOOLS = {
    "sql": ("glyph", "db", "#E8A33D"), "sql server": ("glyph", "db", "#CC2927"), "t-sql": ("glyph", "code", "#CC2927"),
    "python": ("icon", "python", "#3776AB"), "sheets & apps script": ("icon", "googlesheets", "#34A853"),
    "pandas": ("icon", "pandas", "#E70488"), "numpy": ("icon", "numpy", "#4DABCF"), "mysql": ("icon", "mysql", "#4479A1"),
    "postgresql": ("icon", "postgresql", "#4169E1"), "power bi": ("glyph", "bars", "#F2C811"),
    "excel": ("glyph", "grid", "#21A366"), "amazon quicksight": ("icon", "amazonwebservices", "#FF9900"),
    "salesforce": ("icon", "salesforce", "#00A1E0"), "tableau": ("icon", "tableau", "#E97627"),
    "etl": ("glyph", "flow", "#8B5CF6"), "data cleaning & validation": ("glyph", "check", "#10B981"),
    "data validation": ("glyph", "check", "#10B981"), "data modeling": ("glyph", "schema", "#06B6D4"),
    "star schema": ("glyph", "schema", "#06B6D4"), "kpi design": ("glyph", "bars", "#EC4899"),
    "databricks": ("icon", "databricks", "#FF3621"), "git": ("icon", "git", "#F05032"),
    "aws s3": ("icon", "amazons3", "#569A31"), "pyspark": ("icon", "apachespark", "#E25A1C"),
    "dax": ("glyph", "sigma", "#F59E0B"), "power query": ("glyph", "funnel", "#21A366"),
    "power pivot": ("glyph", "pivot", "#21A366"), "looker studio": ("icon", "looker", "#4285F4"),
    "snowflake": ("icon", "snowflake", "#29B5E8"), "dbt": ("icon", "dbt", "#FF694B"),
    "azure blob": ("glyph", "cloud", "#0078D4"), "jira": ("icon", "jira", "#0052CC"),
    "monday.com": ("glyph", "board", "#FF3D57"), "chatgpt": ("icon", "openai", "#10A37F"),
    "claude": ("icon", "claude", "#D97757"),
}


def _lum(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def tuned(hexc, bg, target=3.0):
    """Nudge a brand colour toward white (dark themes) or black (light themes) until it reads."""
    dark = _lum(bg) < 0.3
    base = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    to = 255 if dark else 0
    for k in range(0, 11):
        c = "#" + "".join(f"{round(v + (to - v) * k / 10):02X}" for v in base)
        la, lb = sorted((_lum(c), _lum(bg)), reverse=True)
        if (la + 0.05) / (lb + 0.05) >= (target if dark else 2.2):
            return c
    return c


def tool(it):
    """Resolve a tool's mark and colour from the item (icon/glyph/color keys) or the TOOLS table."""
    known = TOOLS.get(it["name"].lower())
    kind = "icon" if it.get("icon") else ("glyph" if it.get("glyph") else (known[0] if known else "glyph"))
    val = it.get("icon") or it.get("glyph") or (known[1] if known else "")
    col = it.get("color") or (known[2] if known else None)
    return kind, val, col


def mark(it, x, y, size, fill, bg):
    kind, val, _ = tool(it)
    if kind == "icon" and val:
        return icon(val, x, y, size, fill)
    return glyph(val, x, y, size, fill, bg)


def tile(it, x, y, size, t, fallback):
    """App-icon style: the mark in its brand colour on a soft tint of the same colour."""
    _, _, col = tool(it)
    col = tuned(col, t["bg"]) if col else fallback
    pad = size * 0.2
    return (rect(x, y, size, size, size * 0.28, col, extra=f' fill-opacity="{0.16 if _lum(t["bg"]) < 0.3 else 0.13}"')
            + mark(it, x + pad, y + pad, size - 2 * pad, col, t["bg"]))


def surface(s, t, w, h, rx=24, glows=None, grain=False, ident="c", edge_light=False):
    s.css.append(CSS)
    s.defs.append(f'<clipPath id="cl-{ident}"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>')
    (c0, a0), (c1, a1) = t["edge"]
    s.defs.append(f'<linearGradient id="eg-{ident}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c0}" '
                  f'stop-opacity="{a0}"/><stop offset="1" stop-color="{c1}" stop-opacity="{a1}"/></linearGradient>')
    body = [rect(0, 0, w, h, 0, t["bg"])]
    gl = []
    for k, (col, a, fx, fy, fr) in enumerate(glows if glows is not None else t["glows"]):
        gid = f"gl-{ident}-{k}"
        s.defs.append(f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{w * fx:.0f}" cy="{h * fy:.0f}" '
                      f'r="{w * fr:.0f}"><stop offset="0" stop-color="{col}" stop-opacity="{a}"/><stop offset="1" '
                      f'stop-color="{col}" stop-opacity="0"/></radialGradient>')
        gl.append(f'<rect x="-60" y="-60" width="{w + 120}" height="{h + 120}" fill="url(#{gid})"/>')
    body.append(f'<g class="drift">{"".join(gl)}</g>' if ident == "hero" else f'<g class="breathe">{"".join(gl)}</g>')
    if grain:
        g, ga = t["grain"]
        s.defs.append(f'<filter id="gr-{ident}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
                      f'baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 {g} '
                      f'0 0 0 0 {g} 0 0 0 0 {g} 0 0 0 {ga * 2:.3f} 0"/></filter>')
        body.append(f'<rect width="{w}" height="{h}" filter="url(#gr-{ident})"/>')
    s.add(f'<g clip-path="url(#cl-{ident})">{"".join(body)}</g>')
    s.add(rect(0.75, 0.75, w - 1.5, h - 1.5, rx, "none", f"url(#eg-{ident})", 1.5))
    if edge_light and t.get("edge_light"):
        cs = t["edge_light"]
        s.defs.append(f'<linearGradient id="el-{ident}" x1="0" x2="1"><stop offset="0" stop-color="{cs[0]}" stop-opacity="0"/>'
                      f'<stop offset=".3" stop-color="{cs[0]}"/><stop offset=".55" stop-color="{cs[1]}"/>'
                      f'<stop offset=".8" stop-color="{cs[2]}"/><stop offset="1" stop-color="{cs[2]}" stop-opacity="0"/>'
                      f'</linearGradient>')
        s.add(f'<rect x="{w * 0.12:.0f}" y="0" width="{w * 0.76:.0f}" height="1.6" fill="url(#el-{ident})" '
              f'style="animation:slide 9s ease-in-out infinite alternate"/>')


def glass(s, t, x, y, w, h, rx, ident):
    col, a = t["panel"]
    s.add(rect(x, y, w, h, rx, col, extra=f' fill-opacity="{a}"'))
    s.add(rect(x + 0.75, y + 0.75, w - 1.5, h - 1.5, rx, "none", f"url(#eg-{ident})", 1.2))


def name_fill(s, t, ident):
    stops = t.get("name")
    if not stops:
        return t["t1"]
    st = "".join(f'<stop offset="{k / (len(stops) - 1):.2f}" stop-color="{c}"/>' for k, c in enumerate(stops))
    s.defs.append(f'<linearGradient id="nm-{ident}" x1="0" y1="0" x2="0" y2="1">{st}</linearGradient>')
    return f"url(#nm-{ident})"


def metric_fill(s, t, col, ident):
    if t.get("metal"):
        s.defs.append(f'<linearGradient id="mt-{ident}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["t1"]}"/>'
                      f'<stop offset="1" stop-color="{col}"/></linearGradient>')
        return f"url(#mt-{ident})"
    return col


# ------------------------------------------------------------------ cards

def hero(m, P, t):
    H = 520
    s = Svg(W, H, f"{m.name}, {m.cls}", m.tagline)
    surface(s, t, W, H, 28, grain=True, ident="hero", edge_light=True)
    waves(s, t, W, H, "hero")
    df, dtr = P["display"], P["dtrack"]
    if m.status:
        cw = tw("geist_md", m.status, 14) + 46
        glass(s, t, 64, 52, cw, 34, 17, "hero")
        s.add(pulse(64 + 19, 69, 4, t["dot"], 2.8))
        s.add(s.t("geist_md", m.status, 64 + 32, 74, 14, t["t2"]))
    if m.location or m.attrs:
        loc = dict(m.attrs).get("BASE") or m.location
        s.add(s.t("geist", loc, W - 64, 74, 14, t["t3"], anchor="end"))

    ax, ay, r = 152, 236, 84
    s.defs.append(f'<radialGradient id="halo" gradientUnits="userSpaceOnUse" cx="{ax}" cy="{ay}" r="{r * 1.9:.0f}">'
                  f'<stop offset="0.45" stop-color="{t["accents"][0]}" stop-opacity="0.28"/>'
                  f'<stop offset="1" stop-color="{t["accents"][0]}" stop-opacity="0"/></radialGradient>')
    s.add(f'<circle cx="{ax}" cy="{ay}" r="{r * 1.9:.0f}" fill="url(#halo)"/>')
    s.add(f'<circle cx="{ax}" cy="{ay}" r="{r + 5}" fill="none" stroke="url(#eg-hero)" stroke-width="1.5"/>')
    img = avatar(s, m.d, ax, ay, r, "me")
    s.add(img or s.t(df, initials(m.name), ax, ay + 18, 52, t["t1"], anchor="middle"))

    x0 = 282
    ns = fit(df, m.name, 76 if df == "serif" else 70, W - 64 - x0, dtr)
    s.add(s.t(df, m.name, x0 - 3, 222, ns, name_fill(s, t, "hero"), tracking=dtr * ns))
    s.defs.append(f'<clipPath id="nmc">{s.t(df, m.name, x0 - 3, 222, ns, "#fff", tracking=dtr * ns)}</clipPath>')
    nw = tw(df, m.name, ns, dtr * ns)
    sheen(s, "name", x0 - 3, 222 - ns, nw + 6, ns * 1.25, "#FFFFFF", 0.55 if t["bg"] < "#8" else 0.7, every=7.5,
          delay=1.2, band=160, clip="nmc")
    s.add(s.t("geist_md", m.cls, x0, 262, 20, t["t2"], tracking=-0.2))
    y = 300
    for ln in wrap("geist", m.tagline, 17.5, 780, 2):
        s.add(s.t("geist", ln, x0, y, 17.5, t["t3"]))
        y += 27
    now = m.c.get("now")
    if now:
        lw = tw("geist_md", "Now", 12.5) + 20
        s.add(rect(x0, y + 4, lw, 24, 12, t["accents"][0], extra=' fill-opacity="0.16"'))
        s.add(s.t("geist_md", "Now", x0 + 10, y + 20.5, 12.5, t["accents"][0]))
        s.add(s.t("geist", now, x0 + lw + 10, y + 21, 15, t["t2"]))

    dy = 404
    s.defs.append(f'<linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="{t["t3"]}" stop-opacity="0"/>'
                  f'<stop offset=".5" stop-color="{t["t3"]}" stop-opacity=".45"/><stop offset="1" stop-color="{t["t3"]}" '
                  f'stop-opacity="0"/></linearGradient>')
    s.add(rect(64, dy, W - 128, 1, 0, "url(#hl)"))
    stats = [(f"{m.total:,}", "contributions, last 12 months"), (f"{m.streak}", "day streak"),
             (f"{m.active}", "active days"), (f"{m.repos}", "public repositories")]
    colw = (W - 128) / len(stats)
    for i, (val, lab) in enumerate(stats):
        sx = 64 + i * colw + (28 if i else 0)
        if i:
            s.add(line(64 + i * colw, dy + 30, 64 + i * colw, dy + 86, t["line"]))
        vs = 38 if df == "serif" else 34
        end = odometer(s, df, val, sx - 1, dy + 60, vs, t["t1"], delay=0.35 + i * 0.18, ident=f"st{i}")
        s.add(s.t("geist", lab, sx, dy + 86, 13.5, t["t3"]))
        if i == 0 and len(m.weekly) > 1:
            vx = end + 18
            pts = [(vx + 120 * k / (len(m.weekly) - 1), dy + 58 - 24 * v / (max(m.weekly) or 1))
                   for k, v in enumerate(m.weekly)]
            path = smooth_path(pts, floor=dy + 58)
            plen = sum(((pts[k + 1][0] - pts[k][0]) ** 2 + (pts[k + 1][1] - pts[k][1]) ** 2) ** 0.5
                       for k in range(len(pts) - 1)) * 1.1
            s.add(f'<path d="{path}" fill="none" stroke="{t["accents"][0]}" stroke-width="1.6" stroke-linecap="round" '
                  f'opacity="0.9" style="stroke-dasharray:{plen:.0f};--L:{plen:.0f};animation:trace 2.2s .5s ease-out backwards"/>')
            s.add(f'<circle r="3.2" fill="{t["accents"][0]}" opacity="0.95"><animateMotion dur="6s" begin="2.7s" '
                  f'repeatCount="indefinite" path="{path}"/><animate attributeName="opacity" values="0;1;1;0" '
                  f'keyTimes="0;0.1;0.9;1" dur="6s" begin="2.7s" repeatCount="indefinite"/></circle>')
    return s.render()


def button(item, primary, t):
    H, fs = 52, 16
    w = 22 + 18 + 10 + tw("geist_md", item["label"], fs) + 24
    s = Svg(round(w), H, item["label"])
    s.css.append(CSS)
    (c0, a0), (c1, a1) = t["edge"]
    s.defs.append(f'<linearGradient id="eg-b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c0}" '
                  f'stop-opacity="{a0 * 1.4:.2f}"/><stop offset="1" stop-color="{c1}" stop-opacity="{a1}"/></linearGradient>')
    if primary:
        s.add(rect(0, 0, w, H, H / 2, t["btn"][0]))
        sheen(s, "btn", 0, 0, w, H, t["btn"][1] if t["bg"] >= "#8" else "#FFFFFF", 0.22 if t["bg"] >= "#8" else 0.45,
              every=6.5, delay=2.0, band=70)
        fg, ic = t["btn"][1], t["btn"][1]
    else:
        col, a = t["panel"]
        s.add(rect(0, 0, w, H, H / 2, t["bg"]))
        s.add(rect(0, 0, w, H, H / 2, col, extra=f' fill-opacity="{min(1, a * 2.5):.2f}"'))
        s.add(rect(0.75, 0.75, w - 1.5, H - 1.5, H / 2 - 0.75, "none", "url(#eg-b)", 1.3))
        fg, ic = t["t1"], t["t2"]
    if item.get("icon"):
        s.add(icon(item["icon"], 22, (H - 18) / 2, 18, ic))
    elif item.get("glyph"):
        s.add(glyph(item["glyph"], 22, (H - 18) / 2, 18, ic, t["bg"]))
    else:
        s.add(rect(24, H / 2 - 9, 13, 17, 2.5, "none", ic, 1.6))
    s.add(s.t("geist_md", item["label"], 50, H / 2 + 5.6, fs, fg, tracking=-0.1))
    return s.render()


def heading(P, t, title, right=""):
    s = Svg(W, 78, title)
    s.add(s.t(P["display"], title, 0, 52, 32 if P["display"] == "serif" else 28, t["t1"],
              tracking=P["dtrack"] * 30))
    if right:
        s.add(s.t("geist", right, W, 50, 14, t["t3"], anchor="end"))
    return s.render()


def project(mi, i, P, t, side):
    """side: 'wide' spans the row; 'left'/'right' are 600 wide with the 16px gutter split between them."""
    wide = side == "wide"
    cw, H, GB = (W if wide else 592), (290 if wide else 280), 14
    ox = 8 if side == "right" else 0
    s = Svg(W if wide else 600, H + GB, f'{mi["title"]}: {mi.get("metric", "")} {mi.get("metric_label", "")}')
    s.add(f'<g transform="translate({ox} 0)">')
    acc = t["accents"][(i - 1) % len(t["accents"])]
    ga = t["glow_card"]
    surface(s, t, cw, H, 24, glows=[(acc, ga, 0.95, -0.05, 0.62 if not wide else 0.45),
                                    (acc, ga * 0.35, 0.0, 1.1, 0.5 if not wide else 0.35)], ident=f"p{i}")
    df, dtr = P["display"], P["dtrack"]
    s.add(s.t("geist_md", mi.get("category", ""), 32, 50, 14, t["t3"]))
    s.add(f'<circle cx="{cw - 46}" cy="44" r="17" fill="none" stroke="url(#eg-p{i})" stroke-width="1.3"/>')
    s.add(f'<g style="animation:nudge 3.6s {0.4 * i:.1f}s ease-in-out infinite">{arrow(cw - 46, 44, 10, t["t2"], 1.6)}</g>')
    metric = mi.get("metric") or ""
    ms = 80 if wide else 62
    if df == "serif":
        ms += 8
    ms = fit(df, metric, ms, cw - 64, dtr)
    my = 150 if wide else 142
    odometer(s, df, metric, 30, my, ms, metric_fill(s, t, acc, f"p{i}"), delay=0.3 + 0.15 * i, ident=f"p{i}")
    lab = mi.get("metric_label", "")
    s.add(s.t("geist", truncate("geist", lab, 16, cw - 64), 32, my + 34, 16, t["t2"]))
    reserve = (tw("geist_md", "In progress", 12.5) + 40) if mi.get("status") == "in progress" else (
        90 if mi.get("stars") else 0)
    s.add(s.t("geist_sb", truncate("geist_sb", mi["title"], 21, cw - 64, -0.3), 32, H - 72, 21, t["t1"], tracking=-0.3))
    tx, limit = 32, cw - 32 - reserve
    for tag in mi.get("stack", [])[:4]:
        wtag = 22 + 7 + tw("geist", tag, 13.5) + 16
        if tx + wtag - 16 > limit:
            break
        s.add(tile({"name": tag}, tx, H - 52, 22, t, t["t3"]))
        s.add(s.t("geist", tag, tx + 29, H - 36, 13.5, t["t2"]))
        tx += wtag
    if wide and mi.get("summary"):
        sx = cw * 0.55
        s.add(rect(sx - 28, 92, 1, 120, 0, t["line"]))
        for j, ln in enumerate(wrap("geist", mi["summary"], 16.5, cw - sx - 40, 4)):
            s.add(s.t("geist", ln, sx, 112 + j * 26, 16.5, t["t2"]))
    if mi.get("status") == "in progress":
        lw = tw("geist_md", "In progress", 12.5) + 22
        s.add(rect(cw - 32 - lw, H - 56, lw, 26, 13, acc, extra=' fill-opacity="0.16"'))
        s.add(s.t("geist_md", "In progress", cw - 32 - lw / 2, H - 38.5, 12.5, acc, anchor="middle"))
    elif mi.get("stars"):
        s.add(s.t("geist", f'{mi["stars"]} stars', cw - 32, H - 36, 14, t["t3"], anchor="end"))
    s.add("</g>")
    return s.render()


def experience(m, P, t):
    stages = m.campaign
    rh = 58
    H = 100 + rh * len(stages) + 18
    s = Svg(W, H, "Experience: " + "; ".join(f'{st["when"]} {st["title"]}, {st["org"]}' for st in stages))
    surface(s, t, W, H, 24, glows=[(t["accents"][1], t["glow_card"] * 0.5, 1.0, -0.1, 0.45)], ident="ex")
    s.add(s.t(P["display"], "Experience", 40, 62, 28 if P["display"] == "serif" else 24, t["t1"],
              tracking=P["dtrack"] * 26))
    for r, st in enumerate(stages):
        y = 96 + rh * r
        s.add(f'<g style="animation:rise .8s {0.15 + 0.09 * r:.2f}s cubic-bezier(.2,.7,.2,1) backwards">')
        s.add(line(40, y, W - 40, y, t["line"]))
        s.add(s.t("gmono", st["when"], 40, y + 36, 13.5, t["t3"]))
        s.add(s.t("geist_sb", st["title"], 230, y + 36, 17, t["t1"], tracking=-0.2))
        s.add(s.t("geist", st["org"], 230 + tw("geist_sb", st["title"], 17, -0.2) + 14, y + 36, 16, t["t2"]))
        if st["status"] == "in progress":
            s.add(pulse(W - 52, y + 30, 4, t["dot"], 2.8))
            s.add(s.t("geist_md", "In progress", W - 66, y + 35, 13.5, t["t2"], anchor="end"))
        s.add("</g>")
    return s.render()


def toolkit(m, P, t):
    groups = [g for g in m.inventory if any(it["lvl"] for it in g["items"])] or m.inventory
    extra = [g for g in m.inventory if g not in groups]
    n = max(1, len(groups))
    rows = max((len(g["items"]) for g in groups), default=0)
    lh = 34
    colw = (W - 80) / n
    ex_rows = []
    for g in extra:
        xx, line_items, rows_g = 40 + tw("geist_md", g["group"], 13.5) + 28, [], []
        x_start = xx
        for it in g["items"]:
            wi = 24 + 9 + tw("geist", it["name"], 15) + 26
            if xx + wi > W - 40 and line_items:
                rows_g.append(line_items)
                line_items, xx = [], x_start
            line_items.append((xx, it))
            xx += wi
        rows_g.append(line_items)
        ex_rows.append((g, rows_g))
    H = 118 + rows * lh + 22 + sum(34 + 32 * len(r) for _, r in ex_rows)
    s = Svg(W, H, "Toolkit: " + "; ".join(f'{g["group"]}: {", ".join(it["name"] for it in g["items"])}' for g in groups))
    surface(s, t, W, H, 24, glows=[(t["accents"][3], t["glow_card"] * 0.5, 0.0, 1.1, 0.45)], ident="tk")
    s.add(s.t(P["display"], "Toolkit", 40, 62, 28 if P["display"] == "serif" else 24, t["t1"], tracking=P["dtrack"] * 26))
    lx = W - 40
    for lab, col in (("learning", t["t3"]), ("intermediate", t["t2"]), ("advanced", t["t1"])):
        lx -= tw("geist", lab, 13)
        s.add(s.t("geist", lab, lx, 58, 13, t["t3"]))
        lx -= 12
        s.add(f'<circle cx="{lx}" cy="53.5" r="3.5" fill="{col}"/>')
        lx -= 20
    for gi, g in enumerate(groups):
        x = 40 + gi * colw
        if gi:
            s.add("</g>")
        s.add(f'<g style="animation:rise .8s {0.15 + 0.12 * gi:.2f}s cubic-bezier(.2,.7,.2,1) backwards">')
        s.add(s.t("geist_md", g["group"], x, 104, 13.5, t["t3"]))
        for j, it in enumerate(sorted(g["items"], key=lambda it: -it["lvl"])):
            col = {3: t["t1"], 2: t["t2"], 1: t["t3"]}.get(it["lvl"], t["t2"])
            font = "geist_md" if it["lvl"] == 3 else "geist"
            yy = 140 + j * lh
            s.add(tile(it, x, yy - 19, 26, t, col))
            s.add(s.t(font, truncate(font, it["name"], 16, colw - 60), x + 36, yy, 16, col))
    if groups:
        s.add("</g>")
    y = 140 + rows * lh - 4
    for g, rows_g in ex_rows:
        s.add(line(40, y - 4, W - 40, y - 4, t["line"]))
        s.add(s.t("geist_md", g["group"], 40, y + 30, 13.5, t["t3"]))
        for r, items in enumerate(rows_g):
            for xx, it in items:
                s.add(tile(it, xx, y + 30 + r * 32 - 17, 24, t, t["t2"]))
                s.add(s.t("geist", it["name"], xx + 33, y + 30 + r * 32, 15, t["t2"]))
        y += 34 + 32 * len(rows_g)
    return s.render()


def cert(a, i, n, P, t):
    CW, H = 400, 150
    left = 0 if i == 1 else (8 if i == n else 4)
    w = 392
    s = Svg(CW, H + 12, f'{a["title"]}, {a["issuer"]}, {a["date"]}')
    s.add(f'<g transform="translate({left} 0)">')
    surface(s, t, w, H, 20, glows=[(t["accents"][(i + 1) % 5], t["glow_card"] * 0.6, 1.0, -0.2, 0.7)], ident=f"c{i}")
    sheen(s, f"c{i}", 0, 0, w, H, "#FFFFFF", 0.10 if t["bg"] < "#8" else 0.45, every=9.0, delay=1.5 + 1.2 * i,
          band=150, clip=f"cl-c{i}")
    s.add(s.t("geist", a["issuer"], 26, 40, 13.5, t["t3"]))
    for j, ln in enumerate(wrap("geist_sb", a["title"], 17, w - 52, 2)):
        s.add(s.t("geist_sb", ln, 26, 74 + j * 23, 17, t["t1"], tracking=-0.2))
    s.add(s.t("geist", a["date"], 26, H - 24, 13.5, t["t3"]))
    s.add(f'<circle cx="{w - 38}" cy="{H - 30}" r="15" fill="none" stroke="url(#eg-c{i})" stroke-width="1.3"/>')
    s.add(arrow(w - 38, H - 30, 9, t["t2"], 1.5))
    s.add("</g>")
    return s.render()


def footer(m, P, t):
    H = 96
    s = Svg(W, H, "Footer")
    s.add(s.t(P["display"], m.name, W / 2, 46, 22 if P["display"] == "serif" else 18, t["t2"], anchor="middle",
              tracking=P["dtrack"] * 20))
    s.add(s.t("geist", f"Updated daily from GitHub · {m.updated.strftime('%d %b %Y').lstrip('0')}", W / 2, 74, 13,
              t["t3"], anchor="middle"))
    return s.render()


def build_preset(key, d, c):
    P = PRESETS[key]
    m = model(d, c)
    ms = m.missions
    assets = {}
    for th in ("dark", "light"):
        t = P[th]
        cards = {"hero": hero(m, P, t), "s-work": heading(P, t, "Selected work", f"{len(ms)} projects"),
                 "experience": experience(m, P, t), "toolkit": toolkit(m, P, t),
                 "s-certs": heading(P, t, "Certifications", f"next: {m.next_cert}" if m.next_cert else ""),
                 "footer": footer(m, P, t)}
        for i, mi in enumerate(ms, 1):
            # one wide feature card, then pairs; an odd one out at the end also goes wide
            rest = len(ms) - 1
            if i == 1 or (i == len(ms) and rest % 2 == 1):
                side = "wide"
            else:
                side = "left" if (i - 2) % 2 == 0 else "right"
            cards[f"work-{i}"] = project(mi, i, P, t, side)
        for i, a in enumerate(m.achievements, 1):
            cards[f"cert-{i}"] = cert(a, i, len(m.achievements), P, t)
        for i, it in enumerate(m.contact):
            cards[f"btn-{i}"] = button(it, i == 0, t)
        for k, v in cards.items():
            assets.setdefault(k, {})[th] = v

    def one(name, alt, attr='width="100%"'):
        return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./{ASSET_DIR}/{name}-dark.svg">'
                f'<source media="(prefers-color-scheme: light)" srcset="./{ASSET_DIR}/{name}-light.svg">'
                f'<img alt="{esc(alt)}" src="./{ASSET_DIR}/{name}-dark.svg" {attr}></picture>')

    from content import gallery_line
    md = [header_comment(key), one("hero", f"{m.name}, {m.cls}"), ""]
    h = 'height="40"'
    md += ['<p align="center">', "  " + "&nbsp;\n  ".join(
        f'<a href="{esc(it["url"])}">{one(f"btn-{i}", it["label"], h)}</a>' for i, it in enumerate(m.contact)), "</p>", ""]
    md += [c.get("about_short") or about_md(c), "", one("s-work", "Selected work"), ""]
    cells = []
    for i, mi in enumerate(ms, 1):
        wide = i == 1 or (i == len(ms) and (len(ms) - 1) % 2 == 1)
        cells.append(f'<a href="{esc(mi["url"])}">{one(f"work-{i}", mi["title"], "width=" + chr(34) + ("100%" if wide else "50%") + chr(34))}</a>')
    md += ["<p>" + "".join(cells) + "</p>", "", one("experience", "Experience"), "", one("toolkit", "Toolkit"), ""]
    if m.achievements:
        wattr = f'width="{100 / len(m.achievements):.3f}%"'
        md += [one("s-certs", "Certifications"), "",
               "<p>" + "".join(f'<a href="{esc(a["url"])}">{one(f"cert-{i}", a["title"], wattr)}</a>'
                               for i, a in enumerate(m.achievements, 1)) + "</p>", ""]
    md += [one("footer", "Footer"), "", gallery_line(m, key), ""]
    return assets, "\n".join(md)


def make(key):
    return SimpleNamespace(NAME=key, ASSET_DIR=ASSET_DIR, build=lambda d, c: build_preset(key, d, c))


midnight, ivory, obsidian = make("midnight"), make("ivory"), make("obsidian")
