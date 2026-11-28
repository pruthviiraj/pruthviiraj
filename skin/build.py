#!/usr/bin/env python3
"""
Graphite & Brass README. Three designs, one data engine.

    python skin/build.py                    live data (needs GITHUB_TOKEN), design from skin.json
    python skin/build.py --sample           made-up data, no network
    python skin/build.py --design all --sample --out preview
                                            render every design into preview/<design>/

Designs: arcade · editorial · studio · instrument   (set "design" in skin.json)
"""
import argparse
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import core                                         # noqa: E402
from designs import arcade, editorial, instrument, studio   # noqa: E402

DESIGNS = {m.NAME: m for m in (arcade, editorial, studio, instrument)}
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
    ap.add_argument("--data", help="render from JSON saved with --save-data")
    ap.add_argument("--save-data", help="save the fetched data to this file")
    ap.add_argument("--design", help="arcade, editorial, studio, instrument or all (default: skin.json)")
    ap.add_argument("--out", help="output folder (default: repo root)")
    a = ap.parse_args()

    cfg = json.loads((ROOT / "skin.json").read_text(encoding="utf-8"))
    if a.sample:
        d = core.sample(cfg)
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

    choice = a.design or cfg.get("design", "studio")
    out = pathlib.Path(a.out).resolve() if a.out else ROOT
    if choice == "all":
        for name, mod in DESIGNS.items():
            write(mod, d, cfg, out / name)
    elif choice in DESIGNS:
        write(DESIGNS[choice], d, cfg, out)
    else:
        sys.exit(f"Unknown design '{choice}'. Pick one of: {', '.join(DESIGNS)}")


if __name__ == "__main__":
    main()
