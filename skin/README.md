# README engine

This repo's `README.md` is generated. Edit `skin.json`, not the README.

`skin/build.py` reads `skin.json` and live data from the GitHub API, then draws every card as SVG into
`assets/cards/`. With `--gallery` it also renders each skin into `skins/<name>/`, with an index at
`skins/README.md`. `.github/workflows/readme-skin.yml` runs `python skin/build.py --gallery` every
morning, and whenever `skin.json` or `skin/` changes.

## Skins

| `design` | Look |
|---|---|
| `midnight` | Minimal. Deep navy-black, a soft cobalt and peach glow behind frosted glass. Geist. |
| `ivory` | Minimal. Warm paper, sand and sage light, Instrument Serif for the name and numbers. |
| `obsidian` | Minimal. True black, metallic type, one thin coloured edge light. Geist. |
| `arcade` | Playful. "Query Run": a pixel ship flies the real contribution grid. Press Start 2P. |

Each minimal finish has a light and a dark variant and follows the visitor's GitHub theme.

## skin.json

| Field | Used for |
|---|---|
| `design` | The skin used for the profile README. |
| `display_name`, `role`, `tagline`, `status`, `now` | Hero card. `now` is the small "Now" line. |
| `player.class`, `player.tagline`, `player.attributes` | Role line, tagline and the XP / EDU / BASE facts. |
| `about_short` | The intro paragraph in the minimal skins (`about` is used by Arcade). Plain markdown, so search finds it. |
| `contact` | Buttons. The first is the primary. `icon` is a Simple Icons slug, or `pixel: "doc"` for a document mark. |
| `missions` | Projects: `title`, `url`, `repo` (for live stars), `category`, `metric`, `metric_label`, `summary`, `stack`, `status`. The first one is the wide feature card. |
| `campaign` | Experience, newest first: `when`, `title`, `org`, `status`, `start`/`end` as `YYYY-MM`. |
| `achievements`, `achievements_next` | Certifications, each linking to its credential, and the next one planned. |
| `inventory` | Toolkit groups. Items take an optional `level`: `advanced`, `intermediate` or `learning`. |
| `quests`, `powerups`, `hud`, `game_*` | Arcade only. |

## Private contributions

The workflow's default token sees public activity only. To include private work, turn on
**Settings → Public profile → Include private contributions on my profile**, create a classic token
with `read:user`, and save it as an Actions secret named `README_TOKEN`.

## Build locally

```bash
pip install fonttools brotli
GITHUB_TOKEN=... python skin/build.py --gallery
```

Fonts: Geist, Geist Mono, Instrument Serif, Press Start 2P (SIL OFL 1.1). Icons: Simple Icons (CC0).
