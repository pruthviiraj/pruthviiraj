#!/usr/bin/env python3
"""
Graphite & Brass README. Three designs, one data engine.

    python skin/build.py                    live data (needs GITHUB_TOKEN), design from skin.json
    python skin/build.py --sample           made-up data, no network
    python skin/build.py --design all --sample --out preview
                                            render every design into preview/<design>/

Designs: midnight · ivory · obsidian · arcade   (set "design" in skin.json)
"""
import argparse
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import core                                         # noqa: E402
from content import GALLERY                                  # noqa: E402
from designs import arcade, minimal, showcase                # noqa: E402

DESIGNS = {m.NAME: m for m in (showcase, minimal.midnight, minimal.ivory, minimal.obsidian, arcade)}
BLURBS = {
    "showcase": "Showcase. Animated dark cards with real charts: typing roles, stats ring, language donut, activity chart, 3D calendar, timeline, radar.",
    "midnight": "Minimal. Deep navy-black, a soft cobalt and peach glow behind frosted glass.",
    "ivory": "Minimal. Warm paper, gentle sand and sage light, a serif for the name and numbers.",
    "obsidian": "Minimal. True black, metallic type, one thin colored edge light.",
    "arcade": "Playful. A game screen where a pixel ship flies the real contribution grid.",
}
ROOT = core.SKIN.parent


def write(module, d, cfg, out):
    assets, md = module.build(d, cfg)
    adir = out / getattr(module, "ASSET_DIR", "assets")
    adir.mkdir(parents=True, exist_ok=True)
    for f in adir.glob("*.svg"):          # only generated cards; other files in assets/ are left alone
        f.unlink()
    for name, themes in assets.items():
        for th, svg in themes.items():
            (adir / (f"{name}-{th}.svg" if th else f"{name}.svg")).write_text(svg, encoding="utf-8")
    (out / "README.md").write_text(md, encoding="utf-8")
    kb = sum(f.stat().st_size for f in adir.glob("*.svg")) / 1024
    print(f"  {module.NAME:11s} -> {out}  ({len(list(adir.glob('*.svg')))} SVGs, {kb:.0f} KB)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true", help="made-up data, no network")
    ap.add_argument("--offline", action="store_true", help="no network; for skins that use only skin.json (showcase)")
    ap.add_argument("--data", help="render from JSON saved with --save-data")
    ap.add_argument("--save-data", help="save the fetched data to this file")
    ap.add_argument("--design", help="midnight, ivory, obsidian, arcade or all (default: skin.json)")
    ap.add_argument("--out", help="output folder (default: repo root)")
    ap.add_argument("--gallery", action="store_true", help="also render every gallery skin into skins/<name>/")
    a = ap.parse_args()

    cfg = json.loads((ROOT / "skin.json").read_text(encoding="utf-8"))
    if a.sample or a.offline:
        d = core.sample(cfg)
        d["offline"] = a.offline
    elif a.data:
        d = json.loads(pathlib.Path(a.data).read_text())
    else:
        login = cfg.get("username") or os.environ.get("GITHUB_REPOSITORY_OWNER")
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not login or not token:
            sys.exit("Set 'username' in skin.json (or run in GitHub Actions) and GITHUB_TOKEN, or use --sample.")
        print(f"Fetching @{login} …")
        d = core.fetch(login, token, cfg)
    if a.save_data:
        pathlib.Path(a.save_data).write_text(json.dumps(d))

    choice = a.design or cfg.get("design", "arcade")
    out = pathlib.Path(a.out).resolve() if a.out else ROOT
    if choice == "all":
        for name, mod in DESIGNS.items():
            write(mod, d, cfg, out / name)
    elif choice in DESIGNS:
        write(DESIGNS[choice], d, cfg, out)
    else:
        sys.exit(f"Unknown design '{choice}'. Pick one of: {', '.join(DESIGNS)}")
    if a.gallery:
        gallery(d, cfg, out / "skins", choice)


def gallery(d, cfg, out, current):
    """Every gallery skin rendered with the same data, plus an index page."""
    rows = ["# README skins", "",
            "Same portfolio, same live data, different skins. The profile README uses "
            f"**{dict(GALLERY).get(current, current)}**; switch it with `\"design\"` in `skin.json`. "
            "Every skin is regenerated daily by the Refresh README workflow.", ""]
    for key, label in GALLERY:
        mod = DESIGNS[key]
        write(mod, d, cfg, out / key)
        adir = getattr(mod, "ASSET_DIR", "assets")
        themed = (out / key / adir / "hero-dark.svg").exists()
        if themed:
            pic = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./{key}/{adir}/hero-dark.svg">'
                   f'<source media="(prefers-color-scheme: light)" srcset="./{key}/{adir}/hero-light.svg">'
                   f'<img src="./{key}/{adir}/hero-dark.svg" alt="{label}" width="100%"></picture>')
        else:
            pic = f'<img src="./{key}/{adir}/{"game" if key == "arcade" else "hero"}.svg" alt="{label}" width="100%">'
        tag = "  · *current*" if key == current else ""
        rows += [f"## {label}{tag}", "", BLURBS.get(key, ""), "", f'<a href="./{key}">{pic}</a>', "",
                 f"[Open the full {label} README →](./{key})  ·  set `\"design\": \"{key}\"`", ""]
    (out / "README.md").write_text("\n".join(rows), encoding="utf-8")
    print(f"  gallery     -> {out}/README.md")


if __name__ == "__main__":
    main()
