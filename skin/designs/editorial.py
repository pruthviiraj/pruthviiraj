"""A · Editorial. The README as a magazine: a cover, then typeset inside pages.
Bodoni Moda (display cut) and Inter. No boxes, hairlines only; brass marks numbers and today."""
from core import (Svg, arrow, avatar, cap, derive, display_name, esc, fit, fmt_k, initials, line, pic,
                  rect, tagline, truncate, tw, wrap, about_md, header_comment)

NAME = "editorial"
THEMES = {
    "light": {"paper": "#EDEAE3", "ink": "#0D0E10", "ink2": "#3A3936", "muted": "#77736B",
              "hair": "#D9D4CA", "accent": "#8A6D2C", "brass": "#C9A961", "plate": "#E2DDD3",
              "heat": ["#EFECE6", "#DCD7CD", "#BAB4A8", "#8C867B", "#4F4B45"]},
    "dark":  {"paper": "#0D0E10", "ink": "#EDEAE3", "ink2": "#C9C5BC", "muted": "#8F8B83",
              "hair": "#2C2E34", "accent": "#C9A961", "brass": "#C9A961", "plate": "#17181C",
              "heat": ["#191B20", "#2C2E33", "#4A4946", "#7B7871", "#BDB9B0"]},
}
CAPS = 2.2   # tracking for small caps labels, px


def cover(d, c, x, t):
    W, P = 1200, 60
    name = display_name(d, c)
    s = Svg(W, 10, name, tagline(d, c))
    # masthead
    month = x["updated"].strftime("%B %Y").upper()
    left = f'@{d["login"]}'.upper()
    s.add(s.t("inter_md", left, P, 78, 13, t["ink"], tracking=CAPS))
    s.add(s.t("inter_md", "PORTFOLIO", W / 2, 78, 13, t["ink"], tracking=CAPS * 1.6, anchor="middle"))
    vol = f'VOL. {x["years"]}'
    s.add(s.t("inter_md", f"  ·  {month}", W - P + CAPS, 78, 13, t["ink"], tracking=CAPS, anchor="end"))
    s.add(s.t("inter_md", vol, W - P - tw("inter_md", f"  ·  {month}", 13, CAPS), 78, 13, t["accent"],
              tracking=CAPS, anchor="end"))
    s.add(line(P, 98, W - P, 98, t["ink"], 2), line(P, 104, W - P, 104, t["ink"], 0.8))

    # the name, one line if it stays big, otherwise two
    trk = -0.018
    size = fit("bodoni", name, 236, W - 2 * P, trk)
    lines = [name]
    if size < 150 and " " in name:
        a, b = name.rsplit(" ", 1) if len(name.split()) > 2 else name.split(" ", 1)
        lines = [a, b]
        size = min(fit("bodoni", a, 210, W - 2 * P, trk), fit("bodoni", b, 210, W - 2 * P, trk))
    y = 104 + 40 + cap("bodoni", size)
    for i, ln in enumerate(lines):
        s.add(s.t("bodoni", ln, P - size * 0.03, y, size, t["ink"], tracking=trk * size))
        if i < len(lines) - 1:
            y += size * 0.9
    rule_y = y + size * 0.12 + 30
    s.add(line(P, rule_y, W - P, rule_y, t["hair"]))

    # portrait plate, right
    pw, ph = 300, 352
    px, py = W - P - pw, rule_y + 36
    img = avatar(s, d, px + pw / 2, py + ph / 2, 0, "cover", shape="rect", w=pw, h=ph,
                 mono=c.get("avatar_style", "mono") != "natural")
    if img:
        s.add(img, rect(px, py, pw, ph, 0, "none", t["ink"], 0.6, ' stroke-opacity="0.25"'))
    else:
        s.add(rect(px, py, pw, ph, 0, t["plate"]))
        s.add(s.t("bodoni_i", initials(name), px + pw / 2, py + ph / 2 + cap("bodoni_i", 150) / 2, 150,
                  t["accent"], anchor="middle"))
    s.add(s.t("inter_md", "PORTRAIT", px, py + ph + 26, 10.5, t["muted"], tracking=CAPS))
    s.add(s.t("inter", f'github.com/{d["login"]}', px + pw, py + ph + 26, 12, t["muted"], anchor="end"))

    # deck, left
    col_w = px - P - 60
    deck = wrap("bodoni_i", tagline(d, c), 40, col_w, 3)
    dy = py + cap("bodoni_i", 40) + 4
    for ln in deck:
        s.add(s.t("bodoni_i", ln, P, dy, 40, t["ink"]))
        dy += 50

    # facts, bottom-left
    facts = [("BASED IN", d.get("location") or "—"),
             ("PRACTICE", c.get("role") or "—"),
             ("STATUS", c.get("status") or f'{d["public_repos"]} repositories')]
    fy = py + ph
    fw = col_w / 3
    s.add(line(P, fy - 78, P + col_w, fy - 78, t["hair"]))
    for i, (lab, val) in enumerate(facts):
        fx = P + i * fw + (24 if i else 0)
        if i:
            s.add(line(P + i * fw, fy - 62, P + i * fw, fy, t["hair"]))
        s.add(s.t("inter_md", lab, fx, fy - 40, 11.5, t["muted"], tracking=CAPS))
        dot = lab == "STATUS" and c.get("status")
        if dot:
            s.add(f'<circle cx="{fx + 5}" cy="{fy - 12}" r="4.5" fill="{t["brass"]}"/>')
        s.add(s.t("inter", truncate("inter", val, 19, fw - 36 - (16 if dot else 0)),
                  fx + (17 if dot else 0), fy - 6, 19, t["ink"]))

    s.h = py + ph + 64
    bg = rect(0, 0, W, s.h, 0, t["paper"])
    s.body.insert(0, bg)
    return s.render()


def section(t, n, title, caption):
    W = 1200
    s = Svg(W, 128, f"{n:02d} {title}")
    s.add(line(0, 26, W, 26, t["ink"], 1.5))
    s.add(s.t("bodoni_i", f"{n:02d}", 0, 100, 34, t["accent"]))
    s.add(s.t("bodoni_m", title, 66, 100, 64, t["ink"], tracking=-0.6))
    s.add(s.t("inter_md", caption.upper(), W + CAPS, 98, 12, t["muted"], tracking=CAPS, anchor="end"))
    return s.render()


def numbers(d, c, x, t):
    W = 1200
    s = Svg(W, 10, f'{d["total"]:,} contributions in the last year',
            f'{x["streak"]}-day streak, {d["stars"]:,} stars, {d["followers"]:,} followers')
    cols = [(f'{d["total"]:,}', "CONTRIBUTIONS", "in the last twelve months"),
            (str(x["streak"]), "DAY STREAK", f'longest run {x["best"]} days'),
            (fmt_k(d["stars"]), "STARS EARNED", f'across {d["public_repos"]} repositories'),
            (fmt_k(d["followers"]), "FOLLOWERS", f'on GitHub since {x["since"]}')]
    cw = W / 4
    for i, (val, lab, sub) in enumerate(cols):
        x0 = i * cw + (36 if i else 0)
        if i:
            s.add(line(i * cw, 18, i * cw, 200, t["hair"]))
        vs = fit("bodoni_m", val, 112, cw - 52, -0.02)
        s.add(s.t("bodoni_m", val, x0 - 4, 128, vs, t["ink"], tracking=-0.02 * vs))
        s.add(s.t("inter_md", lab, x0, 166, 12, t["muted"], tracking=CAPS))
        s.add(s.t("inter", truncate("inter", sub, 15.5, cw - 48), x0, 192, 15.5, t["ink2"]))

    # Fig. 1: the year, monochrome, today in brass
    weeks = d["calendar"]
    gy, pitch = 262, W / len(weeks)
    cell = pitch - 6
    groups = {k: [] for k in range(5)}
    for wi, wk in enumerate(weeks):
        for dd in wk:
            groups[x["level"](dd["count"])].append(
                f'<rect x="{wi * pitch + 3:.1f}" y="{gy + dd["weekday"] * pitch:.1f}" '
                f'width="{cell:.1f}" height="{cell:.1f}" rx="1.5"/>')
    for k in range(5):
        s.add(f'<g fill="{t["heat"][k]}">{"".join(groups[k])}</g>')
    last = weeks[-1][-1]
    s.add(rect((len(weeks) - 1) * pitch + 3, gy + last["weekday"] * pitch, cell, cell, 1.5, t["brass"]))
    my = gy + 7 * pitch + 22
    prev, last_x = None, -99
    for wi, wk in enumerate(weeks):
        dte = wk[0]["date"]
        m = int(dte[5:7])
        if m != prev and wi * pitch - last_x > pitch * 3 and wi < len(weeks) - 2 and (prev or dte[8:] <= "07"):
            import datetime as _dt
            s.add(s.t("inter_md", _dt.date(2000, m, 1).strftime("%b").upper(), wi * pitch + 3, my, 11,
                      t["muted"], tracking=1.6))
            last_x = wi * pitch
        prev = m
    span = f'{x["first"].strftime("%B %Y")} to {x["last"].strftime("%B %Y")}'
    cap1 = f'Fig. 1 — Contributions, {span}. Busiest month: {x["peak_month"]}.'
    s.add(s.t("bodoni_i", truncate("bodoni_i", cap1, 23, W), 0, my + 46, 23, t["ink2"]))

    # Fig. 2: languages, as a contents list with leader dots
    ly = my + 100
    s.add(line(0, ly, W, ly, t["hair"]))
    s.add(s.t("bodoni_i", "Fig. 2 — Languages, by share of code in public repositories.", 0, ly + 44, 23, t["ink2"]))
    langs = d.get("languages") or []
    half = (len(langs) + 1) // 2
    colw, gap = 540, 120
    y0 = ly + 96
    for i, l in enumerate(langs):
        col, row = divmod(i, half)
        lx, yy = col * (colw + gap), y0 + row * 40
        nm, pc = l["name"], f'{l["pct"]:.1f}%'
        s.add(s.t("inter", nm, lx, yy, 18, t["ink"]))
        s.add(s.t("inter_md", pc, lx + colw, yy, 16, t["ink"], anchor="end"))
        a, b = lx + tw("inter", nm, 18) + 12, lx + colw - tw("inter_md", pc, 16) - 12
        if b > a:
            s.add(line(a, yy - 4, b, yy - 4, t["muted"], 1.4, extra=' stroke-dasharray="0.1 7" stroke-linecap="round"'))
    s.h = y0 + (half - 1) * 40 + 30
    return s.render()


def project(p, i, t):
    W, H = 1200, 136
    s = Svg(W, H, f'{p["name"]}: {p.get("description") or ""}')
    s.add(line(0, 1, W, 1, t["hair"]))
    s.add(s.t("bodoni_i", f"{i:02d}", 0, 80, 30, t["accent"]))
    s.add(s.t("bodoni_m", truncate("bodoni_m", p["name"], 48, 640), 68, 78, 48, t["ink"], tracking=-0.4))
    s.add(s.t("inter", truncate("inter", p.get("description") or "", 17, 700), 70, 112, 17, t["ink2"]))
    stars = fmt_k(p.get("stars", 0))
    s.add(s.t("bodoni_m", stars, W - 70, 78, 42, t["ink"], anchor="end"))
    meta = "STARS" + (f' · {p["language"].upper()}' if p.get("language") else "")
    s.add(s.t("inter_md", meta, W - 70 + CAPS, 110, 11, t["muted"], tracking=CAPS, anchor="end"))
    s.add(arrow(W - 16, 62, 15, t["ink"], 1.6))
    return s.render()


def toolkit(c, t):
    W, lh = 1200, 54
    groups = c.get("stack") or []
    s = Svg(W, 10, "Toolkit: " + ", ".join(it["name"] for g in groups for it in g["items"]))
    y = 0
    for g in groups:
        s.add(line(0, y + 1, W, y + 1, t["hair"]))
        s.add(s.t("inter_md", g["group"].upper(), 0, y + 62, 12, t["muted"], tracking=CAPS))
        x0, xx, yy = 260, 260, y + 66
        for j, it in enumerate(g["items"]):
            word = it["name"]
            sep = "  /  " if j < len(g["items"]) - 1 else ""
            wd, ws = tw("bodoni_m", word, 36), tw("bodoni_m", sep, 36)
            if xx + wd > W and xx > x0:
                xx, yy = x0, yy + lh
            s.add(s.t("bodoni_m", word, xx, yy, 36, t["ink"]))
            if sep:
                s.add(s.t("bodoni_m", sep, xx + wd, yy, 36, t["muted"]))
            xx += wd + ws
        y = yy + 34
    s.h = y
    return s.render()


def link(item, t):
    fs = 20
    label = item["label"]
    w = tw("inter_md", label, fs) + 34
    s = Svg(round(w + 4), 48, label)
    s.add(s.t("inter_md", label, 2, 28, fs, t["ink"]))
    s.add(arrow(w - 6, 20, 11, t["ink"], 1.6))
    s.add(line(2, 40, w + 2, 40, t["ink"], 1.3))
    return s.render()


def colophon(d, c, x, t):
    W, H = 1200, 214
    s = Svg(W, H, "Colophon")
    s.add(line(0, 26, W, 26, t["ink"], 1.5), line(0, 32, W, 32, t["ink"], 0.6))
    s.add(s.t("bodoni_i", display_name(d, c), 0, 110, 48, t["ink"]))
    upd = f'{x["updated"].day} {x["updated"].strftime("%B %Y")}'
    s.add(s.t("inter", f"Set in Bodoni Moda and Inter. Figures refresh daily from GitHub, last on {upd}.",
              0, 152, 15, t["muted"]))
    s.add(s.t("inter_md", (c.get("footer") or "").upper(), W + CAPS, 108, 12, t["muted"], tracking=CAPS,
              anchor="end"))
    s.add(s.t("inter_md", f'VOL. {x["years"]}', W + CAPS, 150, 12, t["accent"], tracking=CAPS, anchor="end"))
    return s.render()


def build(d, c):
    x = derive(d)
    assets = {}
    for th, t in THEMES.items():
        a = {"cover": cover(d, c, x, t), "numbers": numbers(d, c, x, t),
             "toolkit": toolkit(c, t), "colophon": colophon(d, c, x, t),
             "s-numbers": section(t, 1, "By the numbers", "live from GitHub"),
             "s-work": section(t, 2, "Selected work",
                               "pinned repositories" if d.get("projects_source") == "pinned" else "most starred"),
             "s-toolkit": section(t, 3, "Toolkit", "what I build with")}
        for i, p in enumerate(d.get("projects", []), 1):
            a[f"work-{i}"] = project(p, i, t)
        for i, it in enumerate(c.get("contact", [])):
            a[f"link-{i}"] = link(it, t)
        for k, v in a.items():
            assets.setdefault(k, {})[th] = v

    name = display_name(d, c)
    md = [header_comment(NAME), pic("cover", f"{name}, {c.get('role', '')}"), ""]
    links = [f'<a href="{esc(it["url"])}">{pic(f"link-{i}", it["label"], height=34)}</a>'
             for i, it in enumerate(c.get("contact", []))]
    if links:
        md += ["<p>", "  " + "&emsp;\n  ".join(links), "</p>", ""]
    md += [about_md(c), "", pic("s-numbers", "01 By the numbers"), "", pic("numbers", "Activity"), ""]
    if d.get("projects"):
        md += [pic("s-work", "02 Selected work"), ""]
        md += [f'<p><a href="{esc(p["url"])}">{pic(f"work-{i}", p["name"])}</a></p>'
               for i, p in enumerate(d["projects"], 1)]
        md.append("")
    if c.get("stack"):
        md += [pic("s-toolkit", "03 Toolkit"), "", pic("toolkit", "Toolkit"), ""]
    md += ["<br>", "", pic("colophon", "Colophon"), ""]
    return assets, "\n".join(md)
