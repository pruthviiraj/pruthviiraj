"""G · Blueprint. The portfolio as an engineering drawing: sheet frame and title block, a plotted
contribution profile, a parts list, a revision history, inspection stamps and a bill of materials.
Dark = blueprint, light = whiteprint. Barlow Condensed + Space Mono + Geist."""
import math

from content import LEVEL_NAME, assemble, model
from core import Svg, arrow, avatar, fmt_k, icon, initials, line, rect, truncate, tw, wrap

NAME = "blueprint"
ASSET_DIR = "assets/cards"
THEMES = {
    "dark":  {"paper": "#0B3A66", "minor": "#14497B", "major": "#1D5A92", "ink": "#E3F0FF", "dim": "#93B9DF",
              "mark": "#FFD166", "fill": "#0E4475", "stamp": "#FFD166"},
    "light": {"paper": "#F7FAFD", "minor": "#E6EEF7", "major": "#D3E0EE", "ink": "#123E6B", "dim": "#5C7C9E",
              "mark": "#C0392B", "fill": "#EDF3FA", "stamp": "#C0392B"},
}
GRADE = {3: "A", 2: "B", 1: "C"}
STATUS = {"cleared": "RELEASED", "in progress": "IN WORK", "planned": "PLANNED", "ongoing": "ONGOING"}


def up(s_):
    return str(s_).upper()


def sheet(s, t, W, H, zones=True, ident="g"):
    s.defs.append(f'<pattern id="mi-{ident}" width="12" height="12" patternUnits="userSpaceOnUse">'
                  f'<path d="M12 0H0V12" fill="none" stroke="{t["minor"]}" stroke-width="0.8"/></pattern>'
                  f'<pattern id="ma-{ident}" width="60" height="60" patternUnits="userSpaceOnUse">'
                  f'<path d="M60 0H0V60" fill="none" stroke="{t["major"]}" stroke-width="1"/></pattern>')
    s.add(rect(0, 0, W, H, 6, t["paper"]))
    s.add(f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" fill="url(#mi-{ident})"/>'
          f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" fill="url(#ma-{ident})"/>')
    s.add(rect(8, 8, W - 16, H - 16, 0, "none", t["ink"], 1))
    s.add(rect(14, 14, W - 28, H - 28, 0, "none", t["ink"], 2))
    if zones:
        n = 8
        for k in range(1, n):
            xx = 14 + (W - 28) * k / n
            s.add(line(xx, 8, xx, 14, t["ink"]), line(xx, H - 14, xx, H - 8, t["ink"]))
        for k in range(n):
            xx = 14 + (W - 28) * (k + 0.5) / n
            s.add(s.t("smono", str(k + 1), xx, 13, 7, t["dim"], anchor="middle"))
        rows = max(1, int((H - 28) // 120))
        for k in range(rows):
            yy = 14 + (H - 28) * (k + 0.5) / rows
            s.add(s.t("smono", "ABCDEFGH"[k], 11, yy + 3, 7, t["dim"], anchor="middle"))


def dim_h(s, t, x0, x1, y, label):
    """Horizontal dimension line with arrowheads and a centred label."""
    s.add(line(x0, y, x1, y, t["mark"], 1))
    for xx, d in ((x0, 1), (x1, -1)):
        s.add(f'<path d="M{xx} {y}l{8 * d} -3.5v7Z" fill="{t["mark"]}"/>')
        s.add(line(xx, y - 10, xx, y + 4, t["mark"], 0.8))
    w = tw("smono", label, 12) + 12
    s.add(rect((x0 + x1) / 2 - w / 2, y - 9, w, 18, 0, t["paper"]))
    s.add(s.t("smono", label, (x0 + x1) / 2, y + 4.5, 12, t["mark"], anchor="middle"))


def title(s, t, x, y, text, size=26):
    s.add(s.t("cond_sb", up(text), x, y, size, t["ink"], tracking=1.6))


def cells(s, t, x, y, widths, h, texts, size=13, key=None, fill=None):
    """One row of a drawing table. texts: [(label, value)] or [value]."""
    xx = x
    for w, tx in zip(widths, texts):
        s.add(rect(xx, y, w, h, 0, fill or "none", t["ink"], 1))
        if isinstance(tx, tuple):
            s.add(s.t("smono", up(tx[0]), xx + 8, y + 15, 8.5, t["dim"]))
            s.add(s.t("cond_sb", up(truncate("cond_sb", tx[1], size + 2, w - 16, 0.6)), xx + 8, y + h - 10, size + 2,
                      t["ink"], tracking=0.6))
        elif tx:
            s.add(s.t("cond_sb", up(truncate("cond_sb", tx, size, w - 16, 1)), xx + 8, y + h / 2 + size * 0.36, size,
                      key or t["ink"], tracking=1))
        xx += w


# ------------------------------------------------------------------ cards

def hero(m, t, rev):
    W, H = 1200, 560
    s = Svg(W, H, f"{m.name}, {m.cls}", m.tagline)
    sheet(s, t, W, H, ident="h")
    x0 = 52
    s.add(s.t("smono", f"DWG · PORTFOLIO · @{up(m.login)}", x0, 62, 12, t["dim"], tracking=1.5))
    size = 92
    while tw("cond_sb", up(m.name), size, 2) > 640 and size > 48:
        size -= 2
    s.add(s.t("cond_sb", up(m.name), x0 - 3, 148, size, t["ink"], tracking=2))
    s.add(line(x0, 166, x0 + tw("cond_sb", up(m.name), size, 2), 166, t["ink"], 2))
    s.add(s.t("smono", up(m.cls), x0, 196, 14, t["mark"], tracking=1.5))
    y = 236
    for ln in wrap("geist", m.tagline, 19, 610, 3):
        s.add(s.t("geist", ln, x0, y, 19, t["ink"]))
        y += 28

    # portrait with centre lines and a diameter callout
    cx, cy, r = 880, 220, 120
    s.add(line(cx - r - 36, cy, cx + r + 36, cy, t["dim"], 0.9, extra=' stroke-dasharray="16 4 2 4"'))
    s.add(line(cx, cy - r - 36, cx, cy + r + 36, t["dim"], 0.9, extra=' stroke-dasharray="16 4 2 4"'))
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{r + 6}" fill="{t["fill"]}" stroke="{t["ink"]}" stroke-width="2"/>')
    img = avatar(s, m.d, cx, cy, r, "pt", mono=True)
    if img:
        s.add(f'<g opacity="0.92">{img}</g>')
    else:
        s.add(s.t("cond_sb", initials(m.name), cx, cy + 22, 64, t["ink"], anchor="middle"))
    dim_h(s, t, cx - r - 6, cx + r + 6, cy + r + 34, "Ø 240")
    lx, ly = cx + r * 0.72, cy - r * 0.72
    s.add(line(lx, ly, lx + 70, ly - 46, t["mark"], 1), line(lx + 70, ly - 46, lx + 120, ly - 46, t["mark"], 1))
    s.add(f'<circle cx="{lx + 136}" cy="{ly - 46}" r="14" fill="{t["paper"]}" stroke="{t["mark"]}" stroke-width="1.4"/>')
    s.add(s.t("smono", "1", lx + 136, ly - 41.5, 13, t["mark"], anchor="middle"))

    # title block
    bx, by, bw = 600, 400, W - 600 - 28
    cw_ = [bw * 0.25] * 4
    attrs = dict(m.attrs)
    cells(s, t, bx, by, cw_, 42, [("Drawn by", " ".join(p[0] + "." for p in m.name.split()[:-1]) + " " + m.name.split()[-1]),
                                  ("Dwg no.", f"PRP-{m.updated.year}"), ("Rev", f"{rev:02d}"), ("Scale", "1 : 1")], 12)
    cells(s, t, bx, by + 42, [bw * 0.5, bw * 0.5], 42, [("Experience", attrs.get("XP", "—")),
                                                       ("Education", attrs.get("EDU", "—"))], 12)
    cells(s, t, bx, by + 84, [bw * 0.5, bw * 0.25, bw * 0.25], 42,
          [("Location", attrs.get("BASE", m.location or "—")), ("Status", m.status or "—"),
           ("Date", m.updated.strftime("%d %b %Y"))], 12)
    s.add(s.t("smono", "NOTES:", x0, 446, 11, t["dim"], tracking=1))
    s.add(s.t("smono", "1. PORTRAIT, SEE CALLOUT.", x0, 468, 11, t["dim"]))
    s.add(s.t("smono", "2. ALL FIGURES REFRESHED DAILY FROM THE GITHUB API.", x0, 488, 11, t["dim"]))
    s.add(s.t("smono", "3. DO NOT SCALE. ASK FOR DETAILS.", x0, 508, 11, t["dim"]))
    return s.render()


def activity(m, t):
    W, H = 1200, 440
    s = Svg(W, H, f"{m.total:,} contributions in the last year")
    sheet(s, t, W, H, ident="a")
    title(s, t, 52, 60, "Fig. 1 — Contribution profile, last 12 months", 22)
    gx0, gx1, top, base = 92, 820, 96, 360
    wk = m.weekly
    mx = max(wk) or 1
    ymax = max(5, int(math.ceil(mx / 5.0)) * 5)
    for k in range(0, ymax + 1, max(1, ymax // 5)):
        gy = base - (base - top) * k / ymax
        s.add(line(gx0 - 6, gy, gx0, gy, t["ink"], 1))
        s.add(s.t("smono", str(k), gx0 - 10, gy + 4, 10.5, t["dim"], anchor="end"))
    s.add(line(gx0, top - 10, gx0, base, t["ink"], 1.6), line(gx0, base, gx1 + 10, base, t["ink"], 1.6))
    pts = [(gx0 + (gx1 - gx0) * i / (len(wk) - 1), base - (base - top) * v / ymax) for i, v in enumerate(wk)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    plen = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    s.add(f'<path d="{d}" fill="none" stroke="{t["ink"]}" stroke-width="2" stroke-linejoin="round" class="draw" '
          f'style="stroke-dasharray:{plen:.0f};stroke-dashoffset:{plen:.0f}"/>')
    for x, y in pts[::4]:
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{t["paper"]}" stroke="{t["ink"]}" stroke-width="1.2"/>')
    avg = sum(wk) / len(wk)
    ay = base - (base - top) * avg / ymax
    s.add(line(gx0, ay, gx1, ay, t["mark"], 1, extra=' stroke-dasharray="10 4 2 4"'))
    lab = f"AVG {avg:.1f}/WK"
    s.add(s.t("smono", lab, gx1, 60, 11, t["mark"], anchor="end"))
    lx = gx1 - tw("smono", lab, 11) - 10
    s.add(line(lx - 34, 56, lx, 56, t["mark"], 1, extra=' stroke-dasharray="10 4 2 4"'))
    pi = wk.index(mx)
    px_, py_ = pts[pi]
    tx = min(px_ + 40, gx1 - 150)
    s.add(line(px_, py_, tx, top - 4, t["mark"], 1), line(tx, top - 4, tx + 140, top - 4, t["mark"], 1))
    week0 = m.weeks[pi][0]["date"]
    import datetime as _dt
    s.add(s.t("smono", f"PEAK · WK OF {_dt.date.fromisoformat(week0).strftime('%d %b').upper()} · {mx}", tx + 2,
              top - 10, 10.5, t["mark"]))
    prev = None
    for i, w_ in enumerate(m.weeks):
        mo = int(w_[0]["date"][5:7])
        if mo != prev and prev is not None and i < len(wk) - 2:
            s.add(line(pts[i][0], base, pts[i][0], base + 6, t["ink"], 1))
            s.add(s.t("smono", _dt.date(2000, mo, 1).strftime("%b").upper(), pts[i][0], base + 22, 10.5, t["dim"],
                      anchor="middle"))
        prev = mo
    # spec table
    sx, sw = 860, W - 860 - 28
    title(s, t, sx, 60, "Specification", 18)
    rows = [("Contributions", f"{m.total:,}"), ("Current streak", f"{m.streak} D"), ("Best streak", f"{m.best} D"),
            ("Active days", str(m.active)), ("Busiest month", m.peak_month or "—"), ("Public repos", str(m.repos))]
    for k, (lab, val) in enumerate(rows):
        yy = 80 + k * 46
        s.add(rect(sx, yy, sw, 46, 0, "none", t["ink"], 1))
        s.add(line(sx + sw * 0.58, yy, sx + sw * 0.58, yy + 46, t["ink"], 1))
        s.add(s.t("cond_sb", up(lab), sx + 10, yy + 29, 15, t["ink"], tracking=1))
        s.add(s.t("smono", up(val), sx + sw - 10, yy + 29, 15, t["mark"], anchor="end"))
    return s.render()


WIDTHS = [64, 300, 470, 220, 0]    # last column fills


def parts_head(m, t):
    W, H = 1200, 132
    s = Svg(W, H, "Parts list")
    sheet(s, t, W, H, zones=False, ident="ph")
    title(s, t, 40, 56, "Parts list — selected projects", 22)
    ws = WIDTHS[:-1] + [W - 80 - sum(WIDTHS[:-1])]
    cells(s, t, 40, 76, ws, 36, ["Item", "Part", "Description", "Material", "Status"], 12, key=t["dim"], fill=t["fill"])
    return s.render()


def part(mi, i, t):
    W = 1200
    desc = wrap("geist", mi.get("summary", ""), 14, WIDTHS[2] - 24, 3)
    H = max(96, 28 + 20 * len(desc) + 22)
    s = Svg(W, H, f'{mi["title"]}. {mi.get("summary", "")}')
    sheet(s, t, W, H, zones=False, ident=f"p{i}")
    ws = WIDTHS[:-1] + [W - 80 - sum(WIDTHS[:-1])]
    x, y, h = 40, 14, H - 28
    xx = x
    for w in ws:
        s.add(rect(xx, y, w, h, 0, "none", t["ink"], 1))
        xx += w
    s.add(f'<circle cx="{x + 32}" cy="{y + h / 2}" r="15" fill="{t["paper"]}" stroke="{t["mark"]}" stroke-width="1.4"/>')
    s.add(s.t("smono", str(i), x + 32, y + h / 2 + 4.5, 13, t["mark"], anchor="middle"))
    px = x + ws[0] + 12
    for j, ln in enumerate(wrap("cond_sb", up(mi["title"]), 17, ws[1] - 24, 2)):
        s.add(s.t("cond_sb", ln, px, y + 26 + j * 21, 17, t["ink"], tracking=0.8))
    link = mi.get("link_label") or ("Repo" if "github.com" in mi["url"] else "Link")
    meta = up(link) + (f" · {mi['stars']} STARS" if mi.get("stars") else "")
    s.add(s.t("smono", meta, px, y + h - 12, 10.5, t["dim"]))
    s.add(arrow(px + tw("smono", meta, 10.5) + 12, y + h - 16, 8, t["dim"], 1.3))
    dx = px + ws[1]
    for j, ln in enumerate(desc):
        s.add(s.t("geist", ln, dx, y + 24 + j * 20, 14, t["ink"]))
    mx = dx + ws[2]
    for j, ln in enumerate(wrap("smono", " / ".join(up(v) for v in mi.get("stack", [])), 11, ws[3] - 24, 3)):
        s.add(s.t("smono", ln, mx, y + 24 + j * 18, 11, t["ink"]))
    st = STATUS.get(mi["status"], "RELEASED")
    sx = mx + ws[3]
    col = t["mark"] if mi["status"] != "cleared" else t["ink"]
    s.add(rect(sx, y + h / 2 - 14, tw("cond_sb", st, 14, 1.2) + 20, 28, 0, "none", col, 1.4))
    s.add(s.t("cond_sb", st, sx + 10, y + h / 2 + 5, 14, col, tracking=1.2))
    return s.render()


def revisions(m, t):
    W = 1200
    stages = m.campaign
    rh = 64
    H = 92 + 34 + rh * len(stages) + 30
    s = Svg(W, H, "Revision history: " + "; ".join(f'{st["when"]} {st["title"]}, {st["org"]}' for st in stages))
    sheet(s, t, W, H, ident="r")
    title(s, t, 40, 56, "Revision history — career", 22)
    ws = [70, 160, 640, 0]
    ws[-1] = W - 80 - sum(ws[:-1])
    cells(s, t, 40, 76, ws, 34, ["Rev", "Date", "Description", "Status"], 12, key=t["dim"], fill=t["fill"])
    n = len(stages)
    for r, st in enumerate(stages):
        yy = 110 + rh * r
        xx = 40
        for w in ws:
            s.add(rect(xx, yy, w, rh, 0, "none", t["ink"], 1))
            xx += w
        s.add(s.t("smono", f"{n - r:02d}", 40 + ws[0] / 2, yy + 38, 15, t["mark"], anchor="middle"))
        s.add(s.t("smono", up(st["when"]), 40 + ws[0] + 10, yy + 38, 12, t["ink"]))
        dx = 40 + ws[0] + ws[1] + 12
        head = up(st["title"]) + " — " + up(st["org"])
        s.add(s.t("cond_sb", truncate("cond_sb", head, 16, ws[2] - 24, 0.8), dx, yy + 26, 16, t["ink"], tracking=0.8))
        s.add(s.t("geist", truncate("geist", st.get("note", ""), 13, ws[2] - 24), dx, yy + 48, 13, t["dim"]))
        stx = 40 + sum(ws[:3]) + 12
        col = t["mark"] if st["status"] != "cleared" else t["ink"]
        s.add(s.t("cond_sb", STATUS.get(st["status"], "RELEASED"), stx, yy + 38, 15, col, tracking=1.2))
    return s.render()


def stamps_head(m, t):
    W, H = 1200, 90
    s = Svg(W, H, "Certifications")
    sheet(s, t, W, H, zones=False, ident="sh")
    title(s, t, 40, 56, "Inspection — certifications", 22)
    nxt = f"NEXT: {up(m.next_cert)}" if m.next_cert else ""
    s.add(s.t("smono", f"{len(m.achievements)} APPROVED" + (f" · {nxt}" if nxt else ""), W - 40, 55, 12, t["mark"],
              anchor="end", tracking=1))
    return s.render()


def stamp(a, i, n, t):
    CW, H = 400, 210
    left = 0 if i == 1 else (8 if i == n else 4)
    w = 392
    s = Svg(CW, H, f'{a["title"]}, {a["issuer"]}, {a["date"]}')
    s.add(f'<g transform="translate({left} 0)">')
    sheet(s, t, w, H - 12, zones=False, ident=f"s{i}")
    cx, cy, r = 92, 98, 58
    rot = [-8, 6, -4][(i - 1) % 3]
    ring = f"CERTIFIED · {up(a['issuer'])} · "
    s.defs.append(f'<path id="ring{i}" d="M{cx - r + 12},{cy} a{r - 12},{r - 12} 0 1,1 {2 * (r - 12)},0 '
                  f'a{r - 12},{r - 12} 0 1,1 {-2 * (r - 12)},0"/>')
    circ = 2 * math.pi * (r - 12)
    s.add(f'<g transform="rotate({rot} {cx} {cy})" opacity="0.9">'
          f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["stamp"]}" stroke-width="3"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{r - 24}" fill="none" stroke="{t["stamp"]}" stroke-width="1.4"/>'
          + f'<text class="f-cond_sb" font-size="11" fill="{t["stamp"]}" letter-spacing="1.4">'
          f'<textPath href="#ring{i}" textLength="{circ - 4:.0f}" lengthAdjust="spacing">{ring * 2}</textPath></text>'
          + s.t("cond_sb", "OK", cx, cy + 9, 26, t["stamp"], anchor="middle", tracking=2) + "</g>")
    s.used.setdefault("cond_sb", set()).update(ring + "OK")
    tx = 176
    lines = wrap("cond_sb", up(a["title"]), 18, w - tx - 24, 3)
    yy = 72 - (len(lines) - 1) * 10
    for ln in lines:
        s.add(s.t("cond_sb", ln, tx, yy, 18, t["ink"], tracking=0.8))
        yy += 22
    s.add(s.t("smono", up(a["date"]), tx, yy + 14, 11.5, t["mark"], tracking=1))
    s.add(s.t("smono", "VERIFY", tx, H - 40, 11, t["dim"], tracking=1))
    s.add(arrow(tx + tw("smono", "VERIFY", 11, 1) + 12, H - 44, 8, t["dim"], 1.3))
    s.add("</g>")
    return s.render()


def notes(m, t):
    W = 1200
    qs = m.quests
    H = 96 + 38 * len(qs) + 24
    s = Svg(W, H, "Notes: " + "; ".join(q["title"] for q in qs))
    sheet(s, t, W, H, zones=False, ident="n")
    title(s, t, 40, 56, "Notes — work in progress", 22)
    for k, q in enumerate(qs):
        yy = 96 + 38 * k
        st = q.get("status", "").lower()
        box = rect(40, yy - 13, 16, 16, 0, t["mark"] if st == "in progress" else "none",
                   t["mark"] if st != "planned" else t["ink"], 1.4)
        s.add(box)
        s.add(s.t("smono", f"{k + 1}.", 70, yy, 13, t["dim"]))
        s.add(s.t("cond_sb", up(q["title"]), 100, yy, 17, t["ink"], tracking=0.8))
        s.add(s.t("smono", up(q.get("stack", "")), 640, yy, 11.5, t["dim"]))
        s.add(s.t("cond_sb", STATUS.get(st, up(st)), W - 40, yy, 15, t["mark"] if st == "in progress" else t["ink"],
                  anchor="end", tracking=1.2))
    return s.render()


def bom(m, t):
    W = 1200
    groups = [g for g in m.inventory if any(it["lvl"] for it in g["items"])]
    extra = [g for g in m.inventory if not any(it["lvl"] for it in g["items"])]
    n = max(1, len(groups))
    col_w = (W - 80) / n
    rows = max((len(g["items"]) for g in groups), default=0)
    rh = 30
    H = 92 + 34 + rows * rh + (86 if extra else 0) + 34
    s = Svg(W, H, "Bill of materials")
    sheet(s, t, W, H, ident="b")
    title(s, t, 40, 56, "Bill of materials — skills", 22)
    s.add(s.t("smono", "GRADE A = ADVANCED · B = INTERMEDIATE · C = LEARNING", W - 40, 55, 11, t["dim"], anchor="end"))
    for gi, g in enumerate(groups):
        x = 40 + gi * col_w
        cells(s, t, x, 76, [col_w - 60, 60], 34, [up(g["group"]), "Grade"], 12, key=t["dim"], fill=t["fill"])
        for j, it in enumerate(sorted(g["items"], key=lambda it: -it["lvl"])):
            yy = 110 + j * rh
            s.add(rect(x, yy, col_w - 60, rh, 0, "none", t["ink"], 0.8), rect(x + col_w - 60, yy, 60, rh, 0, "none", t["ink"], 0.8))
            s.add(s.t("geist", truncate("geist", it["name"], 14, col_w - 80), x + 10, yy + 20, 14, t["ink"]))
            col = t["mark"] if it["lvl"] == 3 else t["ink"]
            s.add(s.t("smono", GRADE[it["lvl"]], x + col_w - 30, yy + 21, 14, col, anchor="middle"))
    y = 110 + rows * rh + 28
    for g in extra:
        s.add(s.t("cond_sb", up(g["group"]) + " (STOCK ITEMS):", 40, y + 4, 15, t["ink"], tracking=1))
        txt = " · ".join(up(it["name"]) for it in g["items"])
        for j, ln in enumerate(wrap("smono", txt, 11.5, W - 80, 2)):
            s.add(s.t("smono", ln, 40, y + 28 + j * 18, 11.5, t["dim"]))
        y += 70
    return s.render()


def button(item, primary, t):
    H, fs = 52, 17
    label = up(item["label"])
    w = 20 + 18 + 12 + tw("cond_sb", label, fs, 1.4) + 24
    s = Svg(round(w), H, item["label"])
    s.add(rect(1, 1, w - 2, H - 2, 0, t["mark"] if primary else t["paper"], t["ink"] if not primary else t["mark"], 1.5))
    fg = t["paper"] if primary else t["ink"]
    for xx, yy, dx, dy in ((4, 4, 1, 1), (w - 4, 4, -1, 1), (4, H - 4, 1, -1), (w - 4, H - 4, -1, -1)):
        s.add(f'<path d="M{xx} {yy + 8 * dy}V{yy}H{xx + 8 * dx}" fill="none" stroke="{fg}" stroke-width="1.2"/>')
    if item.get("icon"):
        s.add(icon(item["icon"], 20, (H - 18) / 2, 18, fg))
    else:
        s.add(rect(22, H / 2 - 9, 13, 17, 0, "none", fg, 1.6))
    s.add(s.t("cond_sb", label, 50, H / 2 + 6, fs, fg, tracking=1.4))
    return s.render()


def footer(m, t):
    W, H = 1200, 84
    s = Svg(W, H, "Footer")
    sheet(s, t, W, H, zones=False, ident="f")
    s.add(s.t("cond_sb", "END OF DRAWING · " + up(m.c.get("footer", "")), 40, 50, 16, t["ink"], tracking=1.4))
    s.add(s.t("smono", f"REFRESHED {m.updated.strftime('%d %b %Y').upper()}", W - 40, 49, 11.5, t["dim"], anchor="end"))
    return s.render()


def build(d, c):
    m = model(d, c)
    rev = max(1, len(m.campaign))
    assets = {}
    for th, t in THEMES.items():
        cards = {"hero": hero(m, t, rev), "activity": activity(m, t), "missions": parts_head(m, t),
                 "campaign": revisions(m, t), "achievements": stamps_head(m, t), "quests": notes(m, t),
                 "inventory": bom(m, t), "footer": footer(m, t)}
        for i, mi in enumerate(m.missions, 1):
            cards[f"mission-{i}"] = part(mi, i, t)
        for i, a in enumerate(m.achievements, 1):
            cards[f"badge-{i}"] = stamp(a, i, len(m.achievements), t)
        for i, it in enumerate(m.contact):
            cards[f"btn-{i}"] = button(it, i == 0, t)
        for k, v in cards.items():
            assets.setdefault(k, {})[th] = v
    return assets, assemble(m, assets, NAME, ASSET_DIR, themed=True, btn_height=38)
