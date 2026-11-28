"""I · Showcase. A GitSkins-style profile README: flat near-black cards, thin borders, cyan eyebrows in
mono caps, big bold numbers, outlined tool chips. Every number comes from skin.json except the flat
activity heatmap in the hero, which a live build (the daily workflow) draws from the contribution calendar.

Sizes are set for how GitHub shows the cards: a 1200-wide card is drawn at roughly 70% in the README
column, so body text is 17-20 units (about 12-14px on screen) and nothing is smaller than 13.5.
Every full-width card uses the same 48-unit padding and eyebrow baseline, so text lines up down the page.
Blocks: hero (name, roles, core stack, live heatmap), buttons, about, projects, career, toolkit,
certifications, footer."""
import re

from content import model
from core import PULSE_CSS, Svg, esc, fit, icon, line, pulse, rect, truncate, tw, wrap
from designs.minimal import glyph, odometer, tool, tuned

NAME = "showcase"
ASSET_DIR = "assets/cards"
W = 1200
P = 48                       # padding and left edge of every full-width card
EY = 64                      # eyebrow baseline on every full-width card
SANS, SANS_MD, SANS_SB, MONO = "inter", "inter_md", "inter_sb", "gmono_md"
C = {"card": "#0D1321", "card2": "#111A2B", "border": "#1C2537", "border2": "#27324A",
     "t1": "#F3F6FB", "t2": "#A3AEC6", "t3": "#6B7792", "cyan": "#22D3EE", "yellow": "#FACC15", "green": "#39D353"}
GH = ["#161B22", "#0E4429", "#006D32", "#26A641", "#39D353"]      # GitHub's own contribution greens
CAPS = 1.8
CSS = (PULSE_CSS +
       "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
       "@keyframes roll{from{transform:translateY(0)}}"
       "@keyframes grow{from{transform:scaleY(0)}}"
       "@keyframes rise{from{opacity:0;transform:translateY(12px)}}"
       "@keyframes pop{from{opacity:0;transform:scale(.7)}}"
       "@keyframes draw{from{stroke-dashoffset:var(--L)}}")
Q = chr(34)


def card(s, w, h, rx=18):
    s.css.append(CSS)
    s.add(rect(0, 0, w, h, rx, C["card"]))
    s.add(rect(0.5, 0.5, w - 1, h - 1, rx, "none", C["border"], 1))
    s.add(line(rx, 0.75, w - rx, 0.75, "#FFFFFF", 1, 0.06))


def eyebrow(s, x, y, text, col=None, anchor="start", size=16):
    s.add(s.t(MONO, text.upper(), x + (CAPS if anchor == "end" else 0), y, size, col or C["cyan"],
              tracking=CAPS, anchor=anchor))


def eyebrow_w(text, size=16):
    return tw(MONO, text.upper(), size, CAPS)


def brand(name):
    _, _, col = tool({"name": name})
    return tuned(col or C["cyan"], C["card"], 3.0)


def mark(name, x, y, size, col):
    kind, val, _ = tool({"name": name})
    return icon(val, x, y, size, col) if kind == "icon" and val else glyph(val, x, y, size, col, C["card"])


def popstyle(x, y, w, h, delay):
    return (f' style="transform-origin:{x + w / 2:.0f}px {y + h / 2:.0f}px;transform-box:view-box;'
            f'animation:pop .5s {delay:.2f}s cubic-bezier(.2,.9,.3,1.2) backwards"') if delay is not None else ""


CHIP_H, CHIP_ICON, CHIP_FS = 46, 22, 17


def chip_w(name):
    return 16 + CHIP_ICON + 10 + tw(SANS_MD, name, CHIP_FS) + 18


def chip(s, name, x, y, delay=None):
    """Outlined tool chip: brand-coloured mark and border, white label."""
    col, h, w = brand(name), CHIP_H, chip_w(name)
    s.add(f'<g{popstyle(x, y, w, h, delay)}>{rect(x, y, w, h, h / 2, col, extra=" fill-opacity=" + Q + ".08" + Q)}'
          f'{rect(x + 0.6, y + 0.6, w - 1.2, h - 1.2, h / 2, "none", col, 1.3, " stroke-opacity=" + Q + ".6" + Q)}'
          f'{mark(name, x + 16, y + (h - CHIP_ICON) / 2, CHIP_ICON, col)}'
          f'{s.t(SANS_MD, name, x + 16 + CHIP_ICON + 10, y + h / 2 + CHIP_FS * 0.36, CHIP_FS, C["t1"])}</g>')
    return w


# ------------------------------------------------------------------ hero

def name_block(s, name, x, y, size):
    """The name: each word rises in after the one before, then a soft cyan shine passes across it every
    few seconds. Without animation it is plain white text."""
    trk = -0.03 * size
    sp = tw(SANS_SB, " ", size, trk)
    xx, parts = x, []
    for k, word in enumerate(name.split()):
        parts.append(f'<g style="animation:rise .7s {0.1 + k * 0.14:.2f}s cubic-bezier(.2,.8,.2,1) backwards">'
                     f'{s.t(SANS_SB, word, xx, y, size, "url(#nm)", tracking=trk)}</g>')
        xx += tw(SANS_SB, word, size, trk) + sp
    end = xx
    band = 260
    s.defs.append(f'<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{band}" y2="0" '
                  f'gradientTransform="translate({-band - 60} 0)">'
                  f'<stop offset="0" stop-color="{C["t1"]}"/><stop offset=".42" stop-color="{C["t1"]}"/>'
                  f'<stop offset=".5" stop-color="#7DE8F7"/><stop offset=".58" stop-color="{C["t1"]}"/>'
                  f'<stop offset="1" stop-color="{C["t1"]}"/>'
                  f'<animateTransform attributeName="gradientTransform" type="translate" dur="8s" begin="1.4s" '
                  f'repeatCount="indefinite" keyTimes="0;.4;1" values="{-band - 60} 0;{end + 60:.0f} 0;{end + 60:.0f} 0" '
                  f'calcMode="spline" keySplines=".45 0 .25 1;0 0 1 1"/></linearGradient>')
    s.add("".join(parts))


def typing(s, roles, x, y, fs):
    """Typing roles; the resting state shows the first one in full."""
    s.add(s.t(MONO, ">", x, y, fs, C["cyan"]))
    px = x + tw(MONO, "> ", fs)
    T = 3.4
    cyc = T * len(roles)
    caret_t, caret_x = [0.0], [px + tw(MONO, roles[0], fs) + 4]
    for k, role in enumerate(roles):
        L = len(role)
        t0, t_typed, t_hold, t_del = k * T, k * T + 1.0, k * T + 2.5, k * T + 3.1
        pts = [(t0 + (t_typed - t0) * j / L, tw(MONO, role[:j], fs)) for j in range(0, L + 1)]
        pts.append((t_hold, pts[-1][1]))
        pts += [(t_hold + (t_del - t_hold) * (L - j) / L, tw(MONO, role[:j], fs)) for j in range(L - 1, -1, -1)]
        pairs = sorted({round(t / cyc, 4): v for t, v in pts}.items())
        if pairs[0][0] > 0:
            pairs.insert(0, (0.0, 0.0))
        base = tw(MONO, role, fs) if k == 0 else 0
        s.defs.append(f'<clipPath id="ty{k}"><rect x="{px}" y="{y - fs}" width="{base:.1f}" height="{fs + 10}">'
                      f'<animate attributeName="width" dur="{cyc}s" repeatCount="indefinite" calcMode="discrete" '
                      f'keyTimes="{";".join(str(a) for a, _ in pairs)}" values="{";".join(f"{v:.1f}" for _, v in pairs)}"/>'
                      f'</rect></clipPath>')
        s.add(f'<g clip-path="url(#ty{k})">{s.t(MONO, role, px, y, fs, C["t1"])}</g>')
        for a, v in pairs:
            if k * T / cyc - 1e-6 <= a < (k + 1) * T / cyc - 1e-6 and a > 0:
                caret_t.append(a)
                caret_x.append(px + v + 4)
    s.add(f'<rect x="{caret_x[0]:.1f}" y="{y - fs * 0.8:.1f}" width="2.8" height="{fs * 0.95:.1f}" fill="{C["cyan"]}" '
          f'style="animation:blink 1s steps(1) infinite"><animate attributeName="x" dur="{cyc}s" repeatCount="indefinite" '
          f'calcMode="discrete" keyTimes="{";".join(str(a) for a in caret_t)}" '
          f'values="{";".join(f"{v:.1f}" for v in caret_x)}"/></rect>')


def hero(m, live=False):
    """Name, typing roles, tagline and core stack; with live data the flat activity heatmap sits
    under them, where the 3D grid used to be."""
    core = m.c.get("core_stack") or []
    y_core = 282
    y_hm = 392                         # heatmap block header
    H = (y_hm + 50 + HM_ROWS * 20 - 4 + 40 + 44) if live else (y_core + CHIP_H + P)
    desc = m.tagline
    if live:
        desc += (f" Last 12 months: {m.total:,} contributions, {m.active} active days, "
                 f"longest streak {m.best} days.")
    s = Svg(W, H, f"{m.name}, {m.cls}", desc)
    card(s, W, H, 22)
    eyebrow(s, P, EY, f"{m.cls} · @{m.login}")
    loc = dict(m.attrs).get("BASE") or m.location or ""
    right = "open to work"
    eyebrow(s, W - P, EY, right, C["green"], anchor="end")
    rx = W - P - eyebrow_w(right) - 16
    s.add(pulse(rx, EY - 5.5, 4.5, C["green"], 2.6))
    if loc:
        eyebrow(s, rx - 18, EY, loc, C["t3"], anchor="end")
    name_block(s, m.name, P - 3, 150, fit(SANS_SB, m.name, 70, 820, -0.03))
    typing(s, m.c.get("roles") or [m.cls], P, 204, 27)
    s.add(s.t(SANS, truncate(SANS, m.tagline, 21, W - 2 * P), P, 248, 21, C["t2"]))

    if core:
        eyebrow(s, P, y_core + CHIP_H / 2 + 5, "core stack", C["t3"], size=14)
        x = P + eyebrow_w("core stack", 14) + 24
        for k, name in enumerate(core):
            x += chip(s, name, x, y_core, delay=0.3 + k * 0.06) + 12

    if live:
        s.add(line(P, y_hm - 40, W - P, y_hm - 40, C["border"]))
        eyebrow(s, P, y_hm, "activity · last 12 months", C["t3"], size=14)
        eyebrow(s, W - P, y_hm, f"{m.total:,} contributions", C["yellow"], anchor="end", size=15)
        _, gb = heatmap(s, m, P, y_hm + 50, W - P)
        bd = busiest_day(m)
        cap = (f"{m.active} active days  ·  longest streak {m.best} {'day' if m.best == 1 else 'days'}"
               + (f"  ·  most active on {bd}s" if bd else ""))
        s.add(s.t(SANS, cap, P, gb + 40, 17, C["t2"]))
        legend(s, W - P, gb + 40)
    return s.render()


def button(item, primary):
    H, fs, ic = 52, 17, 20
    col = {"linkedin": "#0A66C2", "notion": "#FFFFFF", "gmail": "#EA4335"}.get(item.get("icon", ""),
                                                                            C["cyan"] if item.get("glyph") else C["yellow"])
    col = tuned(col, C["card"], 3.0)
    w = 20 + ic + 11 + tw(SANS_SB, item["label"], fs) + 24
    s = Svg(round(w), H, item["label"])
    s.add(rect(0, 0, w, H, H / 2, C["card"]))
    s.add(rect(0.6, 0.6, w - 1.2, H - 1.2, H / 2 - 0.6, "none", C["cyan"] if primary else C["border2"], 1.4))
    if item.get("icon"):
        s.add(icon(item["icon"], 20, (H - ic) / 2, ic, col))
    elif item.get("glyph"):
        s.add(glyph(item["glyph"], 20, (H - ic) / 2, ic, col, C["card"]))
    else:
        s.add(rect(22, H / 2 - 10, 15, 20, 3, "none", col, 1.8))
    s.add(s.t(SANS_SB, item["label"], 20 + ic + 11, H / 2 + fs * 0.36, fs, C["t1"]))
    return s.render()


# ------------------------------------------------------------------ about

MARK = re.compile(r"(\*\*|==)")


def plain(md):
    return MARK.sub("", md)


def runs_of(md):
    """'plain **bold**, ==highlight== plain' -> [(word, style, glued_to_previous), ...], style 'n', 'b' or 'h'."""
    out, prev_ws, bold, hl = [], True, False, False
    for part in MARK.split(md):
        if part == "**":
            bold = not bold
            continue
        if part == "==":
            hl = not hl
            continue
        if not part:
            continue
        style = "h" if hl else ("b" if bold else "n")
        for j, w in enumerate(part.split()):
            glued = j == 0 and bool(out) and not (part[0].isspace() or prev_ws)
            out.append((w, style, glued))
        prev_ws = part[-1].isspace()
    return out


FONT_OF = {"n": SANS, "b": SANS_SB, "h": SANS_SB}
FILL_OF = {"n": "t2", "b": "t1", "h": "yellow"}


def rich(s, words, x, y, size, max_w, lh, delay):
    """Word-wrapped paragraph. Bold words are white and semibold; highlighted words are yellow on a
    soft marker that swipes in once and then gently breathes. Each line is a single <text> with
    tspans, so the browser does the spacing. Returns the next baseline."""
    sp = tw(SANS, " ", size)
    lines, cur, cw = [], [], 0.0
    for w, st, glued in words:
        ww = tw(FONT_OF[st], w, size)
        gap = 0 if (glued or not cur) else sp
        if cur and not glued and cw + gap + ww > max_w:
            lines.append(cur)
            cur, cw, gap = [], 0.0, 0
        cur.append((w, st, glued))
        cw += gap + ww
    if cur:
        lines.append(cur)
    for j, ln in enumerate(lines):
        spans, run, run_st = [], "", None
        for i, (w, st, glued) in enumerate(ln):
            piece = ("" if (i == 0 or glued) else " ") + w
            if run_st is None or st == run_st:
                run, run_st = run + piece, st
            else:
                spans.append((run, run_st))
                run, run_st = piece, st
        spans.append((run, run_st))
        by = y + j * lh
        d = delay + j * 0.08
        body, xx, marks = "", x, []
        for text, st in spans:
            key = FONT_OF[st]
            s.used.setdefault(key, set()).update(text)
            body += f'<tspan class="f-{key}" fill="{C[FILL_OF[st]]}">{esc(text)}</tspan>'
            w_ = tw(key, text, size)
            if st == "h":
                lead = len(text) - len(text.lstrip(" "))
                x0 = xx + tw(key, " ", size) * lead
                marks.append((x0, xx + w_))
            xx += w_
        for x0, x1 in marks:
            mx, mw = x0 - 4, x1 - x0 + 6
            s.add(f'<rect x="{mx:.1f}" y="{by - size * 0.86:.1f}" width="{mw:.1f}" height="{size * 1.2:.1f}" rx="7" '
                  f'fill="{C["yellow"]}" fill-opacity=".16" style="transform-box:fill-box;transform-origin:left center;'
                  f'animation:swipe .7s {d + 0.55:.2f}s cubic-bezier(.2,.8,.2,1) backwards,'
                  f'breathe 3.2s {d + 1.4:.2f}s ease-in-out infinite"/>')
            s.add(f'<rect x="{mx:.1f}" y="{by + size * 0.34 - 1:.1f}" width="{mw:.1f}" height="2" rx="1" '
                  f'fill="{C["yellow"]}" fill-opacity=".7" style="transform-box:fill-box;transform-origin:left center;'
                  f'animation:swipe .7s {d + 0.55:.2f}s cubic-bezier(.2,.8,.2,1) backwards"/>')
        s.add(f'<g style="animation:rise .6s {d:.2f}s ease-out backwards">'
              f'<text x="{x}" y="{by:.1f}" font-size="{size}" xml:space="preserve">{body}</text></g>')
    if any(st == "h" for ln in lines for _, st, _ in ln):
        s.css.append("@keyframes swipe{from{transform:scaleX(0)}}@keyframes breathe{50%{fill-opacity:.3}}")
    return y + len(lines) * lh


PILL_H, PILL_FS = 42, 16


def pill_w(text):
    return tw(SANS_MD, text, PILL_FS) + 40


def pill(s, text, x, y, delay=None, col=None):
    col, h, w = col or C["cyan"], PILL_H, pill_w(text)
    s.add(f'<g{popstyle(x, y, w, h, delay)}>{rect(x, y, w, h, h / 2, col, extra=" fill-opacity=" + Q + ".08" + Q)}'
          f'{rect(x + 0.6, y + 0.6, w - 1.2, h - 1.2, h / 2, "none", col, 1.3, " stroke-opacity=" + Q + ".5" + Q)}'
          f'<circle cx="{x + 17:.1f}" cy="{y + h / 2:.1f}" r="3" fill="{col}"/>'
          f'{s.t(SANS_MD, text, x + 28, y + h / 2 + PILL_FS * 0.36, PILL_FS, C["t1"])}</g>')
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
    size, lh, maxw = 20, 33, W - 2 * P
    probe = Svg(W, 10, "")
    y = EY + 52
    for p in paras:
        y = rich(probe, runs_of(p), P, y, size, maxw, lh, 0) + 16
    sep = y - 4
    # role pills wrap onto more rows if they need to
    lab = eyebrow_w("open to", 14) + 24
    rows, x, ry = [], P + lab, sep + 30
    for r in roles:
        w = pill_w(r)
        if x + w > W - P and x > P + lab:
            x, ry = P + lab, ry + PILL_H + 12
        rows.append((r, x, ry))
        x += w + 12
    H = (ry + PILL_H + P - 6) if roles else sep + 20
    text = " ".join(plain(p) for p in paras)
    s = Svg(W, H, "About", text + (" Open to " + ", ".join(roles) + " roles. Available now." if roles else ""))
    card(s, W, H)
    eyebrow(s, P, EY, "About")
    right = "available now"
    eyebrow(s, W - P, EY, right, C["green"], anchor="end")
    s.add(pulse(W - P - eyebrow_w(right) - 16, EY - 5.5, 4.5, C["green"], 2.6))
    y = EY + 52
    for i, p in enumerate(paras):
        y = rich(s, runs_of(p), P, y, size, maxw, lh, 0.15 + i * 0.2) + 16
    if roles:
        s.add(line(P, sep, W - P, sep, C["border"]))
        eyebrow(s, P, sep + 30 + PILL_H / 2 + 5, "open to", C["t3"], size=14)
        for k, (r, x, ry) in enumerate(rows):
            pill(s, r, x, ry, delay=0.5 + k * 0.06)
    return s.render()


# ------------------------------------------------------------------ toolkit

def toolkit(m):
    groups = m.inventory
    lab_w, x_end = 250, W - P
    row_h, layout, y, k = CHIP_H + 12, [], EY + 40, 0
    for g in groups:
        items = sorted(g["items"], key=lambda it: -it["lvl"])
        xx, gy, row = P + lab_w, y, []
        for it in items:
            wch = chip_w(it["name"])
            if xx + wch > x_end and xx > P + lab_w:
                xx, y = P + lab_w, y + row_h
            row.append((it["name"], xx, y, k))
            xx += wch + 12
            k += 1
        layout.append((g["group"], gy, row))
        y += row_h + 26
    H = y - 26 + P - 12
    s = Svg(W, H, "Toolkit: " + "; ".join(f'{g["group"]}: {", ".join(it["name"] for it in g["items"])}' for g in groups))
    card(s, W, H)
    eyebrow(s, P, EY, "Toolkit")
    eyebrow(s, W - P, EY, f"{sum(len(g['items']) for g in groups)} tools", C["t3"], anchor="end")
    for gi, (label, gy, row) in enumerate(layout):
        if gi:
            s.add(line(P, gy - 13, W - P, gy - 13, C["border"]))
        for j, ln in enumerate(wrap(MONO, label.upper(), 14, lab_w - 24, 2)):
            s.add(s.t(MONO, ln, P, gy + CHIP_H / 2 + 5 + j * 20, 14, C["t3"], tracking=CAPS))
        for name, x, y_, k in row:
            chip(s, name, x, y_, delay=0.1 + k * 0.03)
    return s.render()


# ------------------------------------------------------------------ projects

def missions_head(m):
    H = 100
    s = Svg(W, H, "Featured work")
    card(s, W, H, 18)
    eyebrow(s, P, 58, "Missions · featured work")
    shipped = sum(1 for mi in m.missions if mi["status"] == "cleared")
    eyebrow(s, W - P, 58, f"{len(m.missions)} projects · {shipped} shipped", C["t3"], anchor="end")
    return s.render()


TAG_H, TAG_FS = 28, 14


def tag(s, text, x, y):
    w = tw(SANS_MD, text, TAG_FS) + 24
    s.add(rect(x, y, w, TAG_H, TAG_H / 2, C["card2"], C["border2"], 1))
    s.add(s.t(SANS_MD, text, x + 12, y + TAG_H / 2 + TAG_FS * 0.36, TAG_FS, C["t2"]))
    return w


def mission(mi, i):
    """A project row: number, lead-tool tile, title, what it shows, the tools as tags, and the headline
    number (which rolls up as the row appears) with its category."""
    H = 156
    s = Svg(W, H, f'{mi["title"]}: {mi.get("summary", "")} Built with {", ".join(mi.get("stack") or [])}.')
    card(s, W, H, 16)
    d = 0.1 + 0.1 * i
    s.add(f'<g style="animation:rise .6s {d:.2f}s ease-out backwards">')
    s.add(s.t(MONO, f"{i:02d}", P, H / 2 + 6, 18, C["t3"]))
    lead = (mi.get("stack") or ["SQL"])[0]
    col = brand(lead)
    tx, ts = 96, 58
    s.add(rect(tx, (H - ts) / 2, ts, ts, 14, col, extra=' fill-opacity=".12"'))
    s.add(rect(tx + 0.6, (H - ts) / 2 + 0.6, ts - 1.2, ts - 1.2, 13.4, "none", col, 1.2, ' stroke-opacity=".5"'))
    s.add(mark(lead, tx + (ts - 28) / 2, (H - 28) / 2, 28, col))
    x = tx + ts + 26
    s.add(s.t(SANS_SB, truncate(SANS_SB, mi["title"], 24, 640, -0.3), x, 54, 24, C["t1"], tracking=-0.3))
    s.add(s.t(SANS, truncate(SANS, mi.get("metric_label") or mi.get("summary", ""), 18, 640), x, 86, 18, C["t2"]))
    tx_ = x
    for t in mi.get("stack") or []:
        w = tw(SANS_MD, t, TAG_FS) + 24
        if tx_ + w > x + 660:
            break
        tx_ += tag(s, t, tx_, 104) + 8
    s.add("</g>")
    met = mi.get("metric", "")
    rx = W - P
    ms = fit(SANS_SB, met, 36, 220, -0.02)
    mw = sum(tw(SANS_SB, ch, ms) - 0.6 for ch in met)
    odometer(s, SANS_SB, met, rx - mw, 76, ms, C["cyan"], delay=d + 0.25, ident=f"m{i}", tracking=-0.6)
    sub = mi.get("category", "")
    if mi["status"] == "in progress":
        s.add(pulse(rx - tw(SANS, sub, 15) - 13, 101, 4, C["yellow"], 2.4))
    s.add(f'<g style="animation:rise .6s {d:.2f}s ease-out backwards">{s.t(SANS, sub, rx, 106, 15, C["t3"], anchor="end")}</g>')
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
        s.add(s.t("gmono", lab, x0, gy + r * pitch + cell - 3, 14, C["t3"]))
    last_label = -9
    for wi, wk in enumerate(weeks):
        first = dt.date.fromisoformat(wk[0]["date"])
        if first.day <= 7 and wi - last_label >= 3 and (wi > 0 or first.day == 1):
            s.add(s.t("gmono", first.strftime("%b"), gx + wi * pitch, gy - 14, 14, C["t3"]))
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
              f'stroke="{C["cyan"]}" stroke-width="1.5" style="animation:glow 2.6s 2.2s ease-in-out infinite"/>')
    return gx, gy + HM_ROWS * pitch - gap


def legend(s, x1, y):
    sq = 14
    lx = x1
    s.add(s.t("gmono", "More", lx, y, 14, C["t3"], anchor="end"))
    lx -= tw("gmono", "More", 14) + 9
    for lvl in range(4, -1, -1):
        lx -= sq
        s.add(rect(lx, y - sq + 1.5, sq, sq, 3.5, GH[lvl]))
        lx -= 4
    s.add(s.t("gmono", "Less", lx - 5, y, 14, C["t3"], anchor="end"))


# ------------------------------------------------------------------ career

RIDE = 2.2          # seconds for the career line to draw and the dot to ride it


def career(m):
    stages = list(reversed(m.campaign))
    H = 380
    s = Svg(W, H, "Career: " + "; ".join(f'{st["when"]} {st["title"]}, {st["org"]}' for st in stages))
    card(s, W, H)
    eyebrow(s, P, EY, "Career")
    eyebrow(s, W - P, EY, "engineering to data", C["t3"], anchor="end")
    n = len(stages)
    colw = (W - 2 * P) / n
    y0 = 168
    x0, x1 = P + colw / 2, P + colw * (n - 0.5)
    L = x1 - x0
    s.add(line(x0, y0, x1, y0, C["border2"], 2.2))
    s.add(f'<line x1="{x0:.0f}" y1="{y0}" x2="{x1:.0f}" y2="{y0}" stroke="{C["cyan"]}" stroke-width="2.2" '
          f'stroke-opacity=".7" stroke-dasharray="{L:.0f}" style="--L:{L:.0f};animation:draw {RIDE}s .2s linear backwards"/>')
    s.css.append(f"@keyframes ride{{0%{{opacity:1;transform:translateX(0)}}88%{{opacity:1}}"
                 f"100%{{opacity:0;transform:translateX({L:.0f}px)}}}}")
    s.add(f'<g opacity="0" style="animation:ride {RIDE}s .2s linear">'
          f'<circle cx="{x0:.0f}" cy="{y0}" r="11" fill="{C["cyan"]}" fill-opacity=".22"/>'
          f'<circle cx="{x0:.0f}" cy="{y0}" r="5" fill="#CFFAFE"/></g>')
    for k, st in enumerate(stages):
        cx = P + colw * (k + 0.5)
        d = max(0.1, 0.2 + RIDE * k / max(1, n - 1) - 0.12)    # each stop appears as the dot reaches it
        live = st["status"] == "in progress"
        col = C["yellow"] if live else C["cyan"]
        s.add(f'<g style="animation:rise .6s {d:.2f}s ease-out backwards">')
        s.add(s.t(MONO, st["when"].upper(), cx, y0 - 30, 15, col, tracking=1.2, anchor="middle"))
        s.add(f'<circle cx="{cx:.0f}" cy="{y0}" r="8.5" fill="{C["card"]}" stroke="{col}" stroke-width="2.6"/>')
        if live:
            s.add(f'<circle cx="{cx:.0f}" cy="{y0}" r="8.5" fill="none" stroke="{col}" stroke-width="2" '
                  f'style="transform-origin:{cx:.0f}px {y0}px;transform-box:view-box;animation:gb-pulse 2.4s ease-out infinite"/>')
        tl = wrap(SANS_SB, st["title"], 18, colw - 14, 3)
        for j, ln in enumerate(tl):
            s.add(s.t(SANS_SB, ln, cx, y0 + 50 + j * 24, 18, C["t1"], anchor="middle"))
        for j, ln in enumerate(wrap(SANS, st["org"], 16, colw - 16, 2)):
            s.add(s.t(SANS, ln, cx, y0 + 58 + 24 * len(tl) + j * 21, 16, C["t2"], anchor="middle"))
        s.add("</g>")
    return s.render()


# ------------------------------------------------------------------ certifications + footer

ISSUER = {"google": "#4285F4", "datacamp": "#03EF62", "databricks": "#FF3621"}


def cert(a, i, n):
    CW, H = 400, 196
    left = 0 if i == 1 else (8 if i == n else 4)
    w, pad = 392, 30
    col = tuned(next((v for k, v in ISSUER.items() if k in a["issuer"].lower()), C["cyan"]), C["card"], 3.0)
    s = Svg(CW, H + 12, f'{a["title"]}, {a["issuer"]}, {a["date"]}')
    s.add(f'<g transform="translate({left} 0)">')
    card(s, w, H, 18)
    s.add(f'<circle cx="{pad + 6}" cy="44" r="6" fill="{col}"/>')
    eyebrow(s, pad + 22, 49, f'certified · {a["date"]}', C["t3"], size=13.5)
    for j, ln in enumerate(wrap(SANS_SB, a["title"], 21, w - 2 * pad, 2)):
        s.add(s.t(SANS_SB, ln, pad, 92 + j * 27, 21, C["t1"], tracking=-0.3))
    s.add(s.t(SANS, a["issuer"], pad, H - 30, 16, C["t2"]))
    eyebrow(s, w - pad, H - 30, "verify", C["cyan"], anchor="end", size=14)
    s.add("</g>")
    return s.render()


def footer(m):
    H = 160
    s = Svg(W, H, "Thanks for visiting")
    card(s, W, H, 18)
    eyebrow(s, W / 2, 56, "thanks for visiting", anchor="middle")
    end = W / 2 + eyebrow_w("thanks for visiting") / 2 + 6
    s.add(rect(end, 43, 9, 16, 1, C["cyan"], extra=' style="animation:blink 1.1s steps(1) infinite"'))
    s.add(s.t(SANS, m.c.get("footer", ""), W / 2, 96, 19, C["t2"], anchor="middle"))
    eyebrow(s, W / 2, 132, f"updated {m.updated:%b} {m.updated.day}, {m.updated.year}", C["t3"], anchor="middle", size=13.5)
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
    h = 'height="44"'
    buttons = ['<p align="center">', "  " + "&nbsp;\n  ".join(
        f'<a href="{esc(it["url"])}">{img(f"btn-{i}", it["label"], h)}</a>' for i, it in enumerate(m.contact)), "</p>", ""]
    md += buttons
    about_alt = " ".join(plain(p) for p in about_paragraphs(c))
    md += [img("about", about_alt), "", img("missions", "Featured work"), ""]
    md += [f'<a href="{esc(mi["url"])}">{img(f"mission-{i}", mi["title"])}</a>' for i, mi in enumerate(m.missions, 1)]
    md += ["", img("career", "Career"), "", img("toolkit", "Toolkit"), ""]
    if m.achievements:
        wattr = f'width="{100 / len(m.achievements):.3f}%"'
        md.append("<p>" + "".join(f'<a href="{esc(a["url"])}">{img(f"cert-{i}", a["title"], wattr)}</a>'
                                  for i, a in enumerate(m.achievements, 1)) + "</p>")
        md.append("")
    md += [img("footer", "Thanks for visiting"), ""]
    md += buttons            # contact again at the end, so nobody has to scroll back up
    return {k: {"": v} for k, v in cards.items()}, "\n".join(md)
