# Project structure

Each submodule is one static web game: Three.js 0.165 and plain JavaScript, with no framework and no bundler.

## Build

`build.sh` / `build.ps1` joins the files in `src/` into one `index.html`. **Never edit `index.html`.**

```bash
./build.sh          # three.js from ./vendor (works offline)
./build.sh cdn      # three.js from jsDelivr
python3 -m http.server 8000
```

Serve the folder over HTTP: ES modules and video don't load from `file://`. On Windows, write files as UTF-8 without a BOM.

## `src/` files, in build order

| File | Holds |
| --- | --- |
| `a_head.html` | `<head>`, all CSS, HUD and panel markup, title screen. Loads `mds-bridge.js`. |
| `b_content.js` | `CONTENT`: every line of text, the stage names and poses, activity data, lessons, How to play lines and the Mission Check fallback. **All wording lives here.** |
| `c_world.js` | The 3D world from primitives: palette, prop kit, characters, anchors. |
| `d_engine.js` | Renderer, tweens, camera (`camTo`, `camSet`), dialogue (`say`), sound, the Teacher Link watch, `setStage`, the panel and the frame loop. |
| `e_flow.js` | Stages 1 to N, `teach()`, the progress bar, the finish buttons, dev jumps and `startGame`. |
| `f_*.js` | Poses (`POSES`, `goPose`), the submodule's activities and its world state setters. |
| `g_mission_check.js` | The shared Mission Check. It reads `submodule.json`. Copy it unchanged. |

## Dev mode

| URL | Does |
| --- | --- |
| `?dev` | Shows the stage-jump and camera pose menus. |
| `?dev#stage-N` | Jumps to stage N. Skipped activities are filled in as done. |
| `?dev#pose-NAME` | Opens on a camera pose. |
| `#dev`, `#dev-stage-N` | The same, where a query string can't be passed (for example in artifact viewers). |

Jumps are flagged `dev_jump: true`. Students never see these menus.

## Sound

A tiny built-in synth (no audio files): `sfx.click`, `good`, `bad`, `up`, `holo`, `lock`. A sound toggle in the HUD mutes it, along with the videos.

## Each submodule's `CLAUDE.md`

Write one per submodule. It covers:

- one paragraph on what the student does;
- the stage list;
- build and run, and the `src/` table;
- world state and poses;
- the platform rules (do not break);
- its open items.

Point to this skill for everything shared.

## Before handing over

- [ ] It builds, and plays every stage to a Mission Check pass with `?dev`.
- [ ] There are no console errors at 1894×816, 1280×800 and 375×812.
- [ ] Every pose has a screenshot at all three sizes.
- [ ] `host-example.html` shows the events in the right order.
- [ ] DRAFT wording and open items are listed for review.
- [ ] Nothing is published without the owner's OK.
