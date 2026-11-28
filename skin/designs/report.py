"""F · Report. The portfolio as a BI report page: KPI cards, column and bar charts, a Gantt chart of the
career, a table visual of projects and a skill matrix. Light and dark themes, Inter."""
import datetime as _dt

from content import LEVEL_NAME, assemble, model
from core import Svg, arrow, avatar, fmt_k, icon, initials, line, rect, smooth_path, truncate, tw, wrap

NAME = "report"
ASSET_DIR = "assets/cards"
THEMES = {
    "light": {"canvas": "#F3F5F9", "tile": "#FFFFFF", "border": "#E2E6EE", "ink": "#111827", "ink2": "#374151",
              "muted": "#6B7280", "faint": "#9CA3AF", "grid": "#EEF1F6", "band": "#1E1B4B", "band_ink": "#FFFFFF",
              "a1": "#4F46E5", "a2": "#0D9488", "a3": "#D97706", "a4": "#E11D48", "a5": "#0284C7",
              "chip": "#F1F3F8", "shadow": "#0F172A", "shadow_a": 0.05},
    "dark":  {"canvas": "#0D1117", "tile": "#151B24", "border": "#252D3A", "ink": "#E6EAF0", "ink2": "#C3CAD5",
              "muted": "#8B95A5", "faint": "#5D6676", "grid": "#1F2632", "band": "#1E1B4B", "band_ink": "#FFFFFF",
              "a1": "#818CF8", "a2": "#2DD4BF", "a3": "#FBBF24", "a4": "#FB7185", "a5": "#38BDF8",
              "chip": "#1C2430", "shadow": "#000000", "shadow_a": 0.0},
}
STATUS = {"cleared": ("Shipped", "a2"), "in progress": ("In progress", "a3"), "planned": ("Planned", "a5"),
          "ongoing": ("Ongoing", "a2")}
KIND_COLOR = {"Education": "a1", "Work": "a2", "Volunteer": "a3", "Training": "a4"}


def tile(s, t, x, y, w, h, title=None, sub=None):
    if t["shadow_a"]:
        s.add(rect(x, y + 2, w, h, 12, t["shadow"], extra=f' fill-opacity="{t["shadow_a"]}"'))
    s.add(rect(x + 0.5, y + 0.5, w - 1, h - 1, 12, t["tile"], t["border"]))
    if title:
        s.add(s.t("inter_sb", title, x + 20, y + 32, 15, t["ink"]))
        if sub:
            s.add(s.t("inter", sub, x + w - 20, y + 32, 13, t["muted"], anchor="end"))


def chip(s, t, x, y, text, color_key=None, size=12.5, h=24):
    w = tw("inter_md", text, size) + 20
    if color_key:
        col = t[color_key]
        s.add(rect(x, y, w, h, h / 2, col, extra=' fill-opacity="0.14"'))
        s.add(f'<circle cx="{x + 11}" cy="{y + h / 2}" r="3.5" fill="{col}"/>')
        s.add(s.t("inter_md", text, x + 20, y + h / 2 + size * 0.36, size, col))
        return w + 10
    s.add(rect(x, y, w, h, 6, t["chip"], t["border"]))
    s.add(s.t("inter_md", text, x + 10, y + h / 2 + size * 0.36, size, t["ink2"]))
    return w


def canvas(s, t, W, H):
    s.add(rect(0, 0, W, H, 16, t["canvas"]))


def spark(pts, x, y, w, h):
    mx = max(pts) or 1
    return [(x + w * i / (len(pts) - 1), y + h - h * v / mx) for i, v in enumerate(pts)]


# ------------------------------------------------------------------ cards

def hero(m, t):
    W, H = 1200, 520
    s = Svg(W, H, f"{m.name}, {m.cls}", m.tagline)
    canvas(s, t, W, H)
    s.defs.append(f'<clipPath id="bandc"><rect width="{W}" height="64" rx="16"/></clipPath>')
    s.add(f'<g clip-path="url(#bandc)">{rect(0, 0, W, 64, 0, t["band"])}{rect(0, 48, W, 16, 0, t["band"])}</g>')
    s.add(rect(24, 22, 20, 20, 4, t["a2"]), rect(30, 28, 3, 10, 0, t["band"]), rect(35, 31, 3, 7, 0, t["band"]),
          rect(40, 25, 3, 13, 0, t["band"]))
    s.add(s.t("inter_sb", "Portfolio report", 56, 39, 17, t["band_ink"]))
    s.add(s.t("inter", f"·  {m.name}", 56 + tw("inter_sb", "Portfolio report", 17) + 10, 39, 15, t["band_ink"],
              opacity=0.7))
    s.add(s.t("inter", f"Data refreshed {m.updated.strftime('%d %b %Y')}", W - 24, 39, 13, t["band_ink"],
              anchor="end", opacity=0.7))

    # profile tile
    px, py, pw, ph = 24, 84, 556, 412
    tile(s, t, px, py, pw, ph)
    ax, ay = px + 78, py + 82
    s.add(f'<circle cx="{ax}" cy="{ay}" r="54" fill="{t["chip"]}" stroke="{t["border"]}"/>')
    img = avatar(s, m.d, ax, ay, 52, "me")
    s.add(img or s.t("inter_sb", initials(m.name), ax, ay + 12, 32, t["a1"], anchor="middle"))
    s.add(s.t("inter_sb", truncate("inter_sb", m.name, 30, pw - 190), px + 152, py + 74, 30, t["ink"], tracking=-0.5))
    s.add(s.t("inter_md", truncate("inter_md", m.cls, 15, pw - 190), px + 152, py + 100, 15, t["a1"]))
    if m.status:
        chip(s, t, px + 152, py + 114, m.status, "a2")
    y = py + 182
    for ln in wrap("inter", m.tagline, 16, pw - 48, 3):
        s.add(s.t("inter", ln, px + 24, y, 16, t["ink2"]))
        y += 24
    y += 14
    for lab, val in m.attrs[:3]:
        s.add(line(px + 24, y - 4, px + pw - 24, y - 4, t["border"]))
        s.add(s.t("inter_md", lab.upper(), px + 24, y + 24, 11.5, t["muted"], tracking=1))
        s.add(s.t("inter_md", truncate("inter_md", val, 15, pw - 160), px + 120, y + 24, 15, t["ink"]))
        y += 44

    # KPI cards
    kx, kw, kh, g = px + pw + 16, (W - 24 - (px + pw + 16) - 16) / 2, (ph - 16) / 2, 16
    last14 = [dd["count"] for dd in m.x["days"][-14:]]
    kpis = [("Contributions", f"{m.total:,}", "last 12 months", m.weekly, "a1"),
            ("Current streak", f"{m.streak}", f"days · best {m.best}", last14, "a2"),
            ("Active days", f"{m.active}", f"{100 * m.active / max(len(m.x['days']), 1):.0f}% of the year",
             [sum(1 for dd in wk if dd["count"]) for wk in m.weeks], "a3"),
            ("Public repositories", f"{m.repos}",
             " · ".join(v for v in (f"{fmt_k(m.stars)} stars" if m.stars else "", f"{fmt_k(m.followers)} followers"
                                    if m.followers else "") if v) or "public, non-fork", None, "a5")]
    for i, (lab, val, sub, series, ck) in enumerate(kpis):
        x = kx + (i % 2) * (kw + g)
        y = py + (i // 2) * (kh + g)
        tile(s, t, x, y, kw, kh)
        s.add(s.t("inter_md", lab, x + 20, y + 34, 13.5, t["muted"]))
        s.add(s.t("inter_sb", val, x + 18, y + 86, 42, t["ink"], tracking=-1))
        s.add(s.t("inter", sub, x + 20, y + 112, 13, t["muted"]))
        if series and len(series) > 1:
            pts = spark(series, x + 20, y + 132, kw - 40, kh - 152)
            s.add(f'<path d="{smooth_path(pts, floor=y + kh - 20)}" fill="none" stroke="{t[ck]}" stroke-width="2" '
                  f'stroke-linecap="round"/>')
            s.add(f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.5" fill="{t[ck]}"/>')
        else:
            bx = x + 20
            for k in range(min(m.repos, 24)):
                s.add(rect(bx + k * 13, y + kh - 44, 9, 22, 2, t[ck], extra=' fill-opacity="0.8"'))
    return s.render()


def activity(m, t):
    W, H = 1200, 400
    s = Svg(W, H, f"{m.total:,} contributions in the last year")
    canvas(s, t, W, H)
    # weekly columns
    x, y, w, h = 0, 0, 820, H
    tile(s, t, x, y, w, h, "Contributions by week")
    cx0, cx1, top, base = x + 56, x + w - 24, y + 70, y + h - 56
    mx = max(m.weekly) or 1
    step = max(5, round(mx / 4 / 5) * 5) if mx > 10 else max(1, round(mx / 4))
    k = 0
    while k <= mx:
        gy = base - (base - top) * k / (step * 4 if step * 4 >= mx else mx)
        k += step
    ymax = step * max(1, -(-mx // step))
    for k in range(0, ymax + 1, step):
        gy = base - (base - top) * k / ymax
        s.add(line(cx0, gy, cx1, gy, t["grid"]))
        s.add(s.t("inter", str(k), cx0 - 10, gy + 4, 11.5, t["faint"], anchor="end"))
    pitch = (cx1 - cx0) / len(m.weekly)
    for i, v in enumerate(m.weekly):
        bh = (base - top) * v / ymax
        col = t["a1"] if v != mx else t["a3"]
        s.add(rect(cx0 + i * pitch + 1.5, base - bh, pitch - 3, bh, 2, col, extra=' fill-opacity="0.9"'))
    avg = sum(m.weekly) / len(m.weekly)
    ay = base - (base - top) * avg / ymax
    s.add(line(cx0, ay, cx1, ay, t["a4"], 1.5, extra=' stroke-dasharray="5 4"'))
    lab = f"avg {avg:.1f}/wk"
    lx = x + w - 20 - tw("inter_md", lab, 12.5)
    s.add(s.t("inter_md", lab, lx, y + 32, 12.5, t["a4"]))
    s.add(line(lx - 30, y + 28, lx - 8, y + 28, t["a4"], 1.5, extra=' stroke-dasharray="5 4"'))
    s.add(s.t("inter", "last 12 months", lx - 40, y + 32, 13, t["muted"], anchor="end"))
    pi = m.weekly.index(mx)
    s.add(s.t("inter_sb", str(mx), cx0 + pi * pitch + pitch / 2, base - (base - top) * mx / ymax - 8, 12, t["a3"],
              anchor="middle"))
    prev = None
    for i, wk in enumerate(m.weeks):
        mo = int(wk[0]["date"][5:7])
        if mo != prev and prev is not None and i < len(m.weekly) - 2:
            s.add(s.t("inter", _dt.date(2000, mo, 1).strftime("%b"), cx0 + i * pitch, base + 22, 11.5, t["muted"]))
        prev = mo

    # by weekday
    bx, bw = w + 16, W - w - 16
    tile(s, t, bx, 0, bw, H, "By weekday")
    names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    vals = m.by_weekday
    vmax = max(vals) or 1
    best = vals.index(vmax)
    for i, (nm, v) in enumerate(zip(names, vals)):
        yy = 74 + i * 40
        s.add(s.t("inter_md", nm, bx + 20, yy + 15, 13, t["ink2"]))
        full = bw - 20 - 60 - 56
        s.add(rect(bx + 60, yy + 2, full, 18, 4, t["grid"]))
        s.add(rect(bx + 60, yy + 2, max(2, full * v / vmax), 18, 4, t["a3"] if i == best else t["a2"]))
        s.add(s.t("inter_md", str(v), bx + bw - 20, yy + 16, 12.5, t["ink2"], anchor="end"))
    s.add(s.t("inter", f"Busiest: {['Sundays', 'Mondays', 'Tuesdays', 'Wednesdays', 'Thursdays', 'Fridays', 'Saturdays'][best]}",
              bx + 20, H - 22, 13, t["muted"]))
    return s.render()


def missions_head(m, t):
    W, H = 1200, 104
    s = Svg(W, H, "Projects")
    tile(s, t, 0, 0, W, H, "Projects", f"{sum(1 for mi in m.missions if mi['status'] == 'cleared')} shipped · "
                                       f"{sum(1 for mi in m.missions if mi['status'] != 'cleared')} in progress")
    for txt, xx in (("#", 24), ("Project", 64), ("Key result", 404), ("Stack", 864), ("Status", 1052)):
        s.add(s.t("inter_md", txt.upper(), xx, 84, 11.5, t["muted"], tracking=1))
    s.add(line(20, 96, W - 20, 96, t["border"]))
    return s.render()


def mission(mi, i, t):
    W = 1200
    res = wrap("inter", mi.get("summary", ""), 14.5, 430, 3)
    stack = mi.get("stack", [])[:4]
    tl = wrap("inter_sb", mi["title"], 16.5, 320, 2)
    off = 21 * (len(tl) - 1)
    H = max(108 + off, 40 + 22 * len(res) + 20)
    s = Svg(W, H, f'{mi["title"]}. {mi.get("summary", "")}')
    tile(s, t, 0, 0, W, H)
    s.add(s.t("inter_sb", f"{i:02d}", 24, 38, 14, t["muted"]))
    for j, ln in enumerate(tl):
        s.add(s.t("inter_sb", ln, 64, 38 + 21 * j, 16.5, t["ink"]))
    dom = {"db": "Data engineering", "flow": "Data engineering", "chart": "Analytics", "grid": "Analytics"}.get(
        mi.get("pixel", ""), "Project")
    s.add(s.t("inter", dom + (f"  ·  {mi['stars']} stars" if mi.get("stars") else ""), 64, 62 + off, 13, t["muted"]))
    lk = mi.get("link_label") or "View repository"
    s.add(s.t("inter_md", lk, 64, 88 + off, 13, t["a1"]))
    s.add(arrow(64 + tw("inter_md", lk, 13) + 10, 83.5 + off, 8, t["a1"], 1.5))
    for j, ln in enumerate(res):
        s.add(s.t("inter", ln, 404, 36 + 22 * j, 14.5, t["ink2"]))
    xx, yy = 864, 20
    for tag in stack:
        wtag = tw("inter_md", tag, 12) + 20
        if xx + wtag > 1036:
            xx, yy = 864, yy + 30
        xx += chip(s, t, xx, yy, tag, size=12) + 6
    label, ck = STATUS.get(mi["status"], STATUS["cleared"])
    chip(s, t, 1052, 20, label, ck)
    return s.render()


def campaign(m, t):
    W = 1200
    stages = [st for st in m.campaign if st.get("t0")]
    rh = 46
    H = 110 + rh * len(stages) + 40
    s = Svg(W, H, "Career timeline: " + "; ".join(f'{st["title"]}, {st["org"]}' for st in stages))
    tile(s, t, 0, 0, W, H, "Career timeline")
    kinds = []
    for st in stages:
        if st["kind"] not in kinds:
            kinds.append(st["kind"])
    lx = W - 20
    for kd in reversed(kinds):
        lx -= tw("inter", kd, 12.5)
        s.add(s.t("inter", kd, lx, 32, 12.5, t["muted"]))
        lx -= 16
        s.add(rect(lx, 22, 10, 10, 2, t[KIND_COLOR.get(kd, "a2")]))
        lx -= 18
    t0 = int(min(st["t0"] for st in stages))
    t1 = int(max(max(st["t1"] or m.now for st in stages), m.now)) + 1
    gx0, gx1, gy0 = 320, W - 30, 70
    span = t1 - t0

    def X(v):
        return gx0 + (gx1 - gx0) * (v - t0) / span

    for yr in range(t0, t1 + 1):
        s.add(line(X(yr), gy0, X(yr), gy0 + rh * len(stages), t["grid"]))
        if (yr - t0) % (1 if span <= 12 else 2) == 0:
            s.add(s.t("inter", str(yr), X(yr), gy0 + rh * len(stages) + 22, 11.5, t["faint"], anchor="middle"))
    for r, st in enumerate(sorted(stages, key=lambda st: st["t0"])):
        yy = gy0 + rh * r
        s.add(s.t("inter_sb", truncate("inter_sb", st["title"], 14, 280), 20, yy + 20, 14, t["ink"]))
        s.add(s.t("inter", truncate("inter", st["org"], 12.5, 280), 20, yy + 38, 12.5, t["muted"]))
        x0, x1 = X(st["t0"]), X(st["t1"] or m.now)
        col = t[KIND_COLOR.get(st["kind"], "a2")]
        live = st["status"] == "in progress"
        s.add(rect(x0, yy + 12, max(x1 - x0, 6), 22, 6, col, extra=' fill-opacity="0.85"' if not live else
                   ' fill-opacity="0.35" stroke-dasharray="4 3" stroke="' + col + '"'))
        span_txt = st["when"]
        tx = x1 + 8 if x1 + 8 + tw("inter_md", span_txt, 12) < gx1 else x0 - 8
        s.add(s.t("inter_md", span_txt, tx, yy + 28, 12, t["ink2"], anchor="start" if tx > x1 else "end"))
    nx = X(m.now)
    s.add(line(nx, gy0 - 6, nx, gy0 + rh * len(stages), t["a4"], 1.5, extra=' stroke-dasharray="3 3"'))
    s.add(s.t("inter_md", "Today", nx, gy0 - 10, 11.5, t["a4"], anchor="middle"))
    return s.render()


def achievements_head(m, t):
    W, H = 1200, 60
    s = Svg(W, H, "Certifications")
    tile(s, t, 0, 0, W, H, "Certifications",
         f"{len(m.achievements)} earned" + (f" · next: {m.next_cert}" if m.next_cert else ""))
    return s.render()


def badge(a, i, n, t):
    CW, H = 400, 172
    left = 0 if i == 1 else (8 if i == n else 4)
    w = 392
    s = Svg(CW, H, f'{a["title"]}, {a["issuer"]}, {a["date"]}')
    s.add(f'<g transform="translate({left} 0)">')
    tile(s, t, 0, 0, w, H - 12)
    cx, cy = 44, 50
    for k in range(12):
        import math
        ang = k * math.pi / 6
        s.add(f'<circle cx="{cx + 19 * math.cos(ang):.1f}" cy="{cy + 19 * math.sin(ang):.1f}" r="7" fill="{t["a3"]}"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="19" fill="{t["a3"]}"/><circle cx="{cx}" cy="{cy}" r="12" fill="{t["tile"]}"/>')
    s.add(f'<path d="M{cx - 5} {cy}l4 4 7-8" fill="none" stroke="{t["a3"]}" stroke-width="2.6" stroke-linecap="round" '
          f'stroke-linejoin="round"/>')
    s.add(s.t("inter_md", a["date"], w - 20, 40, 12.5, t["muted"], anchor="end"))
    y = 104
    lines = wrap("inter_sb", a["title"], 16, w - 40, 2)
    y = 100 - (len(lines) - 1) * 10
    for ln in lines:
        s.add(s.t("inter_sb", ln, 20, y, 16, t["ink"]))
        y += 22
    s.add(s.t("inter", a["issuer"], 20, H - 30, 13, t["muted"]))
    s.add(s.t("inter_md", "Verify", w - 36, H - 30, 13, t["a1"], anchor="end"))
    s.add(arrow(w - 25, H - 34.5, 8, t["a1"], 1.5))
    s.add("</g>")
    return s.render()


def quests(m, t):
    W = 1200
    qs = m.quests
    rh = 46
    H = 96 + rh * len(qs) + 8
    s = Svg(W, H, "Roadmap: " + "; ".join(q["title"] for q in qs))
    tile(s, t, 0, 0, W, H, "Roadmap", "what I'm working on")
    for txt, xx in (("Item", 24), ("Stack", 560), ("Status", 1020)):
        s.add(s.t("inter_md", txt.upper(), xx, 74, 11.5, t["muted"], tracking=1))
    for r, q in enumerate(qs):
        yy = 86 + rh * r
        s.add(line(20, yy, W - 20, yy, t["border"]))
        s.add(s.t("inter_md", q["title"], 24, yy + 29, 15, t["ink"]))
        s.add(s.t("inter", q.get("stack", ""), 560, yy + 29, 14, t["ink2"]))
        label, ck = STATUS.get(q.get("status", "").lower(), ("—", "a5"))
        chip(s, t, 1020, yy + 11, label, ck)
    return s.render()


def inventory(m, t):
    W = 1200
    groups = [g for g in m.inventory if any(it["lvl"] for it in g["items"])]
    extra = [g for g in m.inventory if not any(it["lvl"] for it in g["items"])]
    n = max(1, len(groups))
    gap = 16
    col_w = (W - 40 - gap * (n - 1)) / n
    rows = max((len(g["items"]) for g in groups), default=0)
    H = 116 + rows * 32 + (84 if extra else 20)
    s = Svg(W, H, "Skill matrix")
    tile(s, t, 0, 0, W, H, "Skill matrix", "Learning · Intermediate · Advanced")
    keys = ["a1", "a2", "a4", "a5", "a3"]
    for gi, g in enumerate(groups):
        x = 20 + gi * (col_w + gap)
        col = t[keys[gi % len(keys)]]
        s.add(rect(x, 56, 10, 10, 2, col))
        s.add(s.t("inter_sb", g["group"], x + 18, 66, 13.5, t["ink"]))
        for j, it in enumerate(sorted(g["items"], key=lambda it: -it["lvl"])):
            yy = 86 + j * 32
            s.add(s.t("inter", truncate("inter", it["name"], 13.5, 150), x, yy + 15, 13.5, t["ink2"]))
            bx, bw = x + 160, col_w - 160 - 74
            s.add(rect(bx, yy + 3, bw, 14, 4, t["grid"]))
            s.add(rect(bx, yy + 3, bw * it["lvl"] / 3, 14, 4, col))
            s.add(s.t("inter", LEVEL_NAME[it["lvl"]], x + col_w, yy + 15, 12, t["muted"], anchor="end"))
    if extra:
        y = 86 + rows * 32 + 16
        s.add(line(20, y - 8, W - 20, y - 8, t["border"]))
        for g in extra:
            s.add(s.t("inter_sb", g["group"], 20, y + 22, 13.5, t["ink"]))
            xx = 160
            for it in g["items"]:
                wtag = tw("inter_md", it["name"], 12) + 20
                if xx + wtag > W - 20:
                    break
                xx += chip(s, t, xx, y + 6, it["name"], size=12) + 6
    return s.render()


def button(item, primary, t):
    H, fs = 52, 16
    w = 20 + 18 + 10 + tw("inter_sb", item["label"], fs) + 22
    s = Svg(round(w), H, item["label"])
    if primary:
        s.add(rect(1, 1, w - 2, H - 2, 10, t["a1"]))
        fg = "#FFFFFF"
    else:
        s.add(rect(1, 1, w - 2, H - 2, 10, t["tile"], t["border"], 1.5))
        fg = t["ink"]
    if item.get("icon"):
        s.add(icon(item["icon"], 20, (H - 18) / 2, 18, fg if primary else t["a1"]))
    else:
        s.add(rect(22, H / 2 - 9, 13, 17, 2, "none", fg if primary else t["a1"], 1.8))
    s.add(s.t("inter_sb", item["label"], 48, H / 2 + 5.8, fs, fg))
    return s.render()


def footer(m, t):
    W, H = 1200, 70
    s = Svg(W, H, "Footer")
    tile(s, t, 0, 0, W, H)
    s.add(s.t("inter", f"Data source: GitHub GraphQL API and skin.json · refreshed daily · last {m.updated.strftime('%d %b %Y')}",
              20, 41, 13, t["muted"]))
    s.add(s.t("inter_md", m.c.get("footer", ""), W - 20, 41, 13, t["ink2"], anchor="end"))
    return s.render()


def build(d, c):
    m = model(d, c)
    assets = {}
    for th, t in THEMES.items():
        cards = {"hero": hero(m, t), "activity": activity(m, t), "missions": missions_head(m, t),
                 "campaign": campaign(m, t), "achievements": achievements_head(m, t), "quests": quests(m, t),
                 "inventory": inventory(m, t), "footer": footer(m, t)}
        for i, mi in enumerate(m.missions, 1):
            cards[f"mission-{i}"] = mission(mi, i, t)
        for i, a in enumerate(m.achievements, 1):
            cards[f"badge-{i}"] = badge(a, i, len(m.achievements), t)
        for i, it in enumerate(m.contact):
            cards[f"btn-{i}"] = button(it, i == 0, t)
        for k, v in cards.items():
            assets.setdefault(k, {})[th] = v
    return assets, assemble(m, assets, NAME, ASSET_DIR, themed=True, btn_height=38)
