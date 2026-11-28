"""B · Studio. A product-launch page: graphite surfaces, Geist with tight tracking, a bento grid.
Monochrome by default; brass is the one light source (spotlight, chart, status)."""
import datetime as _dt

from core import (PULSE_CSS, Svg, arrow, avatar, cap, derive, display_name, esc, fit, fmt_k, icon, initials,
                  line, pic, pulse, rect, smooth_path, star, tagline, truncate, tw, wrap, about_md,
                  header_comment)

NAME = "studio"
THEMES = {
    "dark":  {"bg": "#0D0E10", "surf": "#121316", "surf2": "#18191D", "line": "#222327", "line2": "#2E2F34",
              "text": "#EDEAE3", "text2": "#A19E97", "text3": "#6D6B66", "brass": "#C9A961", "accent": "#C9A961",
              "glow_a": 0.10, "grid_a": 0.06, "btn_bg": "#EDEAE3", "btn_fg": "#0D0E10", "sheen": "#FFFFFF",
              "sheen_a": 0.06},
    "light": {"bg": "#FCFBF9", "surf": "#F7F5F1", "surf2": "#EFECE6", "line": "#E5E1D9", "line2": "#D7D2C8",
              "text": "#0D0E10", "text2": "#5D5A54", "text3": "#8E8A82", "brass": "#C9A961", "accent": "#8A6D2C",
              "glow_a": 0.13, "grid_a": 0.07, "btn_bg": "#0D0E10", "btn_fg": "#EDEAE3", "sheen": "#FFFFFF",
              "sheen_a": 0.9},
}
TRK = -0.035   # heading tracking, em


def cell(s, t, x, y, w, h, rx=22):
    s.add(rect(x + 0.5, y + 0.5, w - 1, h - 1, rx, t["surf"], t["line"]))
    s.add(line(x + rx, y + 1, x + w - rx, y + 1, t["sheen"], 1, t["sheen_a"]))


def hero(d, c, x, t):
    W, H = 1200, 560
    name = display_name(d, c)
    s = Svg(W, H, name, tagline(d, c))
    s.css.append(PULSE_CSS)
    s.defs += [
        f'<clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>',
        f'<radialGradient id="spot" gradientUnits="userSpaceOnUse" cx="600" cy="-40" r="470">'
        f'<stop offset="0" stop-color="{t["brass"]}" stop-opacity="{t["glow_a"]}"/>'
        f'<stop offset="1" stop-color="{t["brass"]}" stop-opacity="0"/></radialGradient>',
        f'<pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse" x="12" y="0">'
        f'<path d="M48 0H0V48" fill="none" stroke="{t["text"]}" stroke-opacity="{t["grid_a"]}"/></pattern>',
        '<radialGradient id="fade" gradientUnits="userSpaceOnUse" cx="600" cy="140" r="560">'
        '<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>',
        f'<mask id="gm"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>',
        '<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="{0}" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="{0}"/><stop offset="1" stop-color="{0}" stop-opacity="0"/>'
        '</linearGradient>'.format(t["brass"]),
        f'<linearGradient id="ink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["text"]}"/>'
        f'<stop offset="1" stop-color="{t["text"]}" stop-opacity="0.62"/></linearGradient>',
    ]
    s.add('<g clip-path="url(#card)">', rect(0, 0, W, H, 0, t["bg"]),
          f'<rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#gm)"/>',
          f'<rect width="{W}" height="{H}" fill="url(#spot)"/>', "</g>")
    s.add(rect(0.5, 0.5, W - 1, H - 1, 28, "none", t["line"]))
    s.add(f'<rect x="300" y="0" width="600" height="1.4" fill="url(#edge)"/>')

    lines = wrap("geist", tagline(d, c), 24, 760, 2)
    block = 112 + 48 + 50 + 34 * len(lines) + 62
    y0 = (H - block) / 2 + 6
    cx, ay = W / 2, y0 + 50
    s.add(f'<circle cx="{cx}" cy="{ay}" r="56" fill="none" stroke="{t["line2"]}"/>')
    img = avatar(s, d, cx, ay, 50, "av", mono=c.get("avatar_style") == "mono")
    if img:
        s.add(img)
    else:
        s.add(f'<circle cx="{cx}" cy="{ay}" r="50" fill="{t["surf2"]}"/>',
              s.t("geist_sb", initials(name), cx, ay + cap("geist_sb", 30) / 2, 30, t["text2"], anchor="middle",
                  tracking=-0.6))

    cy = ay + 92
    if c.get("status"):
        st = c["status"]
        cw = tw("geist_md", st, 15) + 54
        s.add(rect(cx - cw / 2, cy - 17, cw, 34, 17, t["surf"], t["line2"]))
        s.add(pulse(cx - cw / 2 + 20, cy, 4, t["brass"]))
        s.add(s.t("geist_md", st, cx - cw / 2 + 34, cy + 5.5, 15, t["text2"]))
    ny = cy + 46 + 64
    ns = fit("geist_sb", name, 96, 1040, TRK)
    s.add(s.t("geist_sb", name, cx, ny, ns, "url(#ink)", tracking=TRK * ns, anchor="middle"))
    ly = ny + 52
    for ln in lines:
        s.add(s.t("geist", ln, cx, ly, 24, t["text2"], anchor="middle", tracking=-0.2))
        ly += 34
    meta = [v for v in (d.get("location"), d.get("company"), f'GitHub since {x["since"]}') if v]
    s.add(s.t("geist", "   ·   ".join(meta), cx, ly + 28, 15, t["text3"], anchor="middle"))
    return s.render()


def bento(d, c, x, t):
    W, H, G = 1200, 504, 16
    s = Svg(W, H, f'{d["total"]:,} contributions in the last year',
            f'{x["streak"]}-day streak; {d["stars"]:,} stars; {d["followers"]:,} followers')
    s.css.append(PULSE_CSS)

    # A: contributions over time
    aw, ah = 784, 320
    cell(s, t, 0, 0, aw, ah)
    s.add(s.t("geist_md", "Contributions", 28, 46, 15, t["text2"]))
    tot = f'{d["total"]:,}'
    s.add(s.t("geist_sb", tot, 26, 108, 54, t["text"], tracking=-2))
    s.add(s.t("geist", "in the last year", 26 + tw("geist_sb", tot, 54, -2) + 14, 108, 16, t["text3"]))
    wk = x["weekly"]
    sm = [(wk[max(i - 1, 0)] + 2 * wk[i] + wk[min(i + 1, len(wk) - 1)]) / 4 for i in range(len(wk))]
    top = max(sm) or 1
    x0, x1, yt, yb = 28, aw - 28, 150, 266
    pts = [(x0 + (x1 - x0) * i / (len(sm) - 1), yb - (yb - yt) * v / top) for i, v in enumerate(sm)]
    path = smooth_path(pts, floor=yb)
    for k in (0, 1, 2):
        gy = yt + (yb - yt) * k / 2
        s.add(line(x0, gy, x1, gy, t["text3"], 1, 0.22, ' stroke-dasharray="2 5"'))
    s.defs.append(f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" '
                  f'stop-color="{t["brass"]}" stop-opacity="0.32"/><stop offset="1" stop-color="{t["brass"]}" '
                  f'stop-opacity="0"/></linearGradient>')
    s.add(f'<path d="{path}L{x1},{yb}L{x0},{yb}Z" fill="url(#area)"/>')
    plen = sum(((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** 0.5
               for i in range(len(pts) - 1)) * 1.08
    s.add(f'<path class="draw" d="{path}" fill="none" stroke="{t["brass"]}" stroke-width="2.4" '
          f'stroke-linecap="round" style="stroke-dasharray:{plen:.0f};stroke-dashoffset:{plen:.0f}"/>')
    s.add(pulse(pts[-1][0], pts[-1][1], 4.5, t["brass"]))
    prev = None
    for i, w_ in enumerate(d["calendar"]):
        m = int(w_[0]["date"][5:7])
        if m != prev and prev is not None and m % 2 == 1 and pts[i][0] < x1 - 30:
            s.add(s.t("gmono", _dt.date(2000, m, 1).strftime("%b"), pts[i][0], 298, 12, t["text3"],
                      anchor="middle"))
        prev = m

    # B: streak with the last 14 days
    bx, bw, bh = aw + G, W - aw - G, (ah - G) / 2
    cell(s, t, bx, 0, bw, bh)
    s.add(s.t("geist_md", "Current streak", bx + 28, 46, 15, t["text2"]))
    sv = str(x["streak"])
    s.add(s.t("geist_sb", sv, bx + 26, 108, 50, t["text"], tracking=-1.6))
    s.add(s.t("geist", "days" if x["streak"] != 1 else "day", bx + 26 + tw("geist_sb", sv, 50, -1.6) + 10, 108,
              18, t["text2"]))
    s.add(s.t("gmono", f'best {x["best"]}', bx + 26, 134, 13, t["text3"]))
    last = [dd["count"] for dd in x["days"][-14:]]
    mx = max(last) or 1
    for i, v in enumerate(last):
        hh = 6 + 46 * v / mx if v else 4
        s.add(rect(bx + bw - 28 - (14 - i) * 11 + 3, 128 - hh, 7, hh, 2,
                   t["brass"] if v else t["line2"], extra=f' fill-opacity="{0.45 + 0.55 * (i / 13):.2f}"' if v else ""))

    # C: stars
    cy0 = bh + G
    cell(s, t, bx, cy0, bw, bh)
    s.add(s.t("geist_md", "Stars earned", bx + 28, cy0 + 46, 15, t["text2"]))
    s.add(s.t("geist_sb", fmt_k(d["stars"]), bx + 26, cy0 + 108, 50, t["text"], tracking=-1.6))
    s.add(s.t("gmono", f'across {d["public_repos"]} repositories', bx + 26, cy0 + 134, 13, t["text3"]))
    s.add(star(bx + bw - 52, cy0 + 70, 22, t["line2"]))

    # D: followers   E: languages
    ry, rh, dw = ah + G, H - ah - G, 384
    cell(s, t, 0, ry, dw, rh)
    s.add(s.t("geist_md", "Followers", 28, ry + 46, 15, t["text2"]))
    s.add(s.t("geist_sb", fmt_k(d["followers"]), 26, ry + 110, 50, t["text"], tracking=-1.6))
    s.add(s.t("gmono", f'since {x["since"]}', 26, ry + 138, 13, t["text3"]))
    ex, ew = dw + G, W - dw - G
    cell(s, t, ex, ry, ew, rh)
    s.add(s.t("geist_md", "Languages", ex + 28, ry + 46, 15, t["text2"]))
    langs = d.get("languages") or []
    bx0, bx1, by = ex + 28, ex + ew - 28, ry + 72
    s.defs.append(f'<clipPath id="bar"><rect x="{bx0}" y="{by}" width="{bx1 - bx0}" height="10" rx="5"/></clipPath>')
    xx, segs = bx0, []
    shades = [1, 0.55, 0.38, 0.26, 0.17, 0.1]
    for i, l in enumerate(langs):
        w_ = (bx1 - bx0) * l["pct"] / 100
        fill = t["brass"] if i == 0 else t["text"]
        segs.append(rect(xx, by, max(w_ - 3, 1), 10, 0, fill,
                         extra=f' fill-opacity="{1 if i == 0 else shades[min(i, 5)]}"'))
        xx += w_
    s.add(f'<g clip-path="url(#bar)">{"".join(segs)}</g>')
    lx, lyy = bx0, ry + 130
    for i, l in enumerate(langs):
        nm, pc = l["name"], f'{l["pct"]:.0f}%'
        wi = 14 + tw("geist_md", nm, 15) + 7 + tw("gmono", pc, 13) + 24
        if lx + wi - 24 > bx1:
            break
        fill = t["brass"] if i == 0 else t["text"]
        op = 1 if i == 0 else shades[min(i, 5)]
        s.add(f'<circle cx="{lx + 4}" cy="{lyy - 5}" r="4" fill="{fill}" fill-opacity="{op}"/>')
        s.add(s.t("geist_md", nm, lx + 14, lyy, 15, t["text"]))
        s.add(s.t("gmono", pc, lx + 14 + tw("geist_md", nm, 15) + 7, lyy, 13, t["text3"]))
        lx += wi
    return s.render()


def project(p, t, side="wide"):
    """side: left/right cards are 600 wide with the 16px gutter split between them, so two at 50%
    line up exactly with the full-width cards above; 'wide' spans the row."""
    CW, H, GB = (1200 if side == "wide" else 592), 236, 10
    ox = 8 if side == "right" else 0
    s = Svg(1200 if side == "wide" else 600, H + GB, f'{p["name"]}: {p.get("description") or ""}')
    s.body.append(f'<g transform="translate({ox} 0)">')
    W = CW
    cell(s, t, 0, 0, W, H)
    if p.get("language"):
        s.add(f'<circle cx="32" cy="41" r="4" fill="{t["brass"]}"/>')
        s.add(s.t("gmono", p["language"], 44, 46, 13, t["text3"]))
    s.add(f'<circle cx="{W - 44}" cy="42" r="18" fill="none" stroke="{t["line2"]}"/>', arrow(W - 44, 42, 11, t["text2"]))
    s.add(s.t("geist_sb", truncate("geist_sb", p["name"], 28, W - 120, -0.7), 28, 112, 28, t["text"], tracking=-0.7))
    for j, ln in enumerate(wrap("geist", p.get("description") or "", 17, W - 64, 2)):
        s.add(s.t("geist", ln, 28, 146 + 26 * j, 17, t["text2"]))
    s.add(star(36, 202, 7, t["text3"]))
    s.add(s.t("gmono", f'{p.get("stars", 0):,}', 50, 207, 14, t["text2"]))
    s.add("</g>")
    return s.render()


def toolkit(c, t):
    """One card, one column per group, items listed with their marks."""
    W, P, row = 1200, 32, 52
    groups = c.get("stack") or []
    n = max(1, len(groups))
    col_w = (W - 2 * P) / n
    rows = max((len(g["items"]) for g in groups), default=0)
    H = P + 34 + rows * row + 22
    s = Svg(W, H, "Toolkit: " + ", ".join(it["name"] for g in groups for it in g["items"]))
    cell(s, t, 0, 0, W, H)
    for gi, g in enumerate(groups):
        x0 = P + gi * col_w + (24 if gi else 0)
        if gi:
            s.add(line(P + gi * col_w, P, P + gi * col_w, H - P, t["line"]))
        s.add(s.t("geist_md", g["group"], x0, P + 18, 14, t["text3"]))
        for j, it in enumerate(g["items"]):
            y = P + 34 + j * row
            s.add(rect(x0, y + 8, 36, 36, 10, t["surf2"], t["line"]))
            s.add(icon(it.get("icon", ""), x0 + 8, y + 16, 20, t["text2"]))
            s.add(s.t("geist_md", truncate("geist_md", it["name"], 16, col_w - 90), x0 + 50, y + 32, 16, t["text"]))
    return s.render()


def button(item, primary, t):
    H, fs = 56, 18
    w = 26 + 20 + 10 + tw("geist_sb", item["label"], fs) + 26 + 22
    s = Svg(round(w), H, item["label"])
    if primary:
        s.add(rect(0, 0, w, H, H / 2, t["btn_bg"]))
        fg, ic = t["btn_fg"], t["btn_fg"]
    else:
        s.add(rect(0.75, 0.75, w - 1.5, H - 1.5, H / 2, t["surf"], t["line2"], 1.5))
        fg, ic = t["text"], t["text2"]
    s.add(icon(item.get("icon", ""), 26, (H - 20) / 2, 20, ic))
    s.add(s.t("geist_sb", item["label"], 56, H / 2 + 6.3, fs, fg, tracking=-0.2))
    s.add(arrow(w - 30, H / 2, 9, fg, 1.7))
    return s.render()


def section(t, title, caption):
    W = 1200
    s = Svg(W, 116, title)
    s.add(s.t("geist_sb", title, 0, 66, 38, t["text"], tracking=-1.3))
    s.add(s.t("geist", caption, 0, 98, 17, t["text2"]))
    return s.render()


def footer(d, c, x, t):
    W, H = 1200, 140
    s = Svg(W, H, "Footer")
    s.defs.append('<linearGradient id="fl" x1="0" x2="1"><stop offset="0" stop-color="{0}" stop-opacity="0"/>'
                  '<stop offset=".5" stop-color="{0}"/><stop offset="1" stop-color="{0}" stop-opacity="0"/>'
                  '</linearGradient>'.format(t["line2"]))
    s.add(f'<rect x="150" y="24" width="900" height="1" fill="url(#fl)"/>')
    s.add(s.t("geist_md", display_name(d, c), W / 2, 80, 16, t["text2"], anchor="middle"))
    upd = x["updated"].strftime("%d %b %Y").lstrip("0")
    s.add(s.t("gmono", f"Updated {upd} · rendered from live GitHub data", W / 2, 108, 13, t["text3"],
              anchor="middle"))
    return s.render()


def build(d, c):
    x = derive(d)
    projects = d.get("projects", [])
    assets = {}
    for th, t in THEMES.items():
        a = {"hero": hero(d, c, x, t), "bento": bento(d, c, x, t), "toolkit": toolkit(c, t),
             "footer": footer(d, c, x, t),
             "s-activity": section(t, "Activity", "A year of work, pulled from GitHub every morning."),
             "s-work": section(t, "Selected work", "Pinned repositories." if d.get("projects_source") == "pinned"
                               else "Most-starred repositories."),
             "s-toolkit": section(t, "Toolkit", "What I build with.")}
        for i, p in enumerate(projects, 1):
            a[f"work-{i}"] = project(p, t, "wide" if (i == len(projects) and len(projects) % 2 == 1) else ("left" if i % 2 else "right"))
        for i, it in enumerate(c.get("contact", [])):
            a[f"btn-{i}"] = button(it, i == 0, t)
        for k, v in a.items():
            assets.setdefault(k, {})[th] = v

    name = display_name(d, c)
    md = [header_comment(NAME), pic("hero", f"{name}, {c.get('role', '')}"), ""]
    btns = [f'<a href="{esc(it["url"])}">{pic(f"btn-{i}", it["label"], height=40)}</a>'
            for i, it in enumerate(c.get("contact", []))]
    if btns:
        md += ['<p align="center">', "  " + "&nbsp;\n  ".join(btns), "</p>", ""]
    md += [about_md(c), "", pic("s-activity", "Activity"), "", pic("bento", "Activity and stats"), ""]
    if projects:
        md += [pic("s-work", "Selected work"), ""]
        cells = []
        for i, p in enumerate(projects, 1):
            wide = i == len(projects) and len(projects) % 2 == 1
            cells.append(f'<a href="{esc(p["url"])}">{pic(f"work-{i}", p["name"], width="100%" if wide else "50%")}</a>')
        md.append("<p>" + "".join(cells) + "</p>")
        md.append("")
    if c.get("stack"):
        md += [pic("s-toolkit", "Toolkit"), "", pic("toolkit", "Toolkit"), ""]
    md += [pic("footer", "Footer"), ""]
    return assets, "\n".join(md)
