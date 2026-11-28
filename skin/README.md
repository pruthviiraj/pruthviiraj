# README engine · setup

This repo's README is generated. Seven designs share one live-data engine. `skins/` shows the four full-portfolio skins (Query Run, SQL Console, Report, Blueprint) rendered with the same data; `python skin/build.py --gallery` rebuilds them. Pick one with `"design"` in `skin.json`:

| `design` | Look | Type |
|---|---|---|
| `console` | SQL Console: a psql session, each section a query and its result set. | Geist Mono |
| `report` | Report: a BI report page with KPI cards, charts, a career Gantt chart and a skill matrix. | Inter |
| `blueprint` | Blueprint: an engineering drawing with a title block, parts list, revision history and inspection stamps. | Barlow Condensed, Space Mono |
| `arcade` | **Current.** "Query Run": the contribution grid as a game level, HUD, player card, missions, quest log, inventory. | Press Start 2P, Geist |
| `editorial` | Magazine cover and typeset inside pages. Hairlines, no boxes. | Bodoni Moda, Inter |
| `studio` | Product-launch page: spotlight hero, bento stats, 2-up project cards. | Geist, Geist Mono |
| `instrument` | Hardware panel: LED dot-matrix screen, readouts, keycaps. | Doto, Geist |

Editorial, Studio and Instrument ship light and dark versions of every card. Arcade is a game screen, so it stays dark in both themes.

## Install (about 5 minutes)

1. Edit `skin.json` in the repo root (fields below) and push to `main`.
2. Open **Actions → Refresh README → Run workflow** once. After that it runs every morning.

The first run replaces the sample cards with your avatar, contribution calendar, stars, followers, languages and pinned repos.

## skin.json

| Field | What it does |
|---|---|
| `design` | `arcade`, `editorial`, `studio` or `instrument`. |
| `missions`, `quests`, `inventory`, `powerups`, `player`, `hud` | Full-portfolio skins (`powerups` and `hud` are Arcade only): featured projects, now-playing list, grouped toolkit, the six chips on the game card, the player card and the four HUD tiles (`score`, `streak`, `best`, `active`, `repos`, `stars`, `followers`). |
| `campaign`, `achievements`, `achievements_next` | Full-portfolio skins: career stages (newest first; `status` cleared / in progress; `start`/`end` as `YYYY-MM` for the Report Gantt chart), certification badges (each links to its credential), and the next one in the queue. Inventory items take an optional `level`: `advanced`, `intermediate` or `learning`. |
| `username` | Leave blank in Actions (it uses the repo owner). Set it to build locally. |
| `display_name` | Overrides your GitHub name. Blank = GitHub name. |
| `role`, `focus` | e.g. `Data Engineer`, `Analytics & BI`. |
| `tagline` | One sentence under your name. Blank = your GitHub bio. |
| `status` | e.g. `Open to new roles`. Blank hides it. |
| `avatar_style` | `auto` (Editorial goes black and white, others stay in colour), `mono` or `natural`. |
| `about` | Plain text under the buttons. GitHub search and recruiters' Ctrl+F find it, so bold your keywords. |
| `contact` | Links/buttons. The first is the main call to action. `icon` is a [Simple Icons](https://simpleicons.org) slug. |
| `projects` | `source`: `pinned` (falls back to most-starred) or `stars`. `count`: 2, 4 or 6 suit Studio's grid best. |
| `stack` | Groups of tools. 82 icons are bundled in `skin/icons/`. Others download on the next Action run. |
| `footer`, `show_views` | Footer line, and an optional third-party profile-view counter (off by default). |

## Private contributions

The default token sees public activity only. To include private work:
1. Turn on **Settings → Public profile → Include private contributions on my profile**.
2. Create a classic personal access token with the `read:user` scope.
3. Add it to the repo as an Actions secret named `README_TOKEN`.

## Build locally

```bash
pip install fonttools brotli
python skin/build.py --sample                              # current design, made-up data
python skin/build.py --design all --sample --out preview   # all three into preview/
```

Without `--sample`, set `username` in `skin.json` and a `GITHUB_TOKEN` environment variable.

Fonts are SIL OFL 1.1 (Bodoni Moda, Inter, Geist, Doto). Icons are Simple Icons, CC0.
