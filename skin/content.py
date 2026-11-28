"""The portfolio as one normalized model, shared by the full-portfolio skins, plus README assembly."""
import datetime as dt
import re
from types import SimpleNamespace

from core import about_md, derive, display_name, esc, header_comment, tagline

LEVELS = {"advanced": 3, "intermediate": 2, "learning": 1}
LEVEL_NAME = {3: "Advanced", 2: "Intermediate", 1: "Learning", 0: ""}
KIND = {"cap": "Education", "brief": "Work", "chart": "Volunteer", "book": "Training"}
GALLERY = [("showcase", "Showcase"), ("midnight", "Midnight"), ("ivory", "Ivory"), ("obsidian", "Obsidian"), ("arcade", "Query Run")]


def _ym(v, end=False):
    """'2019-10' or '2019' -> fractional year."""
    if not v:
        return None
    m = re.match(r"(\d{4})(?:-(\d{1,2}))?", str(v))
    if not m:
        return None
    y, mo = int(m.group(1)), int(m.group(2) or (12 if end else 1))
    return y + (mo - 1) / 12 + (1 / 12 if end else 0)


def model(d, c):
    x = derive(d)
    p = c.get("player", {})
    stars = d.get("repo_stars", {})
    missions = []
    for m in c.get("missions") or []:
        missions.append({**m, "stars": stars.get(m.get("repo", ""), 0),
                         "status": (m.get("status") or "cleared").lower()})
    if not missions:
        missions = [{"title": pr["name"], "summary": pr.get("description", ""), "url": pr["url"],
                     "stack": [pr["language"]] if pr.get("language") else [], "status": "cleared",
                     "stars": pr.get("stars", 0), "pixel": "code"} for pr in d.get("projects", [])]
    camp = []
    for st in c.get("campaign") or []:
        camp.append({**st, "status": (st.get("status") or "cleared").lower(),
                     "kind": st.get("kind") or KIND.get(st.get("pixel", ""), "Work"),
                     "t0": _ym(st.get("start")), "t1": _ym(st.get("end"), end=True)})
    inv = []
    for g in c.get("inventory") or []:
        items = []
        for it in g["items"]:
            it = it if isinstance(it, dict) else {"name": it}
            items.append({"name": it["name"], "lvl": LEVELS.get((it.get("level") or "").lower(), 0),
                          "icon": it.get("icon"), "glyph": it.get("glyph")})
        inv.append({**g, "items": items})
    days = x["days"]
    by_weekday = [0] * 7
    for dd in days:
        by_weekday[dd["weekday"]] += dd["count"]
    return SimpleNamespace(
        d=d, c=c, x=x, login=d["login"], name=display_name(d, c), role=c.get("role", ""),
        cls=p.get("class") or c.get("role", ""), tagline=p.get("tagline") or tagline(d, c),
        status=c.get("status"), attrs=p.get("attributes", []), location=d.get("location"),
        contact=c.get("contact", []), missions=missions, campaign=camp,
        achievements=c.get("achievements", []), next_cert=c.get("achievements_next"),
        quests=c.get("quests", []), inventory=inv, weekly=x["weekly"], weeks=d["calendar"],
        by_weekday=by_weekday, total=d["total"], streak=x["streak"], best=x["best"], active=x["active"],
        repos=d["public_repos"], stars=d["stars"], followers=d["followers"], updated=x["updated"],
        peak_month=x["peak_month"], first=x["first"], last=x["last"], level=x["level"],
        now=dt.date.today().year + (dt.date.today().timetuple().tm_yday - 1) / 365,
    )


def gallery_line(m, current):
    base = f"https://github.com/{m.login}/{m.login}/tree/main/skins"
    links = [f"<b>{label}</b>" if key == current else f'<a href="{base}/{key}">{label}</a>'
             for key, label in GALLERY]
    return f'<p align="center"><sub>README skins: {" · ".join(links)}</sub></p>'


def assemble(m, cards, skin, asset_dir, themed, btn_height=40, badge_cols=None, gallery=True):
    """Standard portfolio README: hero, buttons, about, activity, missions, campaign, achievements,
    quests, inventory, footer. `cards` maps name -> svg (or {theme: svg} when themed)."""
    def one(name, alt, attr='width="100%"'):
        if themed:
            return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./{asset_dir}/{name}-dark.svg">'
                    f'<source media="(prefers-color-scheme: light)" srcset="./{asset_dir}/{name}-light.svg">'
                    f'<img alt="{esc(alt)}" src="./{asset_dir}/{name}-dark.svg" {attr}></picture>')
        return f'<img src="./{asset_dir}/{name}.svg" alt="{esc(alt)}" {attr}>'

    md = [header_comment(skin), one("hero", f"{m.name}, {m.role}"), ""]
    h = f'height="{btn_height}"'
    btns = [f'<a href="{esc(it["url"])}">{one(f"btn-{i}", it["label"], h)}</a>' for i, it in enumerate(m.contact)]
    if btns:
        md += ['<p align="center">', "  " + "&nbsp;\n  ".join(btns), "</p>", ""]
    md += [about_md(m.c), "", one("activity", "GitHub activity"), ""]
    if m.missions:
        md += [one("missions", "Projects"), ""]
        md += [f'<a href="{esc(mi["url"])}">{one(f"mission-{i}", mi["title"])}</a>'
               for i, mi in enumerate(m.missions, 1)]
        md.append("")
    if m.campaign and "campaign" in cards:
        md += [one("campaign", "Career"), ""]
    if m.achievements:
        md += [one("achievements", "Certifications"), ""]
        n = badge_cols or len(m.achievements)
        pct = f"{100 / n:.3f}".rstrip("0").rstrip(".") + "%"
        wattr = f'width="{pct}"'
        md.append("<p>" + "".join(f'<a href="{esc(a["url"])}">{one(f"badge-{i}", a["title"], wattr)}</a>'
                                  for i, a in enumerate(m.achievements, 1)) + "</p>")
        md.append("")
    if m.quests and "quests" in cards:
        md += [one("quests", "Roadmap"), ""]
    if m.inventory and "inventory" in cards:
        md += [one("inventory", "Skills"), ""]
    md += [one("footer", "Footer"), ""]
    if gallery:
        md += [gallery_line(m, skin), ""]
    return "\n".join(md)
