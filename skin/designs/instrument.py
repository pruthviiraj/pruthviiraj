"""C · Instrument. The README as hardware: bone panels, a graphite LED screen in Doto, keycaps.
Brass is the LED colour and the one lit key."""
import datetime as _dt
import math

from core import (PULSE_CSS, Svg, arrow, avatar, cap, derive, display_name, esc, fit, fmt_k, icon, initials,
                  line, pic, pulse, rect, star, tagline, truncate, tw, wrap, about_md, header_comment)

NAME = "instrument"
THEMES = {
    "light": {"hi": "#F6F4EF", "lo": "#E3DED4", "edge": "#CBC4B7", "ink": "#0D0E10", "ink2": "#4B4944",
              "muted": "#86827A", "screen": "#0D0E10", "led": "#EBCF88", "led_dim": "#8A7849",
              "off": "#1D1E22", "brass": "#C9A961", "accent": "#7D6326", "hole": "#0D0E10", "hole_a": 0.5,
              "key_hi": "#FBFAF7", "key_lo": "#E7E2D8", "key_sh": "#C2BBAD", "sheen": 0.8},
    "dark":  {"hi": "#1E1F23", "lo": "#131417", "edge": "#2C2D33", "ink": "#EDEAE3", "ink2": "#B4B0A8",
              "muted": "#7D7A73", "screen": "#060607", "led": "#EBCF88", "led_dim": "#7A6B45",
              "off": "#18191C", "brass": "#C9A961", "accent": "#C9A961", "hole": "#000000", "hole_a": 0.7,
              "key_hi": "#26272C", "key_lo": "#1A1B1F", "key_sh": "#09090A", "sheen": 0.07},
}
LBL = 2.0   # engraved label tracking


def defs(s, t):
    s.css.append(PULSE_CSS + "@keyframes gb-tick{to{transform:translateX(var(--d))}}"
                 "@keyframes gb-scan{0%{transform:translateX(0)}65%,100%{transform:translateX(1300px)}}"
                 "@keyframes gb-blink{0%,55%{opacity:1}56%,100%{opacity:.15}}")
    s.defs += [
        f'<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["hi"]}"/>'
        f'<stop offset="1" stop-color="{t["lo"]}"/></linearGradient>',
        f'<linearGradient id="key" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["key_hi"]}"/>'
        f'<stop offset="1" stop-color="{t["key_lo"]}"/></linearGradient>',
        '<linearGradient id="brasskey" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D9BE7B"/>'
        '<stop offset="1" stop-color="#B99853"/></linearGradient>',
        '<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" '
        'stop-opacity="0.07"/><stop offset="0.5" stop-color="#fff" stop-opacity="0"/></linearGradient>',
        '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
        '<rect width="4" height="1" fill="#fff" fill-opacity="0.035"/></pattern>',
        '<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="5" '
        'result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
        '<filter id="glow-s" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4" '
        'result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    ]


def panel(s, t, x, y, w, h, rx):
    s.add(rect(x + 0.5, y + 0.5, w - 1, h - 1, rx, "url(#panel)", t["edge"]))
    s.add(line(x + rx, y + 1.5, x + w - rx, y + 1.5, "#FFFFFF", 1, t["sheen"]))


def screen(s, t, x, y, w, h, rx, ident):
    s.defs.append(f'<clipPath id="{ident}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>')
    s.add(rect(x - 3, y - 3, w + 6, h + 6, rx + 3, t["edge"]))
    s.add(rect(x, y, w, h, rx, t["screen"]))
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#scan)"/>')
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#glass)"/>')


def key(s, t, x, y, w, h, brass=False):
    s.add(rect(x, y + 5, w, h, 16, t["key_sh"]))
    s.add(rect(x + 0.5, y + 0.5, w - 1, h - 1, 16, "url(#brasskey)" if brass else "url(#key)",
               "#A88B4C" if brass else t["edge"]))
    s.add(line(x + 14, y + 2, x + w - 14, y + 2, "#FFFFFF", 1, 0.5 if brass else t["sheen"]))


def hero(d, c, x, t):
    W, H = 1200, 540
    name = display_name(d, c)
    s = Svg(W, H, name, tagline(d, c))
    defs(s, t)
    panel(s, t, 0, 0, W, H, 40)

    sx, sy, sw, sh = 44, 44, 748, 300
    screen(s, t, sx, sy, sw, sh, 22, "scr")
    s.add(pulse(sx + 32, sy + 34, 4, t["led"]))
    s.add(s.t("gmono_md", f'LIVE · @{d["login"]}'.upper(), sx + 46, sy + 39, 12, t["led_dim"], tracking=LBL))
    s.add(s.t("gmono_md", f'SINCE {x["since"]}', sx + sw - 28 + LBL, sy + 39, 12, t["led_dim"],
              tracking=LBL, anchor="end"))
    ns = fit("doto", name.upper(), 124, sw - 64, 0.02)
    s.add(f'<g filter="url(#glow)">' + s.t("doto", name.upper(), sx + 30, sy + sh / 2 + cap("doto", ns) / 2 + 6,
                                          ns, t["led"], tracking=0.02 * ns) + "</g>")
    tick = (tagline(d, c) or c.get("role", "")).upper() + "     ·     "
    tws = tw("doto", tick, 26, 1)
    reps = math.ceil((sw + tws) / tws) + 1
    s.add(f'<g clip-path="url(#scr)"><g style="--d:-{tws:.1f}px;animation:gb-tick {tws / 38:.1f}s linear infinite">'
          + s.t("doto", tick * reps, sx + 30, sy + sh - 30, 26, t["led_dim"], tracking=1) + "</g></g>")
    s.add(line(sx + 24, sy + sh - 66, sx + sw - 24, sy + sh - 66, t["led_dim"], 1, 0.35,
               ' stroke-dasharray="1 5"'))

    # readouts under the screen
    cols = [("ROLE", c.get("role") or "—"), ("FOCUS", c.get("focus") or "—"),
            ("BASED IN", d.get("location") or "—")]
    cw = sw / 3
    for i, (lab, val) in enumerate(cols):
        cx0 = sx + i * cw
        if i:
            s.add(line(cx0 - 10, 388, cx0 - 10, 440, t["edge"]))
        s.add(s.t("gmono_md", lab, cx0, 398, 11.5, t["muted"], tracking=LBL))
        s.add(s.t("geist_md", truncate("geist_md", val, 20, cw - 30), cx0, 430, 20, t["ink"]))
    s.add(s.t("gmono", f'SERIAL @{d["login"]} · MFD {x["since"]}'.upper(), sx, 500, 11, t["muted"], tracking=LBL))

    # knob with the avatar
    kx, ky = 996, 200
    for i in range(48):
        a = -math.pi / 2 + i * 2 * math.pi / 48
        r0 = 150 if i % 6 else 144
        s.add(line(kx + r0 * math.cos(a), ky + r0 * math.sin(a), kx + 160 * math.cos(a), ky + 160 * math.sin(a),
                   t["ink2"], 1.2 if i % 6 else 2, 0.35 if i % 6 else 0.8))
    s.defs.append(f'<radialGradient id="knob" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="{t["key_hi"]}"/>'
                  f'<stop offset="1" stop-color="{t["lo"]}"/></radialGradient>')
    s.add(f'<circle cx="{kx}" cy="{ky + 7}" r="134" fill="{t["key_sh"]}" opacity="0.7"/>')
    s.add(f'<circle cx="{kx}" cy="{ky}" r="134" fill="url(#knob)" stroke="{t["edge"]}"/>')
    s.add(f'<circle cx="{kx}" cy="{ky}" r="108" fill="{t["screen"]}"/>')
    img = avatar(s, d, kx, ky, 104, "av", mono=c.get("avatar_style") == "mono")
    if img:
        s.add(img)
    else:
        s.add(f'<g filter="url(#glow-s)">' + s.t("doto", initials(name), kx, ky + cap("doto", 70) / 2, 70,
                                                  t["led"], anchor="middle") + "</g>")
    s.add(f'<circle cx="{kx}" cy="{ky - 121}" r="5" fill="{t["brass"]}"/>')

    # status lamp and speaker grille
    if c.get("status"):
        s.add(f'<g filter="url(#glow-s)">{pulse(860, 393, 5, t["brass"])}</g>')
        s.add(s.t("gmono_md", c["status"].upper(), 876, 398, 12, t["ink2"], tracking=LBL))
    holes = []
    for r_ in range(4):
        for k in range(22):
            holes.append(f'<circle cx="{858 + k * 13:.1f}" cy="{430 + r_ * 13}" r="2.7"/>')
    s.add(f'<g fill="{t["hole"]}" fill-opacity="{t["hole_a"]}">{"".join(holes)}</g>')
    return s.render()


def activity(d, c, x, t):
    W = 1200
    weeks = d["calendar"]
    langs = d.get("languages") or []
    lang_h = 56 + 34 * len(langs)
    H = 332 + 128 + 44 + lang_h + 44
    s = Svg(W, H, f'{d["total"]:,} contributions in the last year',
            f'{x["streak"]}-day streak; {d["stars"]:,} stars; {d["followers"]:,} followers')
    defs(s, t)
    panel(s, t, 0, 0, W, H, 40)

    sx, sy, sw, sh = 44, 44, W - 88, 256
    screen(s, t, sx, sy, sw, sh, 20, "mx")
    s.add(s.t("gmono_md", "CONTRIBUTIONS · LAST 12 MONTHS", sx + 28, sy + 38, 12, t["led_dim"], tracking=LBL))
    s.add(f'<g filter="url(#glow-s)">' + s.t("gmono_md", f'{d["total"]:,} TOTAL', sx + sw - 28 + LBL, sy + 38, 12,
                                              t["led"], tracking=LBL, anchor="end") + "</g>")
    pitch = (sw - 56) / len(weeks)
    r = pitch * 0.34
    gx0, gy0 = sx + 28 + pitch / 2, sy + 70 + pitch / 2
    alpha = [1, 0.28, 0.5, 0.75, 1]
    groups = {k: [] for k in range(5)}
    for wi, wk in enumerate(weeks):
        for dd in wk:
            groups[x["level"](dd["count"])].append(
                f'<circle cx="{gx0 + wi * pitch:.1f}" cy="{gy0 + dd["weekday"] * pitch:.1f}" r="{r:.1f}"/>')
    for k in range(5):
        s.defs.append(f'<g id="L{k}">{"".join(groups[k])}</g>')
    s.add(f'<use href="#L0" fill="{t["off"]}"/>')
    s.add(f'<use href="#L1" fill="{t["led"]}" fill-opacity="{alpha[1]}"/>')
    s.add(f'<use href="#L2" fill="{t["led"]}" fill-opacity="{alpha[2]}"/>')
    s.add(f'<g filter="url(#glow-s)"><use href="#L3" fill="{t["led"]}" fill-opacity="{alpha[3]}"/>'
          f'<use href="#L4" fill="{t["led"]}"/></g>')
    s.defs.append('<mask id="lit">' + "".join(f'<use href="#L{k}" fill="#fff"/>' for k in range(1, 5)) + '</mask>')
    s.defs.append('<linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" '
                  'stop-opacity="0"/></linearGradient>')
    s.add(f'<g mask="url(#lit)"><rect x="{sx - 180}" y="{sy}" width="120" height="{sh}" fill="url(#sw)" '
          f'style="animation:gb-scan 6s .8s ease-in-out infinite"/></g>')
    last = weeks[-1][-1]
    s.add(f'<circle cx="{gx0 + (len(weeks) - 1) * pitch:.1f}" cy="{gy0 + last["weekday"] * pitch:.1f}" '
          f'r="{r + 3:.1f}" fill="none" stroke="{t["led"]}" stroke-width="1.5" '
          f'style="animation:gb-blink 1.4s steps(1) infinite"/>')
    my = gy0 + 6 * pitch + 32
    prev = None
    for wi, wk in enumerate(weeks):
        m = int(wk[0]["date"][5:7])
        if m != prev and prev is not None and wi < len(weeks) - 2:
            s.add(s.t("gmono", _dt.date(2000, m, 1).strftime("%b").upper(), gx0 + wi * pitch - r, my, 11,
                      t["led_dim"], tracking=1.2))
        prev = m

    # readout modules
    ry, rw, gap = sy + sh + 32, (sw - 3 * 16) / 4, 16
    mods = [("CONTRIBUTIONS", f'{d["total"]:,}', f'{x["active"]} DAYS'),
            ("STREAK", str(x["streak"]), f'BEST {x["best"]}'),
            ("STARS", fmt_k(d["stars"]), f'{d["public_repos"]} REPOS'),
            ("FOLLOWERS", fmt_k(d["followers"]), f'SINCE {x["since"]}')]
    for i, (lab, val, sub) in enumerate(mods):
        mx = sx + i * (rw + gap)
        screen(s, t, mx, ry, rw, 92, 14, f"m{i}")
        vs = fit("doto", val, 54, rw - 120)
        s.add(f'<g filter="url(#glow-s)">' + s.t("doto", val, mx + 20, ry + 46 + cap("doto", vs) / 2, vs,
                                                  t["led"]) + "</g>")
        s.add(s.t("gmono_md", sub, mx + rw - 18 + 1.2, ry + 30, 10.5, t["led_dim"], tracking=1.2, anchor="end"))
        s.add(s.t("gmono_md", lab, mx + 4, ry + 92 + 30, 11.5, t["muted"], tracking=LBL))

    # language meters
    ly = ry + 128 + 44
    screen(s, t, sx, ly, sw, lang_h, 20, "lg")
    s.add(s.t("gmono_md", "LANGUAGES · SHARE OF CODE", sx + 28, ly + 36, 12, t["led_dim"], tracking=LBL))
    segs, sx0, sx1 = 48, sx + 260, sx + sw - 110
    seg_w = (sx1 - sx0) / segs
    for i, l in enumerate(langs):
        yy = ly + 70 + i * 34
        s.add(s.t("gmono", truncate("gmono", l["name"].upper(), 13, 210, 1), sx + 28, yy + 5, 13, t["led_dim"],
                  tracking=1))
        on = max(1, round(segs * l["pct"] / 100))
        seg = '<rect x="%.1f" y="%.1f" width="%.1f" height="12" rx="2"/>'
        offs = "".join(seg % (sx0 + k * seg_w, yy - 6, seg_w - 4) for k in range(on, segs))
        ons = "".join(seg % (sx0 + k * seg_w, yy - 6, seg_w - 4) for k in range(on))
        s.add(f'<g fill="{t["off"]}">{offs}</g>')
        s.add(f'<g fill="{t["led"]}" fill-opacity="{1 if i == 0 else 0.62}" filter="url(#glow-s)">{ons}</g>')
        s.add(s.t("doto", f'{l["pct"]:.0f}%', sx + sw - 28, yy + 9, 24, t["led"], anchor="end"))
    return s.render()


def project(p, i, t):
    W, H = 1200, 124
    s = Svg(W, H, f'{p["name"]}: {p.get("description") or ""}')
    defs(s, t)
    panel(s, t, 0, 0, W, H, 30)
    screen(s, t, 26, 26, 72, 72, 14, "n")
    s.add(f'<g filter="url(#glow-s)">' + s.t("doto", f"{i:02d}", 62, 62 + cap("doto", 36) / 2, 36, t["led"],
                                              anchor="middle") + "</g>")
    s.add(s.t("geist_sb", truncate("geist_sb", p["name"], 26, 600, -0.5), 128, 58, 26, t["ink"], tracking=-0.5))
    s.add(s.t("geist", truncate("geist", p.get("description") or "", 16.5, 620), 128, 88, 16.5, t["ink2"]))
    if p.get("language"):
        s.add(s.t("gmono_md", p["language"].upper(), 800, 52, 11.5, t["muted"], tracking=LBL))
    s.add(star(808, 82, 8, t["brass"]))
    s.add(s.t("doto", fmt_k(p.get("stars", 0)), 824, 92, 32, t["ink"]))
    key(s, t, 1090, 28, 82, 64)
    s.add(arrow(1131, 60, 14, t["ink"], 2))
    return s.render()


def toolkit(c, t):
    W = 1200
    groups = c.get("stack") or []
    kw, kh, gap, x0 = 124, 108, 14, 236
    rows, y = [], 44
    for g in groups:
        xx, gy, keys = x0, y, []
        for it in g["items"]:
            if xx + kw > W - 44:
                xx, y = x0, y + kh + gap + 6
            keys.append((xx, y, it))
            xx += kw + gap
        rows.append((g["group"], gy, keys))
        y += kh + 44
    H = y
    s = Svg(W, H, "Toolkit: " + ", ".join(it["name"] for g in groups for it in g["items"]))
    defs(s, t)
    panel(s, t, 0, 0, W, H, 40)
    first = True
    for gi, (label, gy, keys) in enumerate(rows):
        if gi:
            s.add(line(44, gy - 22, W - 44, gy - 22, t["edge"]))
        s.add(s.t("gmono_md", label.upper(), 44, gy + 24, 12, t["muted"], tracking=LBL))
        for xx, yy, it in keys:
            key(s, t, xx, yy, kw, kh, brass=first)
            fg = "#0D0E10" if first else t["ink2"]
            s.add(icon(it.get("icon", ""), xx + kw / 2 - 15, yy + 22, 30, fg))
            lab = it["name"].upper()
            ls = fit("gmono_md", lab, 11, kw - 16, 1 / 11, floor=8.5)
            s.add(s.t("gmono_md", truncate("gmono_md", lab, ls, kw - 16, ls / 11), xx + kw / 2, yy + 88,
                      ls, fg, tracking=ls / 11, anchor="middle"))
            first = False
    return s.render()


def button(item, primary, t):
    H, fs = 64, 17
    w = 24 + 22 + 12 + tw("gmono_md", item["label"].upper(), fs, 1.5) + 24
    s = Svg(round(w), H + 6, item["label"])
    defs(s, t)
    key(s, t, 0, 0, w, H, brass=primary)
    fg = "#0D0E10" if primary else t["ink"]
    s.add(icon(item.get("icon", ""), 24, (H - 22) / 2, 22, fg))
    s.add(s.t("gmono_md", item["label"].upper(), 58, H / 2 + 6, fs, fg, tracking=1.5))
    return s.render()


def section(t, n, title, caption):
    W = 1200
    s = Svg(W, 112, title)
    s.add(s.t("doto", f"{n:02d}", 0, 74, 40, t["accent"]))
    s.add(s.t("geist_sb", title, 72, 72, 34, t["ink"], tracking=-0.9))
    cw = tw("gmono_md", caption.upper(), 12, LBL)
    s.add(s.t("gmono_md", caption.upper(), W + LBL, 70, 12, t["muted"], tracking=LBL, anchor="end"))
    a, b = 72 + tw("geist_sb", title, 34, -0.9) + 30, W - cw - 30
    dots = "".join(f'<circle cx="{xx:.1f}" cy="62" r="1.8"/>' for xx in [a + k * 10 for k in range(int((b - a) / 10))])
    s.add(f'<g fill="{t["muted"]}" fill-opacity="0.6">{dots}</g>')
    return s.render()


def footer(d, c, x, t):
    W, H = 1200, 136
    s = Svg(W, H, "Footer")
    defs(s, t)
    pw = 820
    px = (W - pw) / 2
    panel(s, t, px, 28, pw, 72, 16)
    for sx_ in (px + 22, px + pw - 22):
        s.add(f'<circle cx="{sx_}" cy="64" r="7" fill="{t["lo"]}" stroke="{t["edge"]}"/>',
              line(sx_ - 4, 60, sx_ + 4, 68, t["ink2"], 1.4, 0.6))
    upd = x["updated"].strftime("%d %b %Y").upper()
    text = f'DESIGNED BY {display_name(d, c).upper()} · ASSEMBLED DAILY FROM GITHUB · {upd}'
    s.add(s.t("gmono_md", truncate("gmono_md", text, 12, pw - 100, LBL), W / 2, 69, 12, t["ink2"], tracking=LBL,
              anchor="middle"))
    return s.render()


def build(d, c):
    x = derive(d)
    assets = {}
    for th, t in THEMES.items():
        a = {"hero": hero(d, c, x, t), "activity": activity(d, c, x, t), "toolkit": toolkit(c, t),
             "footer": footer(d, c, x, t),
             "s-activity": section(t, 1, "Activity", "live from GitHub"),
             "s-work": section(t, 2, "Selected work",
                               "pinned" if d.get("projects_source") == "pinned" else "most starred"),
             "s-toolkit": section(t, 3, "Toolkit", "what I build with")}
        for i, p in enumerate(d.get("projects", []), 1):
            a[f"work-{i}"] = project(p, i, t)
        for i, it in enumerate(c.get("contact", [])):
            a[f"key-{i}"] = button(it, i == 0, t)
        for k, v in a.items():
            assets.setdefault(k, {})[th] = v

    name = display_name(d, c)
    md = [header_comment(NAME), pic("hero", f"{name}, {c.get('role', '')}"), ""]
    keys = [f'<a href="{esc(it["url"])}">{pic(f"key-{i}", it["label"], height=46)}</a>'
            for i, it in enumerate(c.get("contact", []))]
    if keys:
        md += ["<p>", "  " + "&nbsp;\n  ".join(keys), "</p>", ""]
    md += [about_md(c), "", pic("s-activity", "01 Activity"), "", pic("activity", "Activity"), ""]
    if d.get("projects"):
        md += [pic("s-work", "02 Selected work"), ""]
        md += [f'<p><a href="{esc(p["url"])}">{pic(f"work-{i}", p["name"])}</a></p>'
               for i, p in enumerate(d["projects"], 1)]
        md.append("")
    if c.get("stack"):
        md += [pic("s-toolkit", "03 Toolkit"), "", pic("toolkit", "Toolkit"), ""]
    md += [pic("footer", "Footer"), ""]
    return assets, "\n".join(md)
