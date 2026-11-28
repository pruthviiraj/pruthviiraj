"""Shared engine: fonts, SVG plumbing, GitHub data. Designs live in designs/."""
import base64
import datetime as dt
import html
import io
import json
import math
import random
import re
import sys
import urllib.request

import pathlib
from fontTools import subset
from fontTools.ttLib import TTFont

SKIN = pathlib.Path(__file__).resolve().parent
ICON_CDN = "https://cdn.jsdelivr.net/npm/simple-icons@13.21.0/icons/{}.svg"

SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
FONT_FILES = {
    "bodoni":   ("bodoni-display-400-normal.woff2", "Didot,'Bodoni 72',Georgia,serif"),
    "bodoni_m": ("bodoni-text-400-normal.woff2", "Didot,'Bodoni 72',Georgia,serif"),
    "bodoni_i": ("bodoni-display-400-italic.woff2", "Didot,'Bodoni 72',Georgia,serif"),
    "inter":    ("inter-latin-400-normal.woff2", SANS),
    "inter_md": ("inter-latin-500-normal.woff2", SANS),
    "inter_sb": ("inter-latin-600-normal.woff2", SANS),
    "geist":    ("geist-latin-400-normal.woff2", SANS),
    "geist_md": ("geist-latin-500-normal.woff2", SANS),
    "geist_sb": ("geist-latin-600-normal.woff2", SANS),
    "gmono":    ("geist-mono-latin-400-normal.woff2", "ui-monospace,Menlo,monospace"),
    "gmono_md": ("geist-mono-latin-500-normal.woff2", "ui-monospace,Menlo,monospace"),
    "doto":     ("doto-latin-900-normal.woff2", "ui-monospace,monospace"),
    "pixel":    ("press-start-2p-latin-400-normal.woff2", "ui-monospace,monospace"),
    "serif":    ("instrument-serif-latin-400-normal.woff2", "Georgia,'Times New Roman',serif"),
    "serif_i":  ("instrument-serif-latin-400-italic.woff2", "Georgia,'Times New Roman',serif"),
    "cond":     ("barlow-condensed-latin-500-normal.woff2", "'Arial Narrow',sans-serif"),
    "cond_sb":  ("barlow-condensed-latin-600-normal.woff2", "'Arial Narrow',sans-serif"),
    "smono":    ("space-mono-latin-400-normal.woff2", "ui-monospace,monospace"),
}

BASE_CSS = ("@keyframes gb-draw{to{stroke-dashoffset:0}}"
            ".draw{animation:gb-draw 1.8s .2s cubic-bezier(.22,.8,.24,1) both}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important;stroke-dashoffset:0!important}}")


# ------------------------------------------------------------------ fonts

class Font:
    def __init__(self, path):
        tt = TTFont(path)
        self.upm = tt["head"].unitsPerEm
        self.cmap = tt.getBestCmap()
        self.hmtx = tt["hmtx"]
        self.cap = tt["OS/2"].sCapHeight / self.upm
        self.xh = tt["OS/2"].sxHeight / self.upm

    def width(self, s, size, tracking=0.0):
        adv = sum(self.hmtx[self.cmap[ord(c)]][0] if ord(c) in self.cmap else self.upm * 0.55
                  for c in s)
        return adv / self.upm * size + tracking * len(s)


_fonts, _subsets = {}, {}


def font(key):
    if key not in _fonts:
        _fonts[key] = Font(SKIN / "fonts" / FONT_FILES[key][0])
    return _fonts[key]


def tw(key, s, size, tracking=0.0):
    return font(key).width(s, size, tracking)


def cap(key, size):
    return font(key).cap * size


def fit(key, text, size, max_w, tracking_em=0.0, floor=10):
    while size > floor and tw(key, text, size, tracking_em * size) > max_w:
        size -= 0.5
    return size


def truncate(key, text, size, max_w, tracking=0.0):
    if tw(key, text, size, tracking) <= max_w:
        return text
    while text and tw(key, text + "…", size, tracking) > max_w:
        text = text[:-1]
    return text.rstrip(" ,.;:-") + "…"


def wrap(key, text, size, max_w, max_lines=2, tracking=0.0):
    words, lines = (text or "").split(), []
    while words and len(lines) < max_lines:
        cur = words.pop(0)
        while words and tw(key, cur + " " + words[0], size, tracking) <= max_w:
            cur += " " + words.pop(0)
        lines.append(cur)
    if words:
        lines[-1] = truncate(key, lines[-1] + " " + " ".join(words), size, max_w, tracking)
    return lines


def font_b64(key, chars):
    ck = (key, "".join(sorted(chars)))
    if ck not in _subsets:
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "tnum", "pnum"]
        opts.name_IDs = ["*"]
        opts.notdef_outline = True
        f = TTFont(SKIN / "fonts" / FONT_FILES[key][0], recalcTimestamp=False)   # same bytes every run
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars)) + " ")
        sub.subset(f)
        f.flavor = "woff2"
        buf = io.BytesIO()
        f.save(buf)
        _subsets[ck] = base64.b64encode(buf.getvalue()).decode("ascii")
    return _subsets[ck]


# ------------------------------------------------------------------ svg

def esc(s):
    return html.escape(str(s), quote=True)


def fmt_k(n):
    if n < 1000:
        return str(n)
    if n < 100_000:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    if n < 1_000_000:
        return f"{n // 1000}k"
    return f"{n / 1e6:.1f}".rstrip("0").rstrip(".") + "M"


class Svg:
    def __init__(self, w, h, label, desc=""):
        self.w, self.h, self.label, self.desc = w, h, label, desc
        self.used = {}
        self.css, self.defs, self.body = [BASE_CSS], [], []

    def t(self, key, s, x, y, size, fill, tracking=0.0, anchor="start", opacity=None, extra=""):
        """Text. tracking is in px (use size * em for em-based tracking)."""
        s = str(s)
        self.used.setdefault(key, set()).update(s)
        ls = f' letter-spacing="{tracking:.2f}"' if tracking else ""
        an = f' text-anchor="{anchor}"' if anchor != "start" else ""
        op = f' opacity="{opacity}"' if opacity is not None else ""
        return (f'<text class="f-{key}" x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" '
                f'fill="{fill}"{ls}{an}{op}{extra}>{esc(s)}</text>')

    def add(self, *parts):
        self.body.extend(parts)

    def render(self):
        faces = []
        for k, chars in self.used.items():
            faces.append("@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2')}"
                         % (k, font_b64(k, chars)))
            faces.append(".f-%s{font-family:'%s',%s}" % (k, k, FONT_FILES[k][1]))
        desc = f"<desc>{esc(self.desc)}</desc>" if self.desc else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img" aria-label="{esc(self.label)}">'
                f"<title>{esc(self.label)}</title>{desc}"
                f"<defs><style>{''.join(faces + self.css)}</style>{''.join(self.defs)}</defs>"
                f"{''.join(self.body)}</svg>\n")


def line(x1, y1, x2, y2, stroke, width=1.0, opacity=None, extra=""):
    o = f' stroke-opacity="{opacity}"' if opacity is not None else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
            f'stroke-width="{width}"{o}{extra}/>')


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=1.0, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{st}{extra}/>'


def star(cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.46
        pts.append(f"{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def arrow(x, y, size, stroke, width=1.8):
    h = size / 2
    return (f'<path d="M{x - h:.1f} {y + h:.1f}L{x + h:.1f} {y - h:.1f}M{x - h * 0.3:.1f} {y - h:.1f}'
            f'H{x + h:.1f}V{y + h * 0.3:.1f}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def pulse(cx, cy, r, fill, dur=2.6):
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" style="transform-origin:'
            f'{cx:.1f}px {cy:.1f}px;transform-box:view-box;animation:gb-pulse {dur}s ease-out infinite"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}"/>')


PULSE_CSS = "@keyframes gb-pulse{0%{transform:scale(1);opacity:.6}80%,100%{transform:scale(3);opacity:0}}"


def smooth_path(pts, floor=None):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(i - 1, 0)], pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6]
        c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6]
        if floor is not None:
            c1[1], c2[1] = min(c1[1], floor), min(c2[1], floor)
        d += f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


_icons = {}


def icon_d(slug):
    if slug in _icons:
        return _icons[slug]
    f = SKIN / "icons" / f"{slug}.svg"
    if not f.exists():
        try:
            with urllib.request.urlopen(ICON_CDN.format(slug), timeout=15) as r:
                f.write_bytes(r.read())
        except Exception:
            print(f"  icon '{slug}' not found", file=sys.stderr)
    m = re.search(r'\sd="([^"]+)"', f.read_text()) if f.exists() else None
    _icons[slug] = m.group(1) if m else None
    return _icons[slug]


def icon(slug, x, y, size, fill):
    d = icon_d(slug)
    if not d:
        return f'<circle cx="{x + size / 2:.1f}" cy="{y + size / 2:.1f}" r="{size / 5:.1f}" fill="{fill}"/>'
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" d="{d}" fill="{fill}"/>'


def avatar(s, d, cx, cy, r, ident, shape="circle", w=None, h=None, mono=False):
    """Embed the avatar (circle, or a w×h rectangle centred on cx,cy). Returns '' if none."""
    if not d.get("avatar"):
        return ""
    if shape == "circle":
        clip = f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'
        x, y, iw, ih = cx - r, cy - r, 2 * r, 2 * r
    else:
        x, y, iw, ih = cx - w / 2, cy - h / 2, w, h
        clip = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
    s.defs.append(f'<clipPath id="clip-{ident}">{clip}</clipPath>')
    flt = ""
    if mono:
        s.defs.append(f'<filter id="mono-{ident}"><feColorMatrix type="saturate" values="0"/>'
                      '<feComponentTransfer><feFuncR type="linear" slope="1.12" intercept="-0.04"/>'
                      '<feFuncG type="linear" slope="1.12" intercept="-0.04"/>'
                      '<feFuncB type="linear" slope="1.12" intercept="-0.04"/></feComponentTransfer></filter>')
        flt = f' filter="url(#mono-{ident})"'
    return (f'<g clip-path="url(#clip-{ident})"><image href="{d["avatar"]}" x="{x}" y="{y}" '
            f'width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid slice"{flt}/></g>')


def initials(name):
    parts = [p for p in re.split(r"\s+", name or "") if p]
    return ("".join(p[0] for p in parts[:2]) or "?").upper()


# ------------------------------------------------------------------ data

QUERY = """
query($login: String!) {
  user(login: $login) {
    login name bio location company websiteUrl createdAt
    avatarUrl(size: 400)
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name description url stargazerCount isArchived
        primaryLanguage { name }
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes { ... on Repository { name description url stargazerCount primaryLanguage { name } } }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}"""


def fetch(login, token, cfg):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "graphite-brass-readme"})
    with urllib.request.urlopen(req, timeout=40) as r:
        res = json.load(r)
    if res.get("errors") or not (res.get("data") or {}).get("user"):
        sys.exit(f"GitHub API error: {res.get('errors')}")
    u = res["data"]["user"]
    repos = u["repositories"]["nodes"]

    sizes = {}
    for rp in repos:
        if not rp["isArchived"]:
            for e in rp["languages"]["edges"]:
                sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])
    langs = [{"name": n, "pct": 100 * v / total} for n, v in top[:5]]
    rest = 100 * sum(v for _, v in top[5:]) / total
    if rest >= 0.5:
        langs.append({"name": "Other", "pct": rest})

    def proj(rp):
        return {"name": rp["name"], "description": rp.get("description") or "", "url": rp["url"],
                "stars": rp["stargazerCount"], "language": (rp.get("primaryLanguage") or {}).get("name")}

    pc = cfg.get("projects", {})
    count = pc.get("count", 4)
    pinned = [proj(rp) for rp in u["pinnedItems"]["nodes"] if rp]
    by_stars = [proj(rp) for rp in repos if rp["name"].lower() != login.lower() and not rp["isArchived"]]
    if pc.get("source", "pinned") == "pinned" and pinned:
        projects, source = pinned[:count], "pinned"
    else:
        projects, source = by_stars[:count], "stars"

    av = None
    try:
        with urllib.request.urlopen(u["avatarUrl"], timeout=30) as r:
            av = f"data:{r.headers.get_content_type() or 'image/png'};base64," + base64.b64encode(r.read()).decode()
    except Exception as e:
        print(f"  avatar download failed ({e})", file=sys.stderr)

    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = [[{"date": dd["date"], "count": dd["contributionCount"], "weekday": dd["weekday"]}
              for dd in wk["contributionDays"]] for wk in cal["weeks"]]
    return {
        "login": u["login"], "name": u.get("name"), "bio": u.get("bio"),
        "location": u.get("location"), "company": u.get("company"), "created": u["createdAt"][:10],
        "avatar": av, "followers": u["followers"]["totalCount"],
        "public_repos": u["repositories"]["totalCount"],
        "stars": sum(rp["stargazerCount"] for rp in repos),
        "repo_stars": {rp["name"]: rp["stargazerCount"] for rp in repos},
        "total": cal["totalContributions"], "calendar": weeks, "languages": langs,
        "projects": projects, "projects_source": source, "updated": dt.date.today().isoformat(),
    }


def sample(cfg):
    """Made-up data with a believable shape, for previews only."""
    rnd = random.Random(11)
    end = dt.date.today()
    end += dt.timedelta(days=(5 - end.weekday()) % 7)
    start = end - dt.timedelta(days=7 * 53 - 1)
    weeks, day = [], start
    for w in range(53):
        energy = 0.52 + 0.3 * math.sin(w / 5.5 + 0.8) + rnd.uniform(-0.12, 0.12)
        quiet = 35 <= w <= 37
        wk = []
        for wd in range(7):
            p = energy * (1.0 if 1 <= wd <= 5 else 0.4)
            n = 0
            if not quiet and rnd.random() < p:
                n = max(1, int(rnd.gammavariate(1.6, 2.2) * (0.6 + energy)))
            if (end - day).days < 13:
                n = max(n, rnd.choice([2, 3, 5, 7]))
            wk.append({"date": day.isoformat(), "count": n, "weekday": wd})
            day += dt.timedelta(days=1)
        weeks.append(wk)
    projects = [
        {"name": "pipeline-kit", "description": "Composable building blocks for batch and streaming ETL jobs.",
         "url": "https://github.com/", "stars": 642, "language": "Python"},
        {"name": "insight-board", "description": "A self-hosted dashboard for product metrics, built for small teams.",
         "url": "https://github.com/", "stars": 318, "language": "TypeScript"},
        {"name": "sql-lens", "description": "Lint, format and explain SQL before it reaches production.",
         "url": "https://github.com/", "stars": 174, "language": "Python"},
        {"name": "forecast-lab", "description": "Notebooks comparing time-series forecasting methods on real data.",
         "url": "https://github.com/", "stars": 96, "language": "Jupyter Notebook"},
        {"name": "dotfiles", "description": "Shell, editor and terminal setup.",
         "url": "https://github.com/", "stars": 54, "language": "Shell"},
        {"name": "notes", "description": "Long-form writing on data engineering.",
         "url": "https://github.com/", "stars": 31, "language": "MDX"},
    ]
    return {
        "login": cfg.get("username") or "your-username", "name": "Your Name",
        "bio": "I design data products that turn messy sources into decisions people trust.",
        "location": "City, Country", "company": "@company", "created": "2019-04-02",
        "avatar": None, "followers": 318, "public_repos": 38, "stars": 1284,
        "total": sum(dd["count"] for wk in weeks for dd in wk), "calendar": weeks,
        "languages": [{"name": "Python", "pct": 41.8}, {"name": "TypeScript", "pct": 22.4},
                      {"name": "SQL", "pct": 14.1}, {"name": "Jupyter Notebook", "pct": 9.6},
                      {"name": "Shell", "pct": 5.3}, {"name": "Other", "pct": 6.8}],
        "projects": projects[: cfg.get("projects", {}).get("count", 4)],
        "projects_source": "pinned", "updated": dt.date.today().isoformat(),
    }


def derive(d):
    """Numbers every design uses, computed once."""
    days = [dd for wk in d["calendar"] for dd in wk]
    i = len(days) - 1
    if i >= 0 and days[i]["count"] == 0:
        i -= 1
    cur = 0
    while i >= 0 and days[i]["count"] > 0:
        cur, i = cur + 1, i - 1
    best = run = 0
    for dd in days:
        run = run + 1 if dd["count"] > 0 else 0
        best = max(best, run)
    vals = sorted(dd["count"] for dd in days if dd["count"] > 0)
    q = [vals[int(len(vals) * p)] for p in (0.25, 0.5, 0.75)] if vals else [0, 0, 0]
    months = {}
    for dd in days:
        months[dd["date"][:7]] = months.get(dd["date"][:7], 0) + dd["count"]
    peak = max(months.items(), key=lambda kv: kv[1])[0] if months else None
    return {
        "days": days, "streak": cur, "best": best,
        "active": sum(1 for dd in days if dd["count"] > 0),
        "level": lambda n: 0 if n <= 0 else 1 if n <= q[0] else 2 if n <= q[1] else 3 if n <= q[2] else 4,
        "weekly": [sum(dd["count"] for dd in wk) for wk in d["calendar"]],
        "peak_month": dt.date.fromisoformat(peak + "-01").strftime("%B") if peak else "",
        "first": dt.date.fromisoformat(days[0]["date"]) if days else None,
        "last": dt.date.fromisoformat(days[-1]["date"]) if days else None,
        "since": (d.get("created") or "")[:4],
        "years": max(1, dt.date.today().year - int(d["created"][:4]) + 1) if d.get("created") else 1,
        "updated": dt.date.fromisoformat(d["updated"]),
    }


def display_name(d, c):
    return c.get("display_name") or d.get("name") or d["login"]


def tagline(d, c):
    return c.get("tagline") or d.get("bio") or ""


def pic(name, alt, width="100%", height=None):
    size = f'height="{height}"' if height else f'width="{width}"'
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="./assets/{name}-light.svg">'
            f'<img alt="{esc(alt)}" src="./assets/{name}-dark.svg" {size}></picture>')


def about_md(c):
    about = c.get("about") or []
    return "\n\n".join(about) if isinstance(about, list) else about


def header_comment(design):
    return ("<!-- README generated by skin/build.py (design: %s) from skin.json and live GitHub data,\n"
            "     refreshed daily by .github/workflows/readme-skin.yml. Edit skin.json, not this file. -->\n" % design)
