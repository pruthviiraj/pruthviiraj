"""D · Arcade ("Query Run"). The README as a game screen: a pixel ship flies the real
contribution grid and collects every busy day; a HUD, a player card, missions, a quest log
and an inventory. Single dark theme (it is a screen), Press Start 2P + Geist."""
import datetime as _dt
import math
import random

from types import SimpleNamespace

from content import gallery_line
from core import (Svg, avatar, derive, display_name, esc, fit, fmt_k, icon, initials, line, rect,
                  smooth_path, truncate, tw, wrap, about_md, header_comment)

NAME = "arcade"
ASSET_DIR = "assets/cards"

C = {
    "space": "#060912", "panel": "#0A1020", "tile": "#0F172B", "line": "#18223A", "line2": "#25345A",
    "text": "#E6ECF7", "text2": "#A3B0CC", "text3": "#64749B",
    "amber": "#FFC24B", "cyan": "#49E3FF", "mint": "#47F5A6", "pink": "#FF6B9A", "violet": "#A98BFF",
    "cells": ["#121A2E", "#3A2E17", "#7A5719", "#C5861E", "#FFC24B"],
    "flash": "#D9FBFF",
}
COLORS = {"amber": C["amber"], "cyan": C["cyan"], "mint": C["mint"], "pink": C["pink"], "violet": C["violet"],
          "grey": C["text2"]}
STATUS = {"cleared": ("CLEARED", C["mint"]), "in progress": ("IN PROGRESS", C["amber"]),
          "planned": ("PLANNED", C["cyan"]), "ongoing": ("ONGOING", C["mint"]), "live": ("LIVE", C["mint"])}

PIXEL = {
    "db":     ["..####..", ".#....#.", ".######.", ".#....#.", ".######.", ".#....#.", "..####..", "........"],
    "chart":  ["......#.", "......#.", "...#..#.", "...#..#.", "#..#..#.", "#..#..#.", "########", "........"],
    "grid":   ["########", "#..#...#", "########", "#..#...#", "########", "#..#...#", "########", "........"],
    "code":   ["..#..#..", ".#....#.", ".#....#.", "#......#", ".#....#.", ".#....#.", "..#..#..", "........"],
    "cloud":  ["........", "...##...", "..####..", ".######.", "########", "########", "........", "........"],
    "flow":   ["##....##", "##....##", ".#....#.", "..####..", "...##...", "...##...", "...##...", "........"],
    "gear":   ["...##...", ".#.##.#.", "..####..", "###..###", "###..###", "..####..", ".#.##.#.", "...##..."],
    "spark":  ["...#....", "...#....", ".#####..", "...#....", "...#....", "......#.", ".....###", "......#."],
    "doc":    ["#####...", "#...##..", "#....#..", "#.##.#..", "#....#..", "#.##.#..", "######..", "........"],
    "star":   ["...#....", "...#....", "#######.", ".#####..", "..###...", ".##.##..", ".#...#..", "........"],
    "play":   ["#.......", "##......", "###.....", "####....", "###.....", "##......", "#.......", "........"],
    "target": ["##....##", "#......#", "........", "...##...", "...##...", "........", "#......#", "##....##"],
    "medal":  ["#......#", ".#....#.", "..#..#..", "..####..", ".######.", ".##..##.", ".######.", "..####.."],
    "brief":  ["..####..", "..#..#..", "########", "#......#", "###..###", "#......#", "########", "........"],
    "cap":    ["...##...", ".######.", "########", ".######.", "..#..#..", "..####.#", "......#.", "......#."],
    "book":   ["###.###.", "#..#..#.", "#..#..#.", "#..#..#.", "#..#..#.", "###.###.", "...#....", "........"],
}
SHIP = ["....##......", "....###.....", "##..#####...", "###########.", "############",
        "###########.", "##..#####...", "....###.....", "....##......"]


def px(rows, x, y, s, fill, extra=""):
    if isinstance(rows, str):
        rows = PIXEL[rows]
    d = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            if row[i] == "#":
                k = i
                while k < len(row) and row[k] == "#":
                    k += 1
                d.append(f"M{x + i * s:.2f} {y + j * s:.2f}h{(k - i) * s:.2f}v{s:.2f}h{-(k - i) * s:.2f}z")
                i = k
            else:
                i += 1
    return f'<path d="{"".join(d)}" fill="{fill}"{extra}/>'


def notch(x, y, w, h, n=5):
    return (f"M{x + n:.1f} {y:.1f}H{x + w - n:.1f}V{y + n:.1f}H{x + w:.1f}V{y + h - n:.1f}H{x + w - n:.1f}"
            f"V{y + h:.1f}H{x + n:.1f}V{y + h - n:.1f}H{x:.1f}V{y + n:.1f}H{x + n:.1f}Z")


def badge(s, x, y, label, color, w=None, anchor="start"):
    fs, trk = 12, 1.6
    w = w or tw("gmono_md", label, fs, trk) + 28
    if anchor == "end":
        x -= w
    s.add(f'<path d="{notch(x, y, w, 30, 5)}" fill="{color}" fill-opacity="0.12" stroke="{color}" '
          f'stroke-opacity="0.7"/>')
    s.add(s.t("gmono_md", label, x + w / 2 + trk / 2, y + 20, fs, color, tracking=trk, anchor="middle"))
    return w


def frame(s, W, H, rx=22, stars=60, seed=3):
    s.css.append("@keyframes tw{50%{opacity:.08}}@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
                 "@keyframes pulse{0%{transform:scale(1);opacity:.7}80%,100%{transform:scale(2.8);opacity:0}}")
    s.defs += [
        f'<clipPath id="cf"><rect width="{W}" height="{H}" rx="{rx}"/></clipPath>',
        '<pattern id="scan" width="3" height="3" patternUnits="userSpaceOnUse">'
        '<rect width="3" height="1" fill="#fff" fill-opacity="0.025"/></pattern>',
        f'<radialGradient id="vig" cx=".5" cy=".42" r=".75"><stop offset=".55" stop-color="{C["space"]}" '
        f'stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>',
        f'<radialGradient id="neb" gradientUnits="userSpaceOnUse" cx="{W * 0.78}" cy="0" r="{W * 0.55}">'
        f'<stop offset="0" stop-color="{C["violet"]}" stop-opacity=".10"/><stop offset="1" '
        f'stop-color="{C["violet"]}" stop-opacity="0"/></radialGradient>',
        '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" '
        'result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    ]
    rnd = random.Random(seed)
    dots = []
    for _ in range(stars):
        sx, sy, r = rnd.uniform(12, W - 12), rnd.uniform(12, H - 12), rnd.choice([0.7, 0.9, 1.1, 1.4])
        dots.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{r}" opacity="{rnd.uniform(.25, .75):.2f}" '
                    f'style="animation:tw {rnd.uniform(2.5, 6):.1f}s {rnd.uniform(0, 5):.1f}s ease-in-out infinite"/>')
    s.add(f'<g clip-path="url(#cf)">', rect(0, 0, W, H, 0, C["space"]), rect(0, 0, W, H, 0, "url(#neb)"),
          f'<g fill="#fff">{"".join(dots)}</g>', rect(0, 0, W, H, 0, "url(#vig)"), rect(0, 0, W, H, 0, "url(#scan)"),
          "</g>")
    s.add(rect(0.5, 0.5, W - 1, H - 1, rx, "none", C["line2"]))
    s.add(rect(9, 9, W - 18, H - 18, rx - 7, "none", C["line"]))


def header(s, x, y, title, sub, W):
    s.add(s.t("pixel", title, x, y, 18, C["amber"], tracking=1.5))
    s.add(s.t("gmono_md", sub.upper(), x + tw("pixel", title, 18, 1.5) + 18, y - 1, 14, C["text3"], tracking=2.4))


# ------------------------------------------------------------------ cards

def game(d, c, x):
    W = 1200
    weeks = d["calendar"]
    gx0, gx1, gy0 = 60, W - 60, 122
    pitch = (gx1 - gx0) / len(weeks)
    cell = pitch - 4
    gy1 = gy0 + 7 * pitch
    ty, th = gy1 + 54, 104
    py = ty + th + 50
    H = py + 22 + 68
    s = Svg(W, H, f'{c.get("game_title", "QUERY RUN")}: @{d["login"]}, {d["total"]:,} contributions',
            "A pixel ship flies the real contribution grid and collects every busy day.")
    frame(s, W, H)

    title = c.get("game_title", "QUERY RUN").upper()
    s.add(s.t("pixel", title, 60, 78, 20, C["amber"], tracking=2))
    tx = 60 + tw("pixel", title, 20, 2) + 16
    s.add(s.t("pixel", "·", tx, 78, 20, C["text3"]))
    s.add(s.t("gmono_md", f'@{d["login"]}', tx + 36, 77, 21, C["cyan"]))
    hs = f'{d["total"]:,}'
    s.add(s.t("pixel", hs, W - 60, 78, 20, C["amber"], anchor="end"))
    s.add(s.t("pixel", "HI-SCORE", W - 60 - tw("pixel", hs, 20) - 20, 78, 12, C["text3"], anchor="end"))
    s.add(f'<g style="animation:blink 1.2s steps(1) infinite">' +
          s.t("pixel", "1UP", W - 60 - tw("pixel", hs, 20) - 20 - tw("pixel", "HI-SCORE", 12) - 22, 78, 12,
              C["cyan"], anchor="end") + "</g>")

    # level: base sockets, then busy cells grouped per column so each column can be collected
    D, F = 15.0, 0.86
    lv = x["level"]
    base = "".join(f'<rect x="{gx0 + wi * pitch:.1f}" y="{gy0 + r * pitch:.1f}" width="{cell:.1f}" '
                   f'height="{cell:.1f}" rx="2.5"/>' for wi in range(len(weeks)) for r in range(7))
    s.add(f'<g fill="{C["cells"][0]}">{base}</g>')

    rows, prev = [], 3
    for wk in weeks:
        best = max(wk, key=lambda dd: dd["count"])
        prev = best["weekday"] if best["count"] > 0 else prev
        rows.append(prev)
    ys = [gy0 + r * pitch + cell / 2 for r in rows]
    for _ in range(2):
        ys = [(ys[max(i - 1, 0)] + 2 * ys[i] + ys[min(i + 1, len(ys) - 1)]) / 4 for i in range(len(ys))]
    pts = [(-70, ys[0])] + [(gx0 + i * pitch + cell / 2, y) for i, y in enumerate(ys)] + [(W + 70, ys[-1])]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(seg)
    cum = [0.0]
    for sl in seg:
        cum.append(cum[-1] + sl)
    path = smooth_path(pts)

    for wi, wk in enumerate(weeks):
        busy = [dd for dd in wk if dd["count"] > 0]
        if not busy:
            continue
        k = F * cum[wi + 1] / total
        rects = "".join(f'<rect x="{gx0 + wi * pitch:.1f}" y="{gy0 + dd["weekday"] * pitch:.1f}" width="{cell:.1f}" '
                        f'height="{cell:.1f}" rx="2.5" fill="{C["cells"][lv(dd["count"])]}"/>' for dd in busy)
        s.add(f'<g>{rects}<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" '
              f'values="1;1;0.14;0.14;1" keyTimes="0;{k:.4f};{k + 0.006:.4f};0.985;1"/></g>')
        flash = "".join(f'<rect x="{gx0 + wi * pitch - 1:.1f}" y="{gy0 + dd["weekday"] * pitch - 1:.1f}" '
                        f'width="{cell + 2:.1f}" height="{cell + 2:.1f}" rx="3"/>' for dd in busy)
        s.add(f'<g fill="{C["flash"]}" opacity="0">{flash}<animate attributeName="opacity" dur="{D}s" '
              f'repeatCount="indefinite" values="0;0;0.9;0;0" '
              f'keyTimes="0;{k:.4f};{k + 0.004:.4f};{k + 0.03:.4f};1"/></g>')

    motion = (f'<animateMotion dur="{D}s" repeatCount="indefinite" rotate="auto" calcMode="linear" '
              f'keyPoints="0;0;1;1" keyTimes="0;{{lag}};{{end}};1" path="{path}"/>')
    for j, (op, sz) in enumerate(((0.5, 5), (0.32, 4), (0.18, 3)), 1):
        lag = 0.006 * j
        s.add(f'<rect x="{-sz / 2 - 6}" y="{-sz / 2}" width="{sz}" height="{sz}" fill="{C["cyan"]}" opacity="{op}">'
              + motion.format(lag=f"{lag:.4f}", end=f"{F + lag:.4f}") + "</rect>")
    sw, sh, ps = len(SHIP[0]), len(SHIP), 2.9
    ship = (px(SHIP, -sw * ps / 2, -sh * ps / 2, ps, C["cyan"]) +
            f'<rect x="{2 * ps:.1f}" y="{-0.5 * ps:.1f}" width="{2 * ps:.1f}" height="{ps:.1f}" fill="#fff"/>' +
            f'<rect x="{-sw * ps / 2 - 3 * ps:.1f}" y="{-ps:.1f}" width="{3 * ps:.1f}" height="{2 * ps:.1f}" '
            f'fill="{C["amber"]}"><animate attributeName="width" values="{3 * ps};{1.5 * ps};{3 * ps}" dur="0.18s" '
            f'repeatCount="indefinite"/></rect>')
    s.add(f'<g filter="url(#glow)">{ship}' + motion.format(lag="0", end=f"{F}") + "</g>")

    clear_k = F + 0.012
    s.add(f'<g opacity="0"><rect x="{W / 2 - 170}" y="{(gy0 + gy1) / 2 - 30}" width="340" height="56" rx="6" '
          f'fill="{C["space"]}" fill-opacity="0.88" stroke="{C["amber"]}" stroke-opacity="0.6"/>'
          + s.t("pixel", "LEVEL CLEAR", W / 2, (gy0 + gy1) / 2 + 9, 20, C["amber"], anchor="middle", tracking=1.5)
          + f'<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" values="0;0;1;1;0" '
            f'keyTimes="0;{clear_k:.4f};{clear_k + 0.01:.4f};0.98;1"/></g>')

    my = gy1 + 22
    legend_x = gx1 - (tw("gmono", "MORE", 11, 1.4) + tw("gmono", "LESS", 11, 1.4) + 5 * 13 + 16)
    prevm, last_x = None, -99
    for wi, wk in enumerate(weeks):
        m = int(wk[0]["date"][5:7])
        xx = gx0 + wi * pitch
        if m != prevm and prevm is not None and xx - last_x > pitch * 3 and xx + 44 < legend_x:
            s.add(s.t("gmono", _dt.date(2000, m, 1).strftime("%b").upper(), xx, my, 11, C["text3"], tracking=1.4))
            last_x = xx
        prevm = m
    lx = gx1
    s.add(s.t("gmono", "MORE", lx + 1.4, my, 11, C["text3"], tracking=1.4, anchor="end"))
    lx -= tw("gmono", "MORE", 11, 1.4) + 8
    for k in range(4, -1, -1):
        lx -= 13
        s.add(rect(lx, my - 10, 10, 10, 2, C["cells"][k]))
    s.add(s.t("gmono", "LESS", lx - 8, my, 11, C["text3"], tracking=1.4, anchor="end"))

    # HUD
    tiles = {
        "score":   ("SCORE", f'{d["total"]:,}', "", "LAST 12 MO"),
        "streak":  ("STREAK", str(x["streak"]), "DAYS" if x["streak"] != 1 else "DAY", "CURRENT"),
        "best":    ("BEST RUN", str(x["best"]), "DAYS" if x["best"] != 1 else "DAY", "12 MO"),
        "active":  ("ACTIVE", str(x["active"]), "DAYS", "12 MO"),
        "repos":   ("REPOS", str(d["public_repos"]), "", "PUBLIC"),
        "stars":   ("STARS", fmt_k(d["stars"]), "", "EARNED"),
        "followers": ("FOLLOWERS", fmt_k(d["followers"]), "", ""),
    }
    keys = c.get("hud") or ["score", "streak", "best", "repos"]
    gap = 16
    tw_ = (W - 120 - gap * (len(keys) - 1)) / len(keys)
    for i, k in enumerate(keys):
        lab, val, unit, sub = tiles[k]
        xx = 60 + i * (tw_ + gap)
        s.add(f'<path d="{notch(xx, ty, tw_, th, 7)}" fill="{C["tile"]}" fill-opacity="0.92" stroke="{C["line2"]}"/>')
        s.add(s.t("gmono_md", lab, xx + 22, ty + 33, 12, C["text3"], tracking=2.2))
        if sub:
            s.add(s.t("gmono_md", sub, xx + tw_ - 20 + 1.5, ty + 33, 11, C["amber"], tracking=1.5, anchor="end"))
        vs = fit("pixel", val, 28, tw_ - 110)
        s.add(s.t("pixel", val, xx + 22, ty + 82, vs, C["text"]))
        if unit:
            s.add(s.t("gmono_md", unit, xx + 22 + tw("pixel", val, vs) + 12, ty + 81, 13, C["text2"], tracking=1.5))

    # power-ups
    s.add(s.t("gmono_md", "POWER-UPS", 60, py + 6, 13, C["text2"], tracking=2.2))
    xx = 206
    for p in c.get("powerups", []):
        col = COLORS.get(p.get("color", "amber"), C["amber"])
        w = 18 + 20 + 10 + tw("gmono_md", p["name"], 15) + 18
        if xx + w > W - 60:
            break
        s.add(f'<path d="{notch(xx, py - 21, w, 42, 6)}" fill="{col}" fill-opacity="0.10" stroke="{col}" '
              f'stroke-opacity="0.75" stroke-width="1.4"/>')
        s.add(px(p.get("pixel", "code"), xx + 16, py - 10, 2.5, col))
        s.add(s.t("gmono_md", p["name"], xx + 48, py + 5.5, 15, C["text"]))
        xx += w + 12

    fy = H - 36
    s.add(s.t("gmono", c.get("game_caption", "the ship flies my real contribution grid and collects every busy day"),
              60, fy, 13, C["text3"]))
    s.add(s.t("gmono", f'REFRESHED DAILY · {x["updated"].strftime("%d %b %Y").upper()}', W - 60 + 1.2, fy, 12,
              C["text3"], tracking=1.2, anchor="end"))
    return s.render()


def player(d, c, x):
    W, H = 1200, 420
    p = c.get("player", {})
    name = display_name(d, c)
    s = Svg(W, H, f"Player 1: {name}", p.get("tagline", ""))
    frame(s, W, H, stars=34, seed=9)
    x0 = 60
    s.add(s.t("pixel", "PLAYER 1", x0, 74, 13, C["cyan"], tracking=1.5))
    if c.get("status"):
        bx = x0 + tw("pixel", "PLAYER 1", 13, 1.5) + 22
        st = c["status"].upper()
        w = tw("gmono_md", st, 12, 1.6) + 46
        s.add(f'<path d="{notch(bx, 54, w, 30, 5)}" fill="{C["mint"]}" fill-opacity="0.10" stroke="{C["mint"]}" '
              f'stroke-opacity="0.7"/>')
        cx_, cy_ = bx + 18, 69
        s.add(f'<circle cx="{cx_}" cy="{cy_}" r="4" fill="{C["mint"]}" style="transform-origin:{cx_}px {cy_}px;'
              f'transform-box:view-box;animation:pulse 2.4s ease-out infinite"/><circle cx="{cx_}" cy="{cy_}" r="4" '
              f'fill="{C["mint"]}"/>')
        s.add(s.t("gmono_md", st, bx + 32, 73.5, 12, C["mint"], tracking=1.6))

    ns = fit("geist_sb", name, 60, 700, -0.035)
    s.add(s.t("geist_sb", name, x0 - 2, 146, ns, C["text"], tracking=-0.035 * ns))
    cls = p.get("class", c.get("role", "")).upper()
    s.add(s.t("gmono_md", truncate("gmono_md", cls, 15, 700, 2.4), x0, 184, 15, C["amber"], tracking=2.4))
    ty = 228
    for ln in wrap("geist", p.get("tagline", ""), 21, 690, 2):
        s.add(s.t("geist", ln, x0, ty, 21, C["text2"]))
        ty += 30
    attrs = p.get("attributes", [])[:3]
    if attrs:
        ay, span = 300, 770
        need = [max(tw("geist_md", v, 16.5), tw("gmono_md", l.upper(), 11.5, 2.2)) + 44 for l, v in attrs]
        scale = span / sum(need)
        s.add(line(x0, ay - 8, x0 + span, ay - 8, C["line2"]))
        cx0 = x0
        for i, ((lab, val), w) in enumerate(zip(attrs, need)):
            cw = w * scale
            ax = cx0 + (22 if i else 0)
            if i:
                s.add(line(cx0, ay + 6, cx0, ay + 66, C["line2"]))
            s.add(s.t("gmono_md", lab.upper(), ax, ay + 28, 11.5, C["text3"], tracking=2.2))
            s.add(s.t("geist_md", truncate("geist_md", val, 16.5, cw - 26), ax, ay + 56, 16.5, C["text"]))
            cx0 += cw

    ax, ay, r = 990, 196, 112
    s.css.append(f".orbit{{transform-origin:{ax}px {ay}px;transform-box:view-box;animation:spin 30s linear infinite}}"
                 "@keyframes spin{to{transform:rotate(360deg)}}")
    s.add(f'<circle cx="{ax}" cy="{ay}" r="{r + 30}" fill="none" stroke="{C["text3"]}" stroke-opacity=".5" '
          f'stroke-dasharray="2 9" class="orbit"/>')
    s.add(f'<circle cx="{ax}" cy="{ay}" r="{r + 6}" fill="{C["tile"]}" stroke="{C["cyan"]}" stroke-width="3"/>')
    img = avatar(s, d, ax, ay, r, "pilot")
    if img:
        s.add(img)
    else:
        s.add(s.t("pixel", initials(name), ax, ay + 18, 40, C["cyan"], anchor="middle"))
    half = r + 46
    for sx_, sy_, fx, fy in ((-1, -1, 0, 0), (1, -1, 1, 0), (-1, 1, 0, 1), (1, 1, 1, 1)):
        rows = [["##....", "#.....", "......"], ["....##", ".....#", "......"],
                ["......", "#.....", "##...."], ["......", ".....#", "....##"]][fx + 2 * fy]
        bxp = ax + sx_ * half - (18 if sx_ > 0 else 0)
        byp = ay + sy_ * half - (9 if sy_ > 0 else 0)
        s.add(px(rows, bxp, byp, 3, C["cyan"]))
    s.add(s.t("gmono", f'ID @{d["login"]}', ax, ay + half + 32, 13, C["text3"], tracking=1.2, anchor="middle"))
    return s.render()


def mission_head(c, n_cleared, n):
    W, H = 1200, 96
    s = Svg(W, H, "Missions")
    frame(s, W, H, rx=18, stars=16, seed=21)
    header(s, 44, 58, "MISSIONS", "· featured work", W)
    s.add(s.t("gmono_md", f"{n_cleared}/{n} CLEARED", W - 44 + 1.6, 57, 13, C["mint"], tracking=1.6, anchor="end"))
    return s.render()


def mission_row(m, i, stars):
    W = 1200
    lines = wrap("geist", m.get("summary", ""), 16.5, 770, 2)
    H = 116 + 24 * len(lines)
    s = Svg(W, H, f'Mission {i:02d}: {m["title"]}. {m.get("summary", "")}')
    frame(s, W, H, rx=18, stars=10, seed=40 + i)
    mid = H / 2
    s.add(s.t("pixel", f"{i:02d}", 40, mid + 8, 18, C["amber"]))
    s.add(px(m.get("pixel", "code"), 98, 36, 3, C["cyan"]))
    s.add(s.t("geist_sb", truncate("geist_sb", m["title"], 24, 720, -0.4), 140, 56, 24, C["text"], tracking=-0.4))
    for j, ln in enumerate(lines):
        s.add(s.t("geist", ln, 140, 85 + 24 * j, 16.5, C["text2"]))
    tx, tgy = 140, 85 + 24 * (len(lines) - 1) + 16
    for tag in m.get("stack", [])[:5]:
        w = tw("gmono_md", tag, 12) + 20
        s.add(rect(tx, tgy, w, 24, 6, C["tile"], C["line2"]))
        s.add(s.t("gmono_md", tag, tx + 10, tgy + 16.5, 12, C["text2"]))
        tx += w + 8
    label, col = STATUS.get(m.get("status", "cleared").lower(), STATUS["cleared"])
    badge(s, W - 110, mid - 38, label, col, w=150, anchor="end")
    if stars:
        s.add(px("star", W - 260 + 6, mid + 10, 2.2, C["amber"]))
        s.add(s.t("pixel", fmt_k(stars), W - 260 + 30, mid + 26, 14, C["text"]))
    else:
        s.add(s.t("gmono_md", m.get("link_label", "VIEW REPO").upper(), W - 260, mid + 24, 12.5, C["text3"],
                  tracking=1.8))
    s.add(f'<g style="animation:blink 1.6s steps(1) infinite">{px("play", W - 70, mid - 12, 3, C["cyan"])}</g>')
    return s.render()


def quests(c):
    qs = c.get("quests", [])
    W, row = 1200, 60
    H = 110 + row * len(qs) + 20
    s = Svg(W, H, "Quest log: " + "; ".join(q["title"] for q in qs))
    frame(s, W, H, stars=24, seed=55)
    header(s, 44, 66, "QUEST LOG", "· now playing", W)
    for i, q in enumerate(qs):
        y = 106 + i * row
        s.add(line(44, y - 8, W - 44, y - 8, C["line"]))
        label, col = STATUS.get(q.get("status", "ongoing").lower(), STATUS["ongoing"])
        badge(s, 44, y + 6, label, col, w=150)
        s.add(s.t("geist_md", q["title"], 220, y + 27, 19, C["text"]))
        meta = " · ".join(v for v in (q.get("stack"), q.get("eta")) if v)
        if meta:
            s.add(s.t("gmono", meta, W - 44, y + 26, 14, C["text3"], anchor="end"))
    return s.render()


LEVELS = {"advanced": 3, "intermediate": 2, "learning": 1}


def pips(s, x, y, n, col):
    """Three item-level pips: filled = level."""
    for k in range(3):
        s.add(rect(x + k * 9, y, 6, 6, 1, col if k < n else "none", col, 1.2,
                   '' if k < n else ' stroke-opacity="0.5"'))
    return 3 * 9 - 3


def inventory(c):
    groups = c.get("inventory", [])
    W, ch, gap, x0 = 1200, 42, 10, 300
    items = lambda g: [it if isinstance(it, dict) else {"name": it} for it in g["items"]]
    layout, y = [], 112
    for g in groups:
        xx, gy, chips = x0, y, []
        for it in items(g):
            lvl = LEVELS.get((it.get("level") or "").lower(), 0)
            w = 14 + 18 + 10 + tw("gmono_md", it["name"], 14) + (14 + 24 if lvl else 0) + 16
            if xx + w > W - 44 and xx > x0:
                xx, y = x0, y + ch + gap
            chips.append((xx, y, w, it, lvl))
            xx += w + gap
        layout.append((g, gy, chips))
        y += ch + 30
    H = y + 6
    s = Svg(W, H, "Inventory: " + "; ".join(
        f'{g["group"]}: ' + ", ".join(f'{it["name"]}' + (f' ({it["level"]})' if it.get("level") else "")
                                      for it in items(g)) for g in groups))
    frame(s, W, H, stars=30, seed=77)
    header(s, 44, 66, "INVENTORY", "· toolkit", W)
    if any(it.get("level") for g in groups for it in items(g)):
        lx = W - 44
        for lab, n in (("LEARNING", 1), ("INTERMEDIATE", 2), ("ADVANCED", 3)):
            lx -= tw("gmono_md", lab, 11, 1.4)
            s.add(s.t("gmono_md", lab, lx, 65, 11, C["text3"], tracking=1.4))
            lx -= 8 + 24
            pips(s, lx, 57, n, C["text2"])
            lx -= 22
    for gi, (g, gy, chips) in enumerate(layout):
        col = COLORS.get(g.get("color", "amber"), C["amber"])
        if gi:
            s.add(line(44, gy - 15, W - 44, gy - 15, C["line"]))
        s.add(px(g.get("pixel", "code"), 44, gy + 11, 2.5, col))
        s.add(s.t("gmono_md", g["group"].upper(), 76, gy + 26, 12, C["text2"], tracking=2))
        for xx, yy, w, it, lvl in chips:
            s.add(f'<path d="{notch(xx, yy, w, ch, 5)}" fill="{col}" fill-opacity="0.08" stroke="{col}" '
                  f'stroke-opacity="0.55"/>')
            s.add(px(g.get("pixel", "code"), xx + 14, yy + 12, 2.25, col))
            s.add(s.t("gmono_md", it["name"], xx + 42, yy + 26, 14, C["text"]))
            if lvl:
                pips(s, xx + 42 + tw("gmono_md", it["name"], 14) + 14, yy + 18, lvl, col)
    return s.render()


def campaign(c):
    """Career as game stages, newest first."""
    stages = c.get("campaign", [])
    W, row = 1200, 104
    H = 106 + row * len(stages) + 12
    s = Svg(W, H, "Campaign: " + "; ".join(f'{st["when"]} {st["title"]}, {st["org"]}' for st in stages))
    frame(s, W, H, stars=36, seed=63)
    header(s, 44, 66, "CAMPAIGN", "· career log", W)
    total = len(stages)
    rail_x = 150
    for i, st in enumerate(stages):
        y = 100 + i * row
        n = total - i
        label, col = STATUS.get(st.get("status", "cleared").lower(), STATUS["cleared"])
        if i < total - 1:
            s.add(line(rail_x, y + 34, rail_x, y + row + 10, C["line2"], 2, extra=' stroke-dasharray="3 5"'))
        s.add(s.t("pixel", f"LV{n:02d}", 44, y + 32, 13, col))
        s.add(s.t("gmono", truncate("gmono", st["when"].upper(), 12, rail_x - 44 - 24, 1.2), 44, y + 56, 12,
                  C["text3"], tracking=1.2))
        s.add(f'<path d="{notch(rail_x - 13, y + 8, 26, 26, 4)}" fill="{C["space"]}" stroke="{col}" stroke-width="1.6"/>')
        s.add(px(st.get("pixel", "brief"), rail_x - 8, y + 13, 2, col))
        tx = rail_x + 40
        s.add(s.t("geist_sb", st["title"], tx, y + 30, 20, C["text"], tracking=-0.3))
        s.add(s.t("geist_md", st["org"], tx + tw("geist_sb", st["title"], 20, -0.3) + 14, y + 30, 16, C["amber"]))
        for j, ln in enumerate(wrap("geist", st.get("note", ""), 15.5, 830, 2)):
            s.add(s.t("geist", ln, tx, y + 56 + j * 22, 15.5, C["text2"]))
        badge(s, W - 44, y + 10, label, col, w=150, anchor="end")
    return s.render()


def achievements_head(c):
    W, H = 1200, 96
    earned = c.get("achievements", [])
    s = Svg(W, H, f"Achievements: {len(earned)} unlocked")
    frame(s, W, H, rx=18, stars=16, seed=31)
    header(s, 44, 58, "ACHIEVEMENTS", "· certifications", W)
    nxt = c.get("achievements_next")
    right = f"{len(earned)} UNLOCKED" + (f" · NEXT: {nxt.upper()}" if nxt else "")
    s.add(s.t("gmono_md", right, W - 44 + 1.6, 57, 13, C["mint"], tracking=1.6, anchor="end"))
    return s.render()


def achievement(a, i, n):
    """One badge. Cards are 400 wide with the 12px gutters split between neighbours, so n of them at
    100/n % sit edge to edge with the full-width cards."""
    CW, H = 400, 176
    left = 0 if i == 0 else (8 if i == n - 1 else 4)
    w = 392
    s = Svg(CW, H, f'{a["title"]}, {a["issuer"]}, {a["date"]}')
    s.body.append(f'<g transform="translate({left} 0)">')
    frame(s, w, H - 12, rx=16, stars=12, seed=101 + i)
    s.add(px("medal", 26, 28, 3, C["amber"], ' filter="url(#glow)"'))
    s.add(s.t("gmono_md", "UNLOCKED", 72, 44, 11, C["mint"], tracking=2))
    s.add(s.t("gmono", a["date"].upper(), w - 24, 44, 11, C["text3"], tracking=1.2, anchor="end"))
    for j, ln in enumerate(wrap("geist_sb", a["title"], 18, w - 52, 2)):
        s.add(s.t("geist_sb", ln, 26, 84 + j * 24, 18, C["text"], tracking=-0.2))
    s.add(s.t("gmono", a["issuer"], 26, H - 44, 13, C["text2"]))
    s.add(s.t("gmono_md", "VIEW", w - 44 + 1.5, H - 44, 12, C["cyan"], tracking=1.5, anchor="end"))
    s.add(px("play", w - 36, H - 54, 1.5, C["cyan"]))
    s.add("</g>")
    return s.render()


def button(item, primary):
    H, fs, trk = 58, 15, 1.6
    label = item["label"].upper()
    w = 22 + 20 + 12 + tw("gmono_md", label, fs, trk) + 22
    s = Svg(math.ceil(w), H, item["label"])
    if primary:
        s.add(f'<path d="{notch(1, 1, w - 2, H - 2, 7)}" fill="{C["amber"]}"/>')
        fg, ic = "#0A0F1C", "#0A0F1C"
    else:
        s.add(f'<path d="{notch(1, 1, w - 2, H - 2, 7)}" fill="{C["tile"]}" stroke="{C["line2"]}" stroke-width="1.5"/>')
        fg, ic = C["text"], C["cyan"]
    if item.get("pixel"):
        s.add(px(item["pixel"], 22, (H - 20) / 2, 2.5, ic))
    else:
        s.add(icon(item.get("icon", ""), 22, (H - 20) / 2, 20, ic))
    s.add(s.t("gmono_md", label, 54, H / 2 + 5.5, fs, fg, tracking=trk))
    return s.render()


def footer(d, c, x):
    W, H = 1200, 200
    s = Svg(W, H, "Thanks for playing")
    frame(s, W, H, stars=40, seed=88)
    s.add(f'<g filter="url(#glow)">' + s.t("pixel", "THANKS FOR PLAYING", W / 2, 84, 22, C["amber"], anchor="middle",
                                            tracking=2) + "</g>")
    s.add(s.t("gmono", c.get("footer", "Pick a button above to continue."), W / 2, 122, 15, C["text2"],
              anchor="middle"))
    s.add(f'<g style="animation:blink 1.1s steps(1) infinite">' +
          s.t("pixel", "PRESS START", W / 2, 162, 12, C["cyan"], anchor="middle", tracking=1.5) + "</g>")
    return s.render()


def build(d, c):
    x = derive(d)
    stars = d.get("repo_stars", {})
    missions = c.get("missions") or [
        {"title": p["name"], "summary": p.get("description", ""), "repo": p["name"], "url": p["url"],
         "stack": [p["language"]] if p.get("language") else [], "status": "cleared"} for p in d.get("projects", [])]
    cards = {"game": game(d, c, x), "player": player(d, c, x),
             "missions": mission_head(c, sum(1 for m in missions if m.get("status", "cleared") == "cleared"),
                                      len(missions)),
             "footer": footer(d, c, x)}
    for i, m in enumerate(missions, 1):
        cards[f"mission-{i}"] = mission_row(m, i, stars.get(m.get("repo", ""), 0))
    if c.get("campaign"):
        cards["campaign"] = campaign(c)
    ach = c.get("achievements", [])
    if ach:
        cards["achievements"] = achievements_head(c)
        for i, a in enumerate(ach):
            cards[f"badge-{i + 1}"] = achievement(a, i, len(ach))
    if c.get("quests"):
        cards["quests"] = quests(c)
    if c.get("inventory"):
        cards["inventory"] = inventory(c)
    for i, it in enumerate(c.get("contact", [])):
        cards[f"btn-{i}"] = button(it, i == 0)
    assets = {k: {"": v} for k, v in cards.items()}

    def img(name, alt, attr='width="100%"'):
        return f'<img src="./{ASSET_DIR}/{name}.svg" alt="{esc(alt)}" {attr}>'

    name = display_name(d, c)
    md = [header_comment(NAME),
          f'<a href="https://github.com/{d["login"]}">{img("game", c.get("game_title", "Query Run"))}</a>', ""]
    if c.get("game_note"):
        md += [f'<p align="center"><sub>{esc(c["game_note"])}</sub></p>', ""]
    md += [img("player", f"{name}, {c.get('role', '')}"), ""]
    h42 = 'height="42"'
    btns = [f'<a href="{esc(it["url"])}">{img(f"btn-{i}", it["label"], attr=h42)}</a>'
            for i, it in enumerate(c.get("contact", []))]
    if btns:
        md += ['<p align="center">', "  " + "&nbsp;\n  ".join(btns), "</p>", ""]
    md += [about_md(c), "", img("missions", "Missions"), ""]
    for i, m in enumerate(missions, 1):
        md.append(f'<a href="{esc(m["url"])}">{img(f"mission-{i}", m["title"])}</a>')
    md.append("")
    if c.get("campaign"):
        md += [img("campaign", "Campaign: career log"), ""]
    if ach:
        md += [img("achievements", "Achievements"), ""]
        pct = f'{100 / len(ach):.3f}'.rstrip("0").rstrip(".") + "%"
        wattr = f'width="{pct}"'
        md.append("<p>" + "".join(f'<a href="{esc(a["url"])}">{img(f"badge-{i + 1}", a["title"], attr=wattr)}</a>'
                                  for i, a in enumerate(ach)) + "</p>")
        md.append("")
    if c.get("quests"):
        md += [img("quests", "Quest log"), ""]
    if c.get("inventory"):
        md += [img("inventory", "Inventory"), ""]
    md += [img("footer", "Thanks for playing"), ""]
    if c.get("gallery", True):
        md += [gallery_line(SimpleNamespace(login=d["login"]), NAME), ""]
    if c.get("show_views"):
        md += [f'<p align="center"><img alt="Profile views" src="https://komarev.com/ghpvc/?username={d["login"]}'
               f'&label=PROFILE%20VIEWS&color=FFC24B&style=flat-square"></p>', ""]
    return assets, "\n".join(md)
