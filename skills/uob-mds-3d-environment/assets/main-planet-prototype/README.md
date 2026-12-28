# My Digital Space 2027 — prototype

An interactive 3D prototype for "2027 UOB My Digital Space". A tiny low-poly planet floats in space beside a mission panel. The visitor builds five modules one by one; each build plays a staged construction animation, and the barren stone world turns green and bright as it recovers.

Modules, in order:
1. **Guardian Lighthouse**
2. **AI Satellite**
3. **Creative Beacon** — a seed grows into a beacon tree
4. **Innovation Factory**
5. **Future Orbital Ring** — the launch base and rocket

Everything is in one self-contained file, `index.html` (markup, CSS and one `<script type="module">`). There is no build step and no package.json.

## Running locally

three.js r160 (with the post-processing add-ons) loads from jsDelivr through an import map, and the Inter font from Google Fonts, so the page needs an internet connection. Serve the folder over HTTP:

```sh
npx serve .            # or: python3 -m http.server 8000
```

## What's on screen

- **Planet view** (left, ~70%): drag to orbit, scroll to zoom. Stage badge top-left, **Style** button under it, **Explore in first person** top-right.
- **Mission panel** (right): World progress (Start, 01–05), the next module's description, **Back** / **Activate**, and Reset experience. Stacks under the planet below 900 px wide.
- **First person**: W/↑ walk, S/↓ back, A/D or ←/→ turn, drag to look, Shift to run, Esc to exit; on-screen arrow pad on touch.
- **Style drawer**: palette, sky presets, sun position, haze, toggles (grass, shadows, drifting clouds), foam options (lapping, double line, polygon edge, motion) and a full colour editor with Copy / Paste / Reset.

---

## Rules for working on this repo

These apply to people and to Claude Code alike.

1. **Keep it a single HTML file.** Don't split into modules, add a bundler, or introduce a framework unless that is the task.
2. **Keep three.js pinned at `0.160.0`** (`https://cdn.jsdelivr.net/npm/three@0.160.0/`). Shader patches rely on r160 chunk names (`<lights_fragment_end>`, `<colorspace_fragment>`, `<begin_vertex>`, …).
3. **Don't rename localStorage keys** without a migration: `mds-style-colours-v1` (colours per palette) and `mds-style-light-v1` (sun, haze, palette). Wrap storage access in `try/catch`.
4. **Keep the stage flow intact**: stages 0–5, each module's build animation, Back, Reset, region camera shots and first person must keep working after any change.
5. **Comments explain intent**. Keep them when editing.
6. **Check every change**: load with no console errors, step through stages 0 → 5 with the World progress control, play at least one build animation, try first person and open the Style drawer. Headless option: Playwright Chromium with `--use-gl=swiftshader --enable-webgl --ignore-gpu-blocklist`, wait for the "Loading your digital world…" message to disappear.
7. **Git**: one logical change per commit, e.g. `style: add shadow controls to the drawer`.

---

## How the code is organised (top to bottom in the script)

1. **Utilities**: `V`, `dir(lat,lon)`, `rng(seed)`.
2. **Style block** (from the planet style study): palette tables `DEF` / `META` / `PN` / `CSCH`, colour storage (`COL`, `save`), noise (`vn3`, `fbm3`, `sstep`), geometry helpers, oak and bush builders (`sOak`, `sBush`, `limb`, `frustum`), the soft toon ramp `GS`, style settings `ST`.
3. **Scene**: renderer (no tone mapping, PCF shadows), camera, OrbitControls, sun / fill (`amb`) lights, fog, the **sky dome** (`skyBox`, four-colour swirl + stars) and the **atmosphere shell** (`atmo`), bloom composer.
4. **Planet**: relaxed Voronoi land cells around sea level `SEA = 6`, cell types `bed / cliff / beach / top`, six zones that recover one by one (`zoneOf`, `zoneDn`, `zb[]`). Terrain colours come from `terrainColours(P)` (`c0` barren = stone, `c1` recovered = grass / cliff / sand, both with a per-vertex height gradient) and are blended per zone in `paint()`.
5. **Water**: the old ocean mesh is hidden; `buildWater()` makes the styled water (`aD` = distance to shore, foam line, double line, polygon edge).
6. **Trees** (`tree()` → oak or bush, rebuilt by `recolourTrees()` on palette change) and **grass blades** (`blades`, instanced, growing in with their zone via `uZ` / `aZ` / `aDn`).
7. **Module models and build animations** (lighthouse, satellite, beacon tree, bridge, factory, rocket, mascots, shield).
8. **Clouds**: storm clouds over unbuilt regions (clear as you build) and drifting white block clouds (`dClouds`, count grows with `stageF`).
9. **Light by stage**: `applyLight()`, `lightTo()`, `lightNow()` — fill and sun rise from dim to the palette's values as the world recovers; haze is thicker early on.
10. **Camera shots, stage control, first person, render loop** (sun follows the camera, shadow box follows the view, sky parallax in `skyFollow()`).
11. **Style drawer**: `applyLive()`, `dress()`, palette / sky / slider / toggle handlers, Copy and Paste colours.

---

## Art direction (the rules of the look)

- **Flat low-poly diorama planet in space.** Flat shading per face; polygons are expected.
- **Soft toon light**: one sun plus a fill light, with a soft light-to-shadow ramp (`GS`). No hard 2- or 3-tone ramps. The **sun is fixed relative to the camera** (front-to-side angle + clock position).
- **No day/night cycle.** The world brightens by stage instead.
- **Terrain**: barren regions use the **stone** colours; when a region is built the colour sweeps out from its centre to **grass, cliff and sand** colours. Every biome has a low → high **height gradient**, seamless per vertex.
- **Water**: gradient from the centre of view outward; shore **foam line** with lapping, an outward **double line** that breaks into shrinking pieces, optional **polygon edge**. No shallow band, wash, glints or whitecaps.
- **Grass**: thin **rounded strokes**, straight, **sway left and right**, face the camera. Base = **the ground colour under the blade**, tip = **brighter value at the same hue and saturation** (never toward white). Clumps around trees plus open fields; clump edges shorter.
- **Trees**: **oak only** (plus cuboid bushes). Flared root collar, trunk tapering wide → slim, **at most two branches**, each well under half the trunk's width; no twigs. Canopy = squashed blocks with a low → high gradient.
- **Clouds**: **solid puffy rounded blocks**, one colour mass, drifting along latitude; appear and fade almost imperceptibly (14 s fade, full opacity at 20%, then keep growing). **Mostly over water and big there; few and small over land.** Dark storm clouds over unbuilt regions use the same block shape.
- **Sky**: slow four-colour swirl with stars that fade on bright skies. Presets: Your colours, Night space, Dreamy dawn, Cotton candy, Golden hour, Pastel day, Lilac haze. **Parallax**: the sky follows two-thirds of the camera orbit and a third of the planet's turn, so it drifts slower than the planet.
- **Atmosphere** is one system: distance **haze** tints land and objects toward the haze colour (`bg`), and a thin **air shell** with density falling by height produces the halo (`glow`), using the same distance scale. No separate rim glow.
- Module buildings, mascots, the shield and other narrative pieces keep their own models and colours but share the soft lighting.

## Palettes and colour keys

`DEF` holds colours per palette, `META` the sun colour, sun intensity `si`, fill `amb` and fill tint `ambC`. Curated: Relief Map (default), Museum Diorama, Porcelain, Golden Hour, Harbour Navy. Art styles: Realistic, Cartoon, Muted, Dramatic, Calm, Alien, Vintage film.

Keys: `grassLo/Hi`, `grassCliffLo/Hi`, `sandLo/Hi`, `sandCliffLo/Hi`, `stoneLo/Hi`, `stoneCliffLo/Hi`, `waterC`, `waterR`, `foam`, `treeLo/Hi`, `trunk`, `bushLo/Hi`, `rock`, `cloudLo/Hi`, `sky1`–`sky4`, `glow` (air), `bg` (haze).

Copy / Paste colours use `{ "palette": "...", "colours": {...} }`, the same format as the planet style study's Copy colours.

## Known next steps

- The Style drawer doesn't yet have the style study's newer controls: sun colour and brightness, fill colour and brightness, shadow edge hardness / strength / amount / tint, haze colour, air colour, air glow strength and air thickness.
- The beacon tree's canopy, the factory, rocket and shield still use their original prototype colours.
- In first person the grass looks tall because the eye height is only slightly above the blades.
