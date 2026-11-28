"""I · Showcase. A GitSkins-style profile README: flat near-black cards, thin borders, cyan eyebrows in
mono caps, big bold numbers, outlined tool chips. Every number comes from skin.json except the flat
activity heatmap in the hero, which a live build (the daily workflow) draws from the contribution calendar.
Six blocks: hero (core stack, live heatmap, career scoreboard), toolkit, projects, career, certifications, footer."""
import re

from content import model
from core import PULSE_CSS, Svg, arrow, esc, fit, header_comment, icon, line, pulse, rect, truncate, tw, wrap, about_md
from designs.minimal import glyph, odometer, tool, tuned

NAME = "showcase"
ASSET_DIR = "assets/cards"
W = 1200
C = {"card": "#0D1321", "card2": "#111A2B", "border": "#1C2537", "border2": "#27324A",
     "t1": "#F3F6FB", "t2": "#9AA6BF", "t3": "#5E6A85", "cyan": "#22D3EE", "yellow": "#FACC15", "green": "#39D353"}
GH = ["#161B22", "#0E4429", "#006D32", "#26A641", "#39D353"]      # GitHub's own contribution greens
CAPS = 2.6
CSS = (PULSE_CSS +
       "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
       "@keyframes roll{from{transform:translateY(0)}}"
       "@keyframes grow{from{transform:scaleY(0)}}"
       "@keyframes rise{from{opacity:0;transform:translateY(10px)}}"
       "@keyframes pop{from{opacity:0;transform:scale(.7)}}"
       "@keyframes draw{from{stroke-dashoffset:var(--L)}}")
Q = chr(34)


def hexmix(a, b, k):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(pa, pb))


def card(s, w, h, rx=18):
    s.css.append(CSS)
    s.add(rect(0, 0, w, h, rx, C["card"]))
    s.add(rect(0.5, 0.5, w - 1, h - 1, rx, "none", C["border"], 1))
    s.add(line(rx, 0.75, w - rx, 0.75, "#FFFFFF", 1, 0.06))


def eyebrow(s, x, y, text, col=None, anchor="start", size=13.5):
    s.add(s.t("gmono_md", text.upper(), x + (CAPS if anchor == "end" else 0), y, size, col or C["cyan"],
              tracking=CAPS, anchor=anchor))


def brand(name):
    _, _, col = tool({"name": name})
    return tuned(col or C["cyan"], C["card"], 3.0)


def mark(name, x, y, size, col):
    kind, val, _ = tool({"name": name})
    return icon(val, x, y, size, col) if kind == "icon" and val else glyph(val, x, y, size, col, C["card"])


def chip(s, name, x, y, h=36, size=13.5, delay=None):
    """Outlined tool chip: brand-coloured mark and border, white label."""
    col = brand(name)
    w = 14 + 18 + 9 + tw("geist_md", name, size) + 16
    st = (f' style="transform-origin:{x + w / 2:.0f}px {y + h / 2:.0f}px;transform-box:view-box;'
          f'animation:pop .5s {delay:.2f}s cubic-bezier(.2,.9,.3,1.2) backwards"') if delay is not None else ""
    s.add(f'<g{st}>{rect(x, y, w, h, h / 2, col, extra=" fill-opacity=" + Q + ".07" + Q)}'
          f'{rect(x + 0.6, y + 0.6, w - 1.2, h - 1.2, h / 2, "none", col, 1.2, " stroke-opacity=" + Q + ".55" + Q)}'
          f'{mark(name, x + 14, y + (h - 18) / 2, 18, col)}'
          f'{s.t("geist_md", name, x + 41, y + h / 2 + size * 0.36, size, C["t1"])}</g>')
    return w


# ------------------------------------------------------------------ hero

def hero(m, live=False):
    """Name, typing roles, tagline and core stack; with live data the flat activity heatmap sits
    under them (where the 3D grid used to be); then the career scoreboard."""
    impact = m.c.get("impact") or []
    core = m.c.get("core_stack") or []
    hm_h = 280 if live else 0          # heatmap block: header, month labels, 7 rows, caption
    ty0 = 304 + hm_h
    H = (ty0 + 148) if impact else (300 + hm_h)
    desc = m.tagline
    if live:
        desc += (f" Last 12 months: {m.total:,} contributions, {m.active} active days, "
                 f"longest streak {m.best} days.")
    s = Svg(W, H, f"{m.name}, {m.cls}", desc)
    card(s, W, H, 20)
    eyebrow(s, 48, 62, f"{m.cls} · @{m.login}")
    loc = dict(m.attrs).get("BASE") or m.location or ""
    right = "open to work"
    eyebrow(s, W - 48, 62, right, C["green"], anchor="end")
    rx = W - 48 - tw("gmono_md", right.upper(), 13.5, CAPS) - 16
    s.add(pulse(rx, 57, 4, C["green"], 2.6))
    if loc:
        eyebrow(s, rx - 16, 62, loc, C["t3"], anchor="end")
    ns = fit("geist_sb", m.name, 58, 760, -0.035)
    s.add(s.t("geist_sb", m.name, 46, 134, ns, C["t1"], tracking=-0.035 * ns))

    # typing roles; the resting state shows the first one in full
    roles = m.c.get("roles") or [m.cls]
    fs, ty = 21, 178
    s.add(s.t("gmono_md", ">", 48, ty, fs, C["cyan"]))
    px = 48 + tw("gmono_md", "> ", fs)
    T = 3.4
    cyc = T * len(roles)
    caret_t, caret_x = [0.0], [px + tw("gmono_md", roles[0], fs) + 4]
    for k, role in enumerate(roles):
        L = len(role)
        t0, t_typed, t_hold, t_del = k * T, k * T + 1.0, k * T + 2.5, k * T + 3.1
        pts = [(t0 + (t_typed - t0) * j / L, tw("gmono_md", role[:j], fs)) for j in range(0, L + 1)]
        pts.append((t_hold, pts[-1][1]))
        pts += [(t_hold + (t_del - t_hold) * (L - j) / L, tw("gmono_md", role[:j], fs)) for j in range(L - 1, -1, -1)]
        pairs = sorted({round(t / cyc, 4): v for t, v in pts}.items())
        if pairs[0][0] > 0:
            pairs.insert(0, (0.0, 0.0))
        base = tw("gmono_md", role, fs) if k == 0 else 0
        s.defs.append(f'<clipPath id="ty{k}"><rect x="{px}" y="{ty - fs}" width="{base:.1f}" height="{fs + 9}">'
                      f'<animate attributeName="width" dur="{cyc}s" repeatCount="indefinite" calcMode="discrete" '
                      f'keyTimes="{";".join(str(a) for a, _ in pairs)}" values="{";".join(f"{v:.1f}" for _, v in pairs)}"/>'
                      f'</rect></clipPath>')
        s.add(f'<g clip-path="url(#ty{k})">{s.t("gmono_md", role, px, ty, fs, C["t1"])}</g>')
        for a, v in pairs:
            if k * T / cyc - 1e-6 <= a < (k + 1) * T / cyc - 1e-6 and a > 0:
                caret_t.append(a)
                caret_x.append(px + v + 4)
    s.add(f'<rect x="{caret_x[0]:.1f}" y="{ty - fs * 0.8:.1f}" width="2.5" height="{fs * 0.95:.1f}" fill="{C["cyan"]}" '
          f'style="animation:blink 1s steps(1) infinite"><animate attributeName="x" dur="{cyc}s" repeatCount="indefinite" '
          f'calcMode="discrete" keyTimes="{";".join(str(a) for a in caret_t)}" '
          f'values="{";".join(f"{v:.1f}" for v in caret_x)}"/></rect>')
    s.add(s.t("geist", truncate("geist", m.tagline, 16.5, W - 96), 48, 214, 16.5, C["t2"]))

    # core stack, as outlined chips
    if core:
        eyebrow(s, 48, 268, "core stack", C["t3"], size=11.5)
        x = 48 + tw("gmono_md", "CORE STACK", 11.5, CAPS) + 22
        for k, name in enumerate(core):
            x += chip(s, name, x, 246, delay=0.3 + k * 0.06) + 10

    # flat daily heatmap, live data only
    if live:
        eyebrow(s, 48, 340, "activity · last 12 months", C["t3"], size=11.5)
        right = f"{m.total:,} contributions"
        eyebrow(s, W - 48, 340, right, C["yellow"], anchor="end", size=11.5)
        _, gb = heatmap(s, m, 48, 384, W - 48)
        bd = busiest_day(m)
        cap = (f"{m.active} active days  ·  longest streak {m.best} {'day' if m.best == 1 else 'days'}"
               + (f"  ·  most active on {bd}s" if bd else ""))
        s.add(s.t("geist", cap, 48, gb + 32, 13.5, C["t2"]))
        legend(s, W - 48, gb + 32)

    # career scoreboard: real numbers that never go stale
    if impact:
        th, gap = 112, 16
        n = len(impact)
        tw_ = (W - 96 - gap * (n - 1)) / n
        for i, it in enumerate(impact):
            x = 48 + i * (tw_ + gap)
            s.add(rect(x, ty0, tw_, th, 12, C["card2"], C["border2"], 1))
            s.add(line(x + 12, ty0 + 0.75, x + tw_ - 12, ty0 + 0.75, C["cyan"], 1.4, 0.55))
            odometer(s, "geist_sb", it["value"], x + 20, ty0 + 50, 32, C["t1"], delay=0.5 + i * 0.15, ident=f"h{i}")
            for j, ln in enumerate(wrap("geist", it["label"], 13.5, tw_ - 40, 2)):
                s.add(s.t("geist", ln, x + 20, ty0 + 74 + j * 18, 13.5, C["t2"]))
            eyebrow(s, x + tw_ - 18, ty0 + 30, it.get("source", ""), C["t3"], anchor="end", size=10.5)
    return s.render()


def button(item, primary):
    H, fs = 48, 15
    col = {"linkedin": "#0A66C2", "notion": "#FFFFFF", "gmail": "#EA4335"}.get(item.get("icon", ""),
                                                                            C["cyan"] if item.get("glyph") else C["yellow"])
    col = tuned(col, C["card"], 3.0)
    w = 18 + 18 + 10 + tw("geist_sb", item["label"], fs) + 22
    s = Svg(round(w), H, item["label"])
    s.add(rect(0, 0, w, H, H / 2, C["card"]))
    s.add(rect(0.6, 0.6, w - 1.2, H - 1.2, H / 2 - 0.6, "none", C["cyan"] if primary else C["border2"], 1.3))
    if item.get("icon"):
        s.add(icon(item["icon"], 18, (H - 18) / 2, 18, col))
    elif item.get("glyph"):
        s.add(glyph(item["glyph"], 18, (H - 18) / 2, 18, col, C["card"]))
    else:
        s.add(rect(20, H / 2 - 9, 13, 17, 2.5, "none", col, 1.6))
    s.add(s.t("geist_sb", item["label"], 46, H / 2 + 5.4, fs, C["t1"]))
    return s.render()


# ------------------------------------------------------------------ about

def runs_of(md):
    """'plain **bold**, plain' -> [(word, bold, glued_to_previous), ...]"""
    out, prev_ws = [], True
    for k, part in enumerate(re.split(r"\*\*", md)):
        if not part:
            continue
        words = part.split()
        for j, w in enumerate(words):
            glued = j == 0 and bool(out) and not (part[0].isspace() or prev_ws)
            out.append((w, k % 2 == 1, glued))
        prev_ws = part[-1].isspace()
    return out


def rich(s, words, x, y, size, max_w, lh, delay):
    """Word-wrapped paragraph; bold words are brighter and a touch heavier. Each line is a single
    <text> with tspans, so the browser does the spacing. Returns the next baseline."""
    sp = tw("geist", " ", size)
    lines, cur, cw = [], [], 0.0
    for w, b, glued in words:
        ww = tw("geist_md" if b else "geist", w, size)
        gap = 0 if (glued or not cur) else sp
        if cur and not glued and cw + gap + ww > max_w:
            lines.append(cur)
            cur, cw, gap = [], 0.0, 0
        cur.append((w, b, glued))
        cw += gap + ww
    if cur:
        lines.append(cur)
    for j, ln in enumerate(lines):
        spans, run, run_b = [], "", None
        for i, (w, b, glued) in enumerate(ln):
            piece = ("" if (i == 0 or glued) else " ") + w
            if run_b is None or b == run_b:
                run, run_b = run + piece, b
            else:
                spans.append((run, run_b))
                run, run_b = piece, b
        spans.append((run, run_b))
        body = ""
        for text, b in spans:
            key = "geist_md" if b else "geist"
            s.used.setdefault(key, set()).update(text)
            body += (f'<tspan class="f-{key}" fill="{C["t1"] if b else C["t2"]}">{esc(text)}</tspan>')
        s.add(f'<g style="animation:rise .6s {delay + j * 0.08:.2f}s ease-out backwards">'
              f'<text x="{x}" y="{y + j * lh:.1f}" font-size="{size}" xml:space="preserve">{body}</text></g>')
    return y + len(lines) * lh


def pill(s, text, x, y, h=34, size=13.5, delay=None, col=None):
    col = col or C["cyan"]
    w = tw("geist_md", text, size) + 34
    st = (f' style="transform-origin:{x + w / 2:.0f}px {y + h / 2:.0f}px;transform-box:view-box;'
          f'animation:pop .5s {delay:.2f}s cubic-bezier(.2,.9,.3,1.2) backwards"') if delay is not None else ""
    s.add(f'<g{st}>{rect(x, y, w, h, h / 2, col, extra=" fill-opacity=" + Q + ".07" + Q)}'
          f'{rect(x + 0.6, y + 0.6, w - 1.2, h - 1.2, h / 2, "none", col, 1.2, " stroke-opacity=" + Q + ".45" + Q)}'
          f'<circle cx="{x + 15:.1f}" cy="{y + h / 2:.1f}" r="2.6" fill="{col}"/>'
          f'{s.t("geist_md", text, x + 25, y + h / 2 + size * 0.36, size, C["t1"])}</g>')
    return w


def about_paragraphs(c):
    """The about text without its closing 'Open to ... roles. Available now.' line, which the card
    shows as role pills instead."""
    text = c.get("about_short") or ""
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    return [re.sub(r"\s*Open to .*$", "", p, flags=re.S) for p in paras]


def about(m):
    paras = about_paragraphs(m.c)
    roles = m.c.get("roles") or []
    size, lh, maxw = 17, 28, W - 80
    # measure first, then draw (heights depend on wrapping)
    probe = Svg(W, 10, "")
    y = 104
    for p in paras:
        y = rich(probe, runs_of(p), 40, y, size, maxw, lh, 0) + 14
    rows_y = y + 22
    H = rows_y + 34 + 40
    plain = " ".join(re.sub(r"\*\*", "", p) for p in paras)
    s = Svg(W, H, "About", plain + (" Open to " + ", ".join(roles) + " roles. Available now." if roles else ""))
    card(s, W, H)
    eyebrow(s, 40, 56, "About")
    right = "available now"
    eyebrow(s, W - 40, 56, right, C["green"], anchor="end")
    s.add(pulse(W - 40 - tw("gmono_md", right.upper(), 13.5, CAPS) - 16, 51, 4, C["green"], 2.6))
    y = 104
    for i, p in enumerate(paras):
        y = rich(s, runs_of(p), 40, y, size, maxw, lh, 0.15 + i * 0.2) + 14
    if roles:
        s.add(line(40, rows_y - 22, W - 40, rows_y - 22, C["border"]))
        eyebrow(s, 40, rows_y + 22, "open to", C["t3"], size=11.5)
        x = 40 + tw("gmono_md", "OPEN TO", 11.5, CAPS) + 22
        for k, r in enumerate(roles):
            x += pill(s, r, x, rows_y, delay=0.5 + k * 0.06) + 10
    return s.render()


# ------------------------------------------------------------------ toolkit

def toolkit(m):
    groups = m.inventory
    lab_w, x_end = 210, W - 40
    layout, y, k = [], 96, 0
    for g in groups:
        items = sorted(g["items"], key=lambda it: -it["lvl"])
        xx, gy, row = 40 + lab_w, y, []
        for it in items:
            wch = 14 + 18 + 9 + tw("geist_md", it["name"], 13.5) + 16
            if xx + wch > x_end and xx > 40 + lab_w:
                xx, y = 40 + lab_w, y + 46
            row.append((it["name"], xx, y, k))
            xx += wch + 10
            k += 1
        layout.append((g["group"], gy, row))
        y += 46 + 20
    H = y + 6
    s = Svg(W, H, "Toolkit: " + "; ".join(f'{g["group"]}: {", ".join(it["name"] for it in g["items"])}' for g in groups))
    card(s, W, H)
    eyebrow(s, 40, 56, "Toolkit")
    eyebrow(s, W - 40, 56, f"{sum(len(g['items']) for g in groups)} tools", C["t3"], anchor="end")
    for gi, (label, gy, row) in enumerate(layout):
        if gi:
            s.add(line(40, gy - 12, W - 40, gy - 12, C["border"]))
        eyebrow(s, 40, gy + 23, label, C["t3"], size=11.5)
        for name, x, y_, k in row:
            chip(s, name, x, y_, delay=0.1 + k * 0.03)
    return s.render()


# ------------------------------------------------------------------ projects

def missions_head(m):
    H = 84
    s = Svg(W, H, "Featured work")
    card(s, W, H, 16)
    eyebrow(s, 40, 50, "Missions · featured work")
    shipped = sum(1 for mi in m.missions if mi["status"] == "cleared")
    eyebrow(s, W - 40, 50, f"{len(m.missions)} projects · {shipped} shipped", C["t3"], anchor="end")
    return s.render()


def mission(mi, i):
    H = 96
    s = Svg(W, H, f'{mi["title"]}: {mi.get("summary", "")}')
    card(s, W, H, 14)
    s.add(f'<g style="animation:rise .6s {0.1 + 0.1 * i:.2f}s ease-out backwards">')
    s.add(s.t("gmono_md", f"{i:02d}", 32, 55, 15, C["t3"]))
    lead = (mi.get("stack") or ["SQL"])[0]
    col = brand(lead)
    s.add(rect(78, 28, 40, 40, 10, col, extra=' fill-opacity=".12"'))
    s.add(rect(78.6, 28.6, 38.8, 38.8, 9.4, "none", col, 1, ' stroke-opacity=".45"'))
    s.add(mark(lead, 88, 38, 20, col))
    s.add(s.t("geist_sb", truncate("geist_sb", mi["title"], 18, 700, -0.2), 140, 44, 18, C["t1"], tracking=-0.2))
    s.add(s.t("geist", truncate("geist", mi.get("metric_label") or mi.get("summary", ""), 14.5, 700), 140, 70, 14.5, C["t2"]))
    met = mi.get("metric", "")
    ms = fit("geist_sb", met, 26, 210, -0.02)
    s.add(s.t("geist_sb", met, W - 70, 52, ms, C["cyan"], anchor="end", tracking=-0.5))
    sub = mi.get("category", "")
    if mi["status"] == "in progress":
        s.add(pulse(W - 70 - tw("geist", sub, 12.5) - 12, 70, 3.5, C["yellow"], 2.4))
    s.add(s.t("geist", sub, W - 70, 74, 12.5, C["t3"], anchor="end"))
    s.add(arrow(W - 38, 48, 10, C["t3"], 1.6))
    s.add("</g>")
    return s.render()


# ------------------------------------------------------------------ activity (flat daily heatmap)

WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
HM_ROWS = 7


def busiest_day(m):
    return WEEKDAYS[max(range(7), key=lambda i: m.by_weekday[i])] if m.total else ""


def heatmap(s, m, x0, gy, x1, cell=16, gap=4):
    """Flat GitHub-style calendar inside the hero, right-aligned to x1. Cells ripple in diagonally
    once, then a soft band of light sweeps across the squares every few seconds and the latest day
    glows. With motion off it is simply the finished grid."""
    import datetime as dt
    weeks = m.weeks[-53:]
    pitch = cell + gap
    gw = len(weeks) * pitch - gap
    gx = x1 - gw
    band = 150
    travel = gw + band + 40
    s.css.append(".hm{transform-box:fill-box;transform-origin:center;"
                 "animation:cellin .55s cubic-bezier(.2,.9,.3,1.25) backwards}"
                 "@keyframes cellin{from{opacity:0;transform:scale(.3)}}"
                 "@keyframes glow{50%{opacity:.15}}"
                 f"@keyframes sweep{{0%{{transform:translateX(0)}}60%,100%{{transform:translateX({travel:.0f}px)}}}}")
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        s.add(s.t("gmono", lab, x0, gy + r * pitch + cell - 3.5, 11.5, C["t3"]))
    last_label = -9
    for wi, wk in enumerate(weeks):
        first = dt.date.fromisoformat(wk[0]["date"])
        if first.day <= 7 and wi - last_label >= 3 and (wi > 0 or first.day == 1):
            s.add(s.t("gmono", first.strftime("%b"), gx + wi * pitch, gy - 12, 11.5, C["t3"]))
            last_label = wi
    cells, clip = [], []
    for wi, wk in enumerate(weeks):
        for dd in wk:
            x, y = gx + wi * pitch, gy + dd["weekday"] * pitch
            delay = 0.35 + wi * 0.016 + dd["weekday"] * 0.035
            cells.append(f'<rect class="hm" x="{x:.0f}" y="{y:.0f}" width="{cell}" height="{cell}" rx="3.5" '
                         f'fill="{GH[m.x["level"](dd["count"])]}" style="animation-delay:{delay:.2f}s"/>')
            clip.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{cell}" height="{cell}" rx="3.5"/>')
    s.add("".join(cells))
    # the sweep: a light band that only shows through the squares
    s.defs.append(f'<clipPath id="hmc">{"".join(clip)}</clipPath>'
                  f'<linearGradient id="hmg" x1="0" x2="1"><stop offset="0" stop-color="#7EE787" stop-opacity="0"/>'
                  f'<stop offset=".5" stop-color="#7EE787" stop-opacity=".42"/>'
                  f'<stop offset="1" stop-color="#7EE787" stop-opacity="0"/></linearGradient>')
    s.add(f'<g clip-path="url(#hmc)"><rect x="{gx - band - 20:.0f}" y="{gy - 4}" width="{band}" height="{HM_ROWS * pitch + 8}" '
          f'fill="url(#hmg)" style="animation:sweep 7s 2.4s cubic-bezier(.45,0,.25,1) infinite"/></g>')
    if weeks and weeks[-1]:
        dd = weeks[-1][-1]
        x, y = gx + (len(weeks) - 1) * pitch, gy + dd["weekday"] * pitch
        s.add(f'<rect x="{x - 2.5:.1f}" y="{y - 2.5:.1f}" width="{cell + 5}" height="{cell + 5}" rx="5.5" fill="none" '
              f'stroke="{C["cyan"]}" stroke-width="1.4" style="animation:glow 2.6s 2.2s ease-in-out infinite"/>')
    return gx, gy + HM_ROWS * pitch - gap


def legend(s, x1, y):
    lx = x1
    s.add(s.t("gmono", "More", lx, y, 11.5, C["t3"], anchor="end"))
    lx -= tw("gmono", "More", 11.5) + 8
    for lvl in range(4, -1, -1):
        lx -= 12
        s.add(rect(lx, y - 10.5, 12, 12, 3, GH[lvl]))
        lx -= 3
    s.add(s.t("gmono", "Less", lx - 5, y, 11.5, C["t3"], anchor="end"))


# ------------------------------------------------------------------ career

def career(m):
    stages = list(reversed(m.campaign))
    H = 300
    s = Svg(W, H, "Career: " + "; ".join(f'{st["when"]} {st["title"]}, {st["org"]}' for st in stages))
    card(s, W, H)
    eyebrow(s, 40, 56, "Career")
    eyebrow(s, W - 40, 56, "engineering to data", C["t3"], anchor="end")
    n = len(stages)
    colw = (W - 80) / n
    y0 = 140
    x0, x1 = 40 + colw / 2, 40 + colw * (n - 0.5)
    L = x1 - x0
    s.add(line(x0, y0, x1, y0, C["border2"], 2))
    s.add(f'<line x1="{x0:.0f}" y1="{y0}" x2="{x1:.0f}" y2="{y0}" stroke="{C["cyan"]}" stroke-width="2" '
          f'stroke-opacity=".7" stroke-dasharray="{L:.0f}" style="--L:{L:.0f};animation:draw 1.8s .2s ease-out backwards"/>')
    for k, st in enumerate(stages):
        cx = 40 + colw * (k + 0.5)
        d = 0.25 + 0.25 * k
        live = st["status"] == "in progress"
        col = C["yellow"] if live else C["cyan"]
        s.add(f'<g style="animation:rise .6s {d:.2f}s ease-out backwards">')
        s.add(s.t("gmono_md", st["when"].upper(), cx, y0 - 26, 12.5, col, tracking=1.4, anchor="middle"))
        s.add(f'<circle cx="{cx:.0f}" cy="{y0}" r="7" fill="{C["card"]}" stroke="{col}" stroke-width="2.4"/>')
        if live:
            s.add(f'<circle cx="{cx:.0f}" cy="{y0}" r="7" fill="none" stroke="{col}" stroke-width="2" '
                  f'style="transform-origin:{cx:.0f}px {y0}px;transform-box:view-box;animation:pulse 2.4s ease-out infinite"/>')
        tl = wrap("geist_sb", st["title"], 14.5, colw - 18, 2)
        for j, ln in enumerate(tl):
            s.add(s.t("geist_sb", ln, cx, y0 + 40 + j * 19, 14.5, C["t1"], anchor="middle"))
        for j, ln in enumerate(wrap("geist", st["org"], 13, colw - 18, 2)):
            s.add(s.t("geist", ln, cx, y0 + 46 + 19 * len(tl) + j * 17, 13, C["t2"], anchor="middle"))
        s.add("</g>")
    return s.render()


# ------------------------------------------------------------------ certifications + footer

ISSUER = {"google": "#4285F4", "datacamp": "#03EF62", "databricks": "#FF3621"}


def cert(a, i, n):
    CW, H = 400, 150
    left = 0 if i == 1 else (8 if i == n else 4)
    w = 392
    col = tuned(next((v for k, v in ISSUER.items() if k in a["issuer"].lower()), C["cyan"]), C["card"], 3.0)
    s = Svg(CW, H + 12, f'{a["title"]}, {a["issuer"]}, {a["date"]}')
    s.add(f'<g transform="translate({left} 0)">')
    card(s, w, H, 16)
    s.add(f'<circle cx="34" cy="38" r="5" fill="{col}"/>')
    eyebrow(s, 48, 43, f'certified · {a["date"]}', C["t3"], size=11.5)
    for j, ln in enumerate(wrap("geist_sb", a["title"], 16.5, w - 56, 2)):
        s.add(s.t("geist_sb", ln, 28, 78 + j * 22, 16.5, C["t1"], tracking=-0.2))
    s.add(s.t("geist", a["issuer"], 28, H - 24, 13, C["t2"]))
    eyebrow(s, w - 44, H - 24, "verify", C["cyan"], anchor="end", size=11.5)
    s.add(arrow(w - 30, H - 28.5, 8, C["cyan"], 1.6))
    s.add("</g>")
    return s.render()


def footer(m):
    H = 112
    s = Svg(W, H, "Thanks for visiting")
    card(s, W, H, 16)
    eyebrow(s, W / 2, 48, "thanks for visiting", anchor="middle")
    end = W / 2 + tw("gmono_md", "THANKS FOR VISITING", 13.5, CAPS) / 2 + 6
    s.add(rect(end, 37, 8, 14, 1, C["cyan"], extra=' style="animation:blink 1.1s steps(1) infinite"'))
    s.add(s.t("geist", m.c.get("footer", ""), W / 2, 80, 14.5, C["t2"], anchor="middle"))
    return s.render()


def build(d, c):
    m = model(d, c)
    live = not d.get("offline")          # --offline renders from skin.json alone, so no heatmap
    cards = {"hero": hero(m, live), "about": about(m), "toolkit": toolkit(m), "missions": missions_head(m),
             "career": career(m), "footer": footer(m)}
    for i, mi in enumerate(m.missions, 1):
        cards[f"mission-{i}"] = mission(mi, i)
    for i, a in enumerate(m.achievements, 1):
        cards[f"cert-{i}"] = cert(a, i, len(m.achievements))
    for i, it in enumerate(m.contact):
        cards[f"btn-{i}"] = button(it, i == 0)

    def img(name, alt, attr='width="100%"'):
        return f'<img src="./{ASSET_DIR}/{name}.svg" alt="{esc(alt)}" {attr}>'

    if live:
        md = ["<!-- README generated by skin/build.py (design: showcase) from skin.json and the public contribution",
              "     calendar, refreshed daily by .github/workflows/readme-skin.yml. Edit skin.json, not this file. -->", ""]
    else:
        md = ["<!-- README generated by skin/build.py (design: showcase) from skin.json alone (--offline), so it",
              "     needs no Actions or API. The daily workflow adds the activity heatmap. Edit skin.json, not this file. -->", ""]
    md += [img("hero", f"{m.name}, {m.cls}"), ""]
    h = 'height="40"'
    buttons = ['<p align="center">', "  " + "&nbsp;\n  ".join(
        f'<a href="{esc(it["url"])}">{img(f"btn-{i}", it["label"], h)}</a>' for i, it in enumerate(m.contact)), "</p>", ""]
    md += buttons
    about_alt = " ".join(re.sub(r"\*\*", "", p) for p in about_paragraphs(c))
    md += [img("about", about_alt), "", img("toolkit", "Toolkit"), "", img("missions", "Featured work"), ""]
    md += [f'<a href="{esc(mi["url"])}">{img(f"mission-{i}", mi["title"])}</a>' for i, mi in enumerate(m.missions, 1)]
    md += ["", img("career", "Career"), ""]
    if m.achievements:
        wattr = f'width="{100 / len(m.achievements):.3f}%"'
        md.append("<p>" + "".join(f'<a href="{esc(a["url"])}">{img(f"cert-{i}", a["title"], wattr)}</a>'
                                  for i, a in enumerate(m.achievements, 1)) + "</p>")
        md.append("")
    md += [img("footer", "Thanks for visiting"), ""]
    md += buttons            # contact again at the end, so nobody has to scroll back up
    return {k: {"": v} for k, v in cards.items()}, "\n".join(md)
