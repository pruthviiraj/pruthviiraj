"""E · SQL Console. The portfolio as a psql session: each section is a query and its result set.
Single dark theme (a terminal), Geist Mono throughout."""
from content import LEVEL_NAME, assemble, model
from core import Svg, avatar, fmt_k, icon, initials, line, rect, truncate, tw, wrap

NAME = "console"
ASSET_DIR = "assets/cards"
C = {"bg": "#0B0F14", "win": "#0E131A", "bar": "#151B24", "line": "#222A36", "line2": "#2E3846",
     "text": "#D6DEEB", "dim": "#8592A6", "faint": "#56627A", "kw": "#C792EA", "fn": "#82AAFF",
     "str": "#C3E88D", "num": "#F78C6C", "ok": "#7FDBCA", "warn": "#FFCB6B", "err": "#FF5370"}
FS, LH = 15, 26                      # body font size and line height
STATUS = {"cleared": ("shipped", C["ok"]), "in progress": ("in_progress", C["warn"]),
          "planned": ("planned", C["fn"]), "ongoing": ("ongoing", C["ok"])}
CSS = ("@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
       ".cur{animation:blink 1.05s steps(1) infinite}")


def cw(size=FS):
    return tw("gmono", "M", size)


def window(s, W, H, title):
    s.css.append(CSS)
    s.add(rect(0.5, 0.5, W - 1, H - 1, 14, C["win"], C["line"]))
    s.add(f'<path d="M14 0.5H{W - 14}a13.5 13.5 0 0 1 13.5 13.5V40H0.5V14A13.5 13.5 0 0 1 14 0.5Z" fill="{C["bar"]}"/>')
    s.add(line(0.5, 40, W - 0.5, 40, C["line"]))
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        s.add(f'<circle cx="{24 + k * 20}" cy="20" r="6" fill="{col}"/>')
    s.add(s.t("gmono", title, W / 2, 25, 13, C["dim"], anchor="middle"))


def tokens(s, x, y, parts, size=FS):
    """Draw [(text, colour), ...] on one line; returns end x."""
    for txt, col in parts:
        s.add(s.t("gmono", txt, x, y, size, col))
        x += tw("gmono", txt, size)
    return x


def sql_parts(q):
    """Very small SQL highlighter."""
    kws = {"SELECT", "FROM", "WHERE", "ORDER", "BY", "DESC", "ASC", "AND", "LIMIT", "INTERVAL", "NOW", "ON", "CASE"}
    parts, buf = [], ""
    for tok in __import__("re").split(r"(\s+|,|;|\(|\)|'[^']*')", q):
        if not tok:
            continue
        if tok.upper() in kws:
            col = C["kw"]
        elif tok.startswith("'"):
            col = C["str"]
        elif tok.replace(".", "").isdigit():
            col = C["num"]
        elif tok.startswith("\\"):
            col = C["fn"]
        else:
            col = C["text"]
        parts.append((tok, col))
    return parts


def prompt(s, x, y, q, ident, delay=0.0, dur=1.4):
    """`portfolio=# <query>` that types itself out once."""
    head = "portfolio=# "
    w = tw("gmono", head + q, FS) + 12
    steps = 24
    hold = round(steps * delay / dur) if dur else 0
    vals = ["0"] * hold + [str(round(w * k / steps)) for k in range(steps + 1)]
    s.defs.append(f'<clipPath id="type-{ident}"><rect x="{x + tw("gmono", head, FS)}" y="{y - FS}" width="{w:.0f}" '
                  f'height="{FS + 8}"><animate attributeName="width" begin="0s" dur="{delay + dur}s" fill="freeze" '
                  f'calcMode="discrete" values="{";".join(vals)}"/></rect></clipPath>')
    s.add(s.t("gmono", head, x, y, FS, C["ok"]))
    s.add(f'<g clip-path="url(#type-{ident})">')
    tokens(s, x + tw("gmono", head, FS), y, sql_parts(q))
    s.add("</g>")


def table(s, x, y, cols, rows, colors=None, size=14, pad=12, max_w=None):
    """psql-style boxed table. cols: names; rows: lists of str. Returns (bottom y, width)."""
    ch = cw(size)
    widths = [max(len(cname), *(len(r[i]) for r in rows)) for i, cname in enumerate(cols)]
    if max_w:
        while sum(w * ch + 2 * pad for w in widths) > max_w and max(widths) > 8:
            widths[widths.index(max(widths))] -= 1
    xs = [x]
    for w in widths:
        xs.append(xs[-1] + w * ch + 2 * pad)
    rh = size + 16
    total_w = xs[-1] - x
    s.add(rect(x, y, total_w, rh * (len(rows) + 1), 4, "none", C["line2"]))
    s.add(rect(x, y, total_w, rh, 0, C["bar"]))
    s.add(line(x, y + rh, x + total_w, y + rh, C["line2"]))
    for k in range(1, len(cols)):
        s.add(line(xs[k], y, xs[k], y + rh * (len(rows) + 1), C["line"]))
    for i, cname in enumerate(cols):
        s.add(s.t("gmono", cname, xs[i] + pad, y + rh - 10, size, C["dim"]))
    for r, row in enumerate(rows):
        yy = y + rh * (r + 2) - 10
        if r:
            s.add(line(x, y + rh * (r + 1), x + total_w, y + rh * (r + 1), C["line"], 1, 0.6))
        for i, val in enumerate(row):
            col = (colors[r][i] if colors and colors[r] and colors[r][i] else C["text"])
            s.add(s.t("gmono", truncate("gmono", val, size, widths[i] * ch), xs[i] + pad, yy, size, col))
    return y + rh * (len(rows) + 1), total_w


# ------------------------------------------------------------------ cards

def hero(m):
    W, H = 1200, 470
    s = Svg(W, H, f"{m.name}, {m.cls}", m.tagline)
    window(s, W, H, f"psql · {m.login}@portfolio")
    x0 = 40
    s.add(s.t("gmono", f"-- {m.cls.lower()}", x0, 82, FS, C["faint"]))
    ns = 60
    while tw("gmono_md", m.name, ns, -1) > 780 and ns > 30:
        ns -= 1
    s.add(s.t("gmono_md", m.name, x0 - 2, 152, ns, C["text"], tracking=-1))
    s.add(rect(x0 + tw("gmono_md", m.name, ns, -1) + 10, 152 - ns * 0.72, ns * 0.5, ns * 0.78, 1, C["ok"],
               extra=' class="cur"'))
    y = 196
    for ln in wrap("gmono", m.tagline, FS, 760, 3):
        s.add(s.t("gmono", f"-- {ln}", x0, y, FS, C["dim"]))
        y += LH
    y += 18
    prompt(s, x0, y, "SELECT experience, education, based_in, status FROM me;", "h")
    vals = [a[1] for a in m.attrs[:3]]
    cols = ["experience", "education", "based_in"][: len(vals)] + ["status"]
    row = vals + [(m.status or "—").lower().replace(" ", "_")]
    bottom, _ = table(s, x0, y + 20, cols, [row], [[None] * len(vals) + [C["ok"]]], max_w=820)
    s.add(s.t("gmono", "(1 row)", x0, bottom + 26, 13, C["faint"]))

    # image preview pane
    px, py, pw = 900, 64, 260
    s.add(rect(px, py, pw, pw + 40, 10, C["bg"], C["line2"]))
    s.add(s.t("gmono", "\\i me.jpg", px + 14, py + 26, 13, C["fn"]))
    img = avatar(s, m.d, px + pw / 2, py + 40 + (pw - 20) / 2, 8, "me", shape="rect", w=pw - 20, h=pw - 20)
    if img:
        s.add(img)
    else:
        s.add(s.t("gmono_md", initials(m.name), px + pw / 2, py + 40 + pw / 2, 56, C["fn"], anchor="middle"))
    s.add(s.t("gmono", f"@{m.login}", px + pw / 2, py + pw + 66, 13, C["faint"], anchor="middle"))
    return s.render()


def activity(m):
    W = 1200
    weeks = m.weekly
    H = 520
    s = Svg(W, H, f"{m.total:,} contributions in the last year")
    window(s, W, H, "github_activity.sql")
    x0 = 40
    prompt(s, x0, 82, "SELECT week, contributions FROM github.calendar WHERE day > now() - interval '1 year';", "a")
    # block-character style column chart
    cx0, cx1, base, top = x0 + 8, W - 48, 290, 116
    pitch = (cx1 - cx0) / len(weeks)
    mx = max(weeks) or 1
    seg = 6
    for i, v in enumerate(weeks):
        hgt = (base - top) * v / mx
        nseg = int(round(hgt / seg))
        xx = cx0 + i * pitch
        for k in range(nseg):
            frac = (k + 1) / max(nseg, 1)
            col = C["num"] if v == mx else C["fn"]
            s.add(rect(xx, base - (k + 1) * seg + 1, pitch - 4, seg - 2, 0.8, col,
                       extra=f' fill-opacity="{0.35 + 0.65 * frac:.2f}"'))
        if v == 0:
            s.add(rect(xx, base - 2, pitch - 4, 2, 0, C["line2"]))
    s.add(line(cx0, base + 4, cx1, base + 4, C["line2"]))
    prev = None
    import datetime as _dt
    for i, wk in enumerate(m.weeks):
        mo = int(wk[0]["date"][5:7])
        if mo != prev and prev is not None and i < len(weeks) - 2:
            s.add(s.t("gmono", _dt.date(2000, mo, 1).strftime("%b").lower(), cx0 + i * pitch, base + 24, 12, C["faint"]))
        prev = mo
    peak_i = weeks.index(mx)
    s.add(s.t("gmono", f"max {mx}", min(cx0 + peak_i * pitch, cx1 - 60), top - 8, 12, C["num"]))

    y = 360
    prompt(s, x0, y, "SELECT * FROM github.stats;", "b", delay=1.6, dur=0.8)
    cols = ["contributions", "current_streak", "best_streak", "active_days", "public_repos"]
    row = [f"{m.total:,}", f"{m.streak} days", f"{m.best} days", str(m.active), str(m.repos)]
    bottom, _ = table(s, x0, y + 20, cols, [row], [[C["num"]] * 5])
    s.add(s.t("gmono", f"(1 row)   -- refreshed daily from the GitHub API · {m.updated.strftime('%d %b %Y').lower()}",
              x0, bottom + 26, 13, C["faint"]))
    return s.render()


def missions_head(m):
    W, H = 1200, 150
    s = Svg(W, H, "Projects")
    window(s, W, H, "projects.sql")
    tokens(s, 40, 82, [("portfolio=# ", C["ok"]), ("\\x on", C["fn"])])
    s.add(s.t("gmono", "Expanded display is on.", 40, 82 + LH, FS, C["dim"]))
    prompt(s, 40, 82 + 2 * LH, "SELECT title, impact, stack, status, link FROM projects ORDER BY rank;", "m", delay=0.4)
    return s.render()


def record(mi, i):
    W = 1200
    summary = wrap("gmono", mi.get("summary", ""), FS, 960, 3)
    n_lines = 1 + 1 + len(summary) + 1 + 1
    H = 30 + n_lines * LH + 6
    s = Svg(W, H, f'{mi["title"]}. {mi.get("summary", "")}')
    s.add(rect(0.5, 0.5, W - 1, H - 1, 12, C["win"], C["line"]))
    label, col = STATUS.get(mi["status"], STATUS["cleared"])
    y = 34
    head = f"-[ RECORD {i} ]"
    tokens(s, 40, y, [(head, C["faint"])])
    hx = 40 + tw("gmono", head, FS) + 8
    s.add(line(hx, y - 5, W - 40 - tw("gmono", label, FS) - 20, y - 5, C["line2"], 1, extra=' stroke-dasharray="6 4"'))
    s.add(s.t("gmono", label, W - 40, y, FS, col, anchor="end"))
    kx, vx = 40, 40 + cw() * 8
    rows = [("title", [(mi["title"], C["fn"])])]
    for j, ln in enumerate(summary):
        rows.append(("impact" if j == 0 else "", [(ln, C["text"])]))
    rows.append(("stack", [("{" + ",".join(mi.get("stack", [])) + "}", C["str"])]))
    link = mi["url"].replace("https://", "").replace("www.", "")
    tail = [(truncate("gmono", link, FS, 820), C["dim"])]
    if mi.get("stars"):
        tail.append((f"   stars: {mi['stars']}", C["warn"]))
    rows.append(("link", tail))
    for k, (key, parts) in enumerate(rows):
        yy = y + LH * (k + 1)
        s.add(s.t("gmono", key, kx, yy, FS, C["dim"]))
        s.add(s.t("gmono", "|", vx - cw() * 1.5, yy, FS, C["faint"]))
        tokens(s, vx, yy, parts)
    s.add(s.t("gmono_md", "open >", W - 40, y + LH * len(rows), 14, C["ok"], anchor="end"))
    return s.render()


def campaign(m):
    W = 1200
    stages = m.campaign
    rh = 58
    H = 140 + 34 + rh * len(stages) + 50
    s = Svg(W, H, "Career: " + "; ".join(f'{st["when"]} {st["title"]}, {st["org"]}' for st in stages))
    window(s, W, H, "career.sql")
    prompt(s, 40, 82, "SELECT period, role, org, status FROM career ORDER BY started DESC;", "c")
    x0, y0 = 40, 106
    cols = [("period", 150), ("role", 380), ("org", 410), ("status", 172)]
    xs = [x0]
    for _, w in cols:
        xs.append(xs[-1] + w)
    tw_ = xs[-1] - x0
    s.add(rect(x0, y0, tw_, 34 + rh * len(stages), 4, "none", C["line2"]))
    s.add(rect(x0, y0, tw_, 34, 0, C["bar"]))
    for i, (cname, _) in enumerate(cols):
        s.add(s.t("gmono", cname, xs[i] + 12, y0 + 22, 14, C["dim"]))
        if i:
            s.add(line(xs[i], y0, xs[i], y0 + 34 + rh * len(stages), C["line"]))
    for r, st in enumerate(stages):
        yy = y0 + 34 + rh * r
        s.add(line(x0, yy, x0 + tw_, yy, C["line"]))
        label, col = STATUS.get(st["status"], STATUS["cleared"])
        s.add(s.t("gmono", st["when"].lower(), xs[0] + 12, yy + 24, 14, C["num"]))
        s.add(s.t("gmono", truncate("gmono", st["title"], 14, cols[1][1] - 24), xs[1] + 12, yy + 24, 14, C["fn"]))
        s.add(s.t("gmono", truncate("gmono", st["org"], 14, cols[2][1] - 24), xs[2] + 12, yy + 24, 14, C["text"]))
        s.add(s.t("gmono", label, xs[3] + 12, yy + 24, 14, col))
        s.add(s.t("gmono", truncate("gmono", "-- " + st.get("note", ""), 12.5, tw_ - 160), xs[1] + 12, yy + 45, 12.5,
                  C["faint"]))
    s.add(s.t("gmono", f"({len(stages)} rows)", x0, y0 + 34 + rh * len(stages) + 28, 13, C["faint"]))
    return s.render()


def achievements_head(m):
    W, H = 1200, 124
    s = Svg(W, H, "Certifications")
    window(s, W, H, "certifications.sql")
    prompt(s, 40, 82, "SELECT cert, issuer, issued FROM certifications ORDER BY issued;", "z")
    nxt = f"   -- next: {m.next_cert}" if m.next_cert else ""
    s.add(s.t("gmono", f"({len(m.achievements)} rows){nxt}", 40, 82 + LH, 13, C["faint"]))
    return s.render()


def badge(a, i, n):
    CW, H = 400, 178
    left = 0 if i == 1 else (8 if i == n else 4)
    w = 392
    s = Svg(CW, H, f'{a["title"]}, {a["issuer"]}, {a["date"]}')
    s.add(f'<g transform="translate({left} 0)">')
    s.add(rect(0.5, 0.5, w - 1, H - 13, 12, C["win"], C["line"]))
    s.add(s.t("gmono", f"-[ CERT {i} ]", 22, 32, 13.5, C["faint"]))
    s.add(line(22 + tw("gmono", f"-[ CERT {i} ]", 13.5) + 8, 27, w - 22, 27, C["line2"], 1, extra=' stroke-dasharray="6 4"'))
    lines = wrap("gmono", a["title"], 13.5, w - 110, 2)
    y = 58
    for j, ln in enumerate(lines):
        s.add(s.t("gmono", "cert" if j == 0 else "", 22, y, 13.5, C["dim"]))
        s.add(s.t("gmono", ln, 86, y, 13.5, C["fn"]))
        y += 22
    for key, val, col in (("issuer", a["issuer"], C["text"]), ("issued", a["date"], C["num"])):
        s.add(s.t("gmono", key, 22, y, 13.5, C["dim"]))
        s.add(s.t("gmono", val, 86, y, 13.5, col))
        y += 22
    s.add(s.t("gmono_md", "verify >", w - 22, H - 30, 13, C["ok"], anchor="end"))
    s.add("</g>")
    return s.render()


def quests(m):
    W = 1200
    qs = m.quests
    H = 150 + 34 * (len(qs) + 1) + 30
    s = Svg(W, H, "Roadmap: " + "; ".join(q["title"] for q in qs))
    window(s, W, H, "roadmap.sql")
    prompt(s, 40, 82, "SELECT task, stack, status FROM roadmap WHERE status <> 'done';", "q")
    rows = [[q["title"], q.get("stack", ""), STATUS.get(q.get("status", "").lower(), ("—", C["dim"]))[0]] for q in qs]
    colors = [[C["fn"], C["text"], STATUS.get(q.get("status", "").lower(), ("", C["dim"]))[1]] for q in qs]
    bottom, _ = table(s, 40, 106, ["task", "stack", "status"], rows, colors)
    s.add(s.t("gmono", f"({len(qs)} rows)", 40, bottom + 26, 13, C["faint"]))
    return s.render()


def inventory(m):
    W = 1200
    groups = [g for g in m.inventory if any(it["lvl"] for it in g["items"])]
    extra = [g for g in m.inventory if not any(it["lvl"] for it in g["items"])]
    n = max(1, len(groups))
    col_w = (W - 80) / n
    rows = max((len(g["items"]) for g in groups), default=0)
    H = 140 + 36 + rows * 28 + (70 if extra else 0) + 34
    s = Svg(W, H, "Skills")
    window(s, W, H, "skills.sql")
    prompt(s, 40, 82, "SELECT skill, level FROM skills ORDER BY category, level DESC;", "s")
    y0 = 124
    for gi, g in enumerate(groups):
        x = 40 + gi * col_w
        s.add(s.t("gmono", f"-- {g['group'].lower()}", x, y0, 14, C["faint"]))
        for j, it in enumerate(sorted(g["items"], key=lambda it: -it["lvl"])):
            yy = y0 + 32 + j * 28
            s.add(s.t("gmono", truncate("gmono", it["name"], 14, col_w - 150), x, yy, 14, C["text"]))
            bx = x + col_w - 128
            for k in range(3):
                on = k < it["lvl"]
                s.add(rect(bx + k * 16, yy - 11, 12, 12, 2, C["ok"] if on else "none", C["ok"] if on else C["line2"], 1.2))
            s.add(s.t("gmono", LEVEL_NAME[it["lvl"]][:3].lower(), bx + 56, yy, 12, C["dim"]))
    y = y0 + 32 + rows * 28 + 10
    for g in extra:
        s.add(s.t("gmono", f"-- {g['group'].lower()}", 40, y, 14, C["faint"]))
        names = ", ".join(it["name"] for it in g["items"])
        s.add(s.t("gmono", truncate("gmono", "{" + names + "}", 14, W - 80), 40, y + 26, 14, C["str"]))
        y += 70
    return s.render()


def button(item, primary):
    H, fs = 54, 16
    label = item["label"].lower()
    w = 20 + 18 + 10 + tw("gmono_md", "\\c " + label, fs) + 22
    s = Svg(round(w), H, item["label"])
    if primary:
        s.add(rect(1, 1, w - 2, H - 2, 10, C["ok"]))
        fg = "#0B0F14"
    else:
        s.add(rect(1, 1, w - 2, H - 2, 10, C["win"], C["line2"], 1.5))
        fg = C["text"]
    if item.get("icon"):
        s.add(icon(item["icon"], 20, (H - 18) / 2, 18, fg if primary else C["fn"]))
    else:
        s.add(rect(22, H / 2 - 8, 14, 16, 2, "none", fg if primary else C["fn"], 1.6))
    s.add(s.t("gmono_md", "\\c ", 48, H / 2 + 5.5, fs, fg if primary else C["faint"]))
    s.add(s.t("gmono_md", label, 48 + tw("gmono_md", "\\c ", fs), H / 2 + 5.5, fs, fg))
    return s.render()


def footer(m):
    W, H = 1200, 170
    s = Svg(W, H, "Footer")
    window(s, W, H, "psql")
    tokens(s, 40, 84, [("portfolio=# ", C["ok"]), ("\\q", C["fn"])])
    end = tokens(s, 40, 84 + LH, [("-- ", C["faint"]), (m.c.get("footer", "thanks for reading").lower(), C["dim"])])
    s.add(rect(end + 8, 84 + LH - FS * 0.8, cw() * 0.9, FS, 1, C["ok"], extra=' class="cur"'))
    s.add(s.t("gmono", "connection to server closed.", 40, 84 + 2 * LH + 6, 13, C["faint"]))
    return s.render()


def build(d, c):
    m = model(d, c)
    cards = {"hero": hero(m), "activity": activity(m), "missions": missions_head(m), "campaign": campaign(m),
             "achievements": achievements_head(m), "quests": quests(m), "inventory": inventory(m), "footer": footer(m)}
    for i, mi in enumerate(m.missions, 1):
        cards[f"mission-{i}"] = record(mi, i)
    for i, a in enumerate(m.achievements, 1):
        cards[f"badge-{i}"] = badge(a, i, len(m.achievements))
    for i, it in enumerate(m.contact):
        cards[f"btn-{i}"] = button(it, i == 0)
    return {k: {"": v} for k, v in cards.items()}, assemble(m, cards, NAME, ASSET_DIR, themed=False, btn_height=40)
