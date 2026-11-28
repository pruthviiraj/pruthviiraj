# README engine

This repo's `README.md` is generated from `skin.json` by `skin/build.py`. The current design is
**Showcase**, and it's fully static: every number comes from `skin.json`, so it needs no GitHub Actions,
no API token and no third-party stats service. GitHub's own contribution graph appears under the README
on the profile page.

## Update it

```bash
pip install fonttools brotli
python skin/build.py --offline
git add README.md assets/cards && git commit -m "Update README" && git push
```

## skin.json

| Field | Used for |
|---|---|
| `display_name`, `role`, `tagline`, `status` | Hero. `roles` is the typing line; `core_stack` is the chip row. |
| `impact` | The four scoreboard tiles: `value`, `label`, `source`. |
| `player.attributes` | `BASE` is shown as the location. |
| `about_short` | Intro paragraph (plain markdown, so search finds it). |
| `contact` | Buttons. `icon` is a Simple Icons slug, `glyph` a drawn mark (e.g. `globe`). |
| `inventory` | Toolkit groups; items take an optional `level`. |
| `missions` | Projects: `title`, `url`, `category`, `metric`, `metric_label`, `stack`, `status`. |
| `campaign` | Career, newest first: `when`, `title`, `org`, `status`. |
| `achievements` | Certifications, each linking to its credential. |

Fonts: Geist, Geist Mono (SIL OFL 1.1). Icons: Simple Icons (CC0).
