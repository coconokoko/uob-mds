# Palettes, light and sky

Exact values for every palette live in [planet-style.html](../assets/planet-style.html): `DEF` holds the colours and `META` the light and flower colours. Copy values from there rather than picking by eye.

## Palettes

| Group | Palettes (`key`) |
| --- | --- |
| Curated | Relief Map (`relief`, the default), Museum Diorama (`museum`), Porcelain (`porcelain`), Golden Hour (`golden`), Harbour Navy (`navy`) |
| Art styles | Realistic, Cartoon, Muted, Dramatic, Calm, Alien, Vintage film (`vintage`) |

## Colour keys, with Relief Map values

| Part | Keys |
| --- | --- |
| Water | `waterC` #2f7fc4, `waterR` #6fb4e8, `foam` #ffffff |
| Grassland | `grassLo` #5f9e48, `grassHi` #a9cf6a, `grassCliffLo` #b0704a, `grassCliffHi` #e0a16e |
| Sand | `sandLo` #e9c98c, `sandHi` #f8e6b8, `sandCliffLo` #cf9d5f, `sandCliffHi` #eec58d |
| Stone | `stoneLo` #8e98a6, `stoneHi` #d3dae3, `stoneCliffLo` #5f6b7b, `stoneCliffHi` #95a1b0 |
| Trees and bushes | `treeLo` #2f7a3a, `treeHi` #6fb24a, `trunk` #6b4430, `bushLo` #3f8a3f, `bushHi` #8cc457, `rock` #a26b4e |
| Buildings | `wallLo` #e9e4da, `wallHi` #ffffff, `roof` #c8462e, `win` #2c3a52, `chimney` #b9b2a8 |
| Clouds | `cloudLo` #d9e2ec, `cloudHi` #ffffff |
| Sky | `sky1` #0c1424, `sky2` #163a5e, `sky3` #3b2a66, `sky4` #0f4550 |
| Atmosphere | `bg` #0e1626 (haze), `glow` (air; worked out from `waterR` and `sky3`) |

`DEF` also contains `shallow`, `bladeLo` and `bladeHi`. These are leftovers with no visible effect: the shallow-water band was removed, and grass takes its colour from the ground.

## Light

Each palette sets the sun colour, sun intensity (`si`), fill intensity (`amb`), fill tint (`ambC`) and flower colours. Relief Map: sun #fff4e2 at 1.15, fill #eef1ff at 2.0, flowers #ffffff, #ffc83a and #4d8ff0.

Default settings, shared by all palettes:

| Setting | Default | What it does |
| --- | --- | --- |
| Sun, front to side | 38° | 0° lights from the camera, 90° from the side |
| Sun, clock position | 10:30 | Where the light comes from around the planet |
| Edge hardness | 70% | Width of the light-to-shadow blend, and the blur of cast shadows |
| Strength | 100% | Lower values move sun into fill, so lit faces keep their brightness |
| Amount in shade | 50% | Where the edge sits on each form |
| Shadow tint | none | Recolours shaded areas only |
| Haze | 0% to 100% | Where haze starts and is full, as a percentage of the planet's width |
| Air strength, thickness | 100%, 100% | The halo around the planet |

## Sky presets

A preset changes only the four sky colours. "Night space" restores the palette's own sky.

| Preset | `sky1` | `sky2` | `sky3` | `sky4` |
| --- | --- | --- | --- | --- |
| Dreamy dawn | #f3c4c6 | #c4b6ea | #ffe0c2 | #a8c6ef |
| Cotton candy | #cde4ff | #f6c3dd | #e2d2ff | #fff0f5 |
| Golden hour | #ffd3a1 | #f2a59f | #ffe9b6 | #c7a6de |
| Pastel day | #bde1ff | #d4f2ea | #f3f6ff | #c1c7ff |
| Lilac haze | #d7c6f4 | #f2d1e6 | #b8d2f1 | #eee5ff |

## Sharing a palette

In the sandbox, edit under **Colours**, then press **Copy colours**. It exports `{ "palette": "...", "colours": {...} }` as JSON. Edits are saved only in your own browser until someone copies them into `DEF`.
