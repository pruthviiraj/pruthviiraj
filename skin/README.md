# README engine

This repo's `README.md` is generated from `skin.json` by `skin/build.py`. The design is **Showcase**.

Two ways it gets built:

- **Daily, automatically:** `.github/workflows/readme-skin.yml` runs `python skin/build.py` once a day and
  whenever `skin.json` or `skin/` changes on `main`. It's free on a public repo. It reads the public
  contribution calendar and adds the flat activity heatmap (contributions, active days, longest streak,
  busiest weekday). Every other number comes from `skin.json`. If a run fails, nothing is committed and
  the README keeps its last good version.
- **By hand, offline:** `python skin/build.py --offline` builds every card except the heatmap from
  `skin.json` alone. No token, no network.

## Update it

Edit `skin.json` and push to `main`; the workflow rebuilds the cards. Or by hand, offline:

```bash
pip install fonttools brotli
python skin/build.py --offline
git add README.md assets/cards && git commit -m "Update README" && git push
```

## skin.json

| Field | Used for |
|---|---|
| `display_name`, `player.class`, `tagline` | Hero. `roles` is the typing line; `core_stack` is the chip row. |
| `impact` | The four scoreboard tiles: `value`, `label`, `source`. Optional: `viz` (a small chart: `{"ring": 0.98}`, `{"bars": [1, 0.8]}` or `{"dots": 20}`), `suffix` (e.g. `/ 4.0`) and `accent` (`yellow` highlights the tile). |
| `player.attributes` | `BASE` is shown as the location. |
| `about_short` | The About card. `**bold**` words are highlighted; the closing "Open to … roles" sentence is shown as pills from `roles` instead. The full text is also the image's alt text. |
| `contact` | Buttons. `icon` is a Simple Icons slug, `glyph` a drawn mark (e.g. `globe`). |
| `inventory` | Toolkit groups; items take an optional `level`. |
| `missions` | Projects: `title`, `url`, `category`, `metric`, `metric_label`, `stack`, `status`. |
| `campaign` | Career, newest first: `when`, `title`, `org`, `status`. |
| `achievements` | Certifications, each linking to its credential. |

Fonts: Inter, Geist Mono (SIL OFL 1.1). Icons: Simple Icons (CC0).
