# README engine

This repo's `README.md` is generated from `skin.json` by `skin/build.py`. The design is **Showcase**.

Two ways to build it:

- **Offline (what's committed now):** `python skin/build.py --offline` builds every card from `skin.json`
  alone. No Actions, no token, no network.
- **Live:** `python skin/build.py` with a `GITHUB_TOKEN` also reads the public contribution calendar and
  adds the flat activity heatmap (contributions, active days, longest streak, busiest weekday). A daily
  GitHub Actions workflow can run this for free on a public repo, once the account's billing lock is cleared.

## Update it

Edit `skin.json`, then:

```bash
pip install fonttools brotli
python skin/build.py --offline
git add README.md assets/cards && git commit -m "Update README" && git push
```

## skin.json

| Field | Used for |
|---|---|
| `display_name`, `player.class`, `tagline` | Hero. `roles` is the typing line; `core_stack` is the chip row. |
| `impact` | The four scoreboard tiles: `value`, `label`, `source`. |
| `player.attributes` | `BASE` is shown as the location. |
| `about_short` | Intro paragraph (plain markdown, so search finds it). |
| `contact` | Buttons. `icon` is a Simple Icons slug, `glyph` a drawn mark (e.g. `globe`). |
| `inventory` | Toolkit groups; items take an optional `level`. |
| `missions` | Projects: `title`, `url`, `category`, `metric`, `metric_label`, `stack`, `status`. |
| `campaign` | Career, newest first: `when`, `title`, `org`, `status`. |
| `achievements` | Certifications, each linking to its credential. |

Fonts: Geist, Geist Mono (SIL OFL 1.1). Icons: Simple Icons (CC0).
