# Technical notes

## Open the sandbox

[planet-style.html](../assets/planet-style.html) is one self-contained page. It loads three.js from jsDelivr, so it needs an internet connection. Serve the `assets` folder over HTTP and allow about 20 s for the planet to build:

```bash
python3 -m http.server 8000     # or: npx serve .
```

Views: Overview, Close-up and Walk (WASD or arrows, Shift to run, drag to look, scroll to rise, Esc to leave). These free controls are for studying the style only. In the games the player never steers the camera.

## Using it in a game

- **three.js versions differ.** The sandbox is pinned to 0.160.0; the games use 0.165. The materials patch three.js shader chunks by name (`<lights_fragment_end>`, `<color_fragment>`, `<begin_vertex>`, `<colorspace_fragment>` and others), so re-check every `onBeforeCompile` patch when moving one across.
- **Performance: do not copy the sandbox settings as they are.** It draws about 688k triangles in 68 draw calls per frame, shadow pass included (measured 2026-12-28, Close-up and Walk). The game target is about 120k triangles and 200 draw calls (`uob-mds-standards`, references/world-and-modules.md), so the triangles must come down to about a sixth. Start with terrain detail, prop count, grass count and what casts shadows, then check with `renderStats`.
- **The main planet prototype is also over the target.** Fully built (stage 5) it makes about 1,750 draw calls and 420k triangles per frame, shadows and bloom included (measured 2026-12-28). Draw calls are the bigger problem: merge the module models by material (`bakeStatic`) before using it in a game.
- **Reduced motion:** the sandbox does not handle it. In a game, stop the grass sway, foam, clouds, birds and sky swirl.
- **Text and labels** follow the game standards, not the sandbox's panel. The panel is a tool, not a UI style.

## How it is built

| Part | Method |
| --- | --- |
| Planet | Radius `R = 12`; icosphere detail 56; biome per face. The land shader adds the height gradient (`aT`, `aB`, `aCl` attributes, `LU` uniforms). |
| Toon ramp | `GS`, a 128 px `smoothstep` gradient map on `MeshToonMaterial`. |
| Water | Icosphere with an `aD` attribute: the distance to the shore. A coarser copy gives the polygon edge. |
| Grass | One `InstancedMesh` of up to 9,000 blades, with a per-instance `aGT` (ground height, for colour). |
| Props | Trees, bushes, houses and rocks merged into one vertex-coloured mesh. |
| Shadows | PCF shadow map up to 4096. The shadow box follows the view and is sized to what's on screen. |
| Shadow tint | Injected into every `MeshToonMaterial`; scales indirect light only where direct light is weak. |
| Tone mapping | None, so palette colours appear exactly as picked. |

## Editing the sandbox

1. Keep it a single HTML file, with no build step, bundler or framework.
2. Keep three.js pinned to 0.160.0.
3. Don't rename the localStorage keys without a migration: `planet-style-colours-v3`, `planet-style-light-v1`, `planet-style-menu-min`. Wrap every read and write in `try/catch`.
4. Keep the comments that explain why a value is what it is.
5. Check every change in Overview, Close-up and Walk, with no console errors. Headless: Playwright Chromium with `--use-gl=swiftshader --enable-webgl --ignore-gpu-blocklist`.
6. One logical change per commit, named `<area>: <what changed>`, for example `shadows: add tint control`.
7. If the change alters a rule or a default, update the matching reference file in the same commit.
