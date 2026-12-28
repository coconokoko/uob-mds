# One world per module

Each module has one 3D world, and every submodule in that module reuses it. The world carries the story: what the student fixes in one submodule is still fixed when the next one opens.

| Module (My Digital Space) | World | What changes across submodules |
| --- | --- | --- |
| 1 | Lighthouse control room | 1.1 lights the room and upgrades three stations. 1.2 opens on that finished room and secures it. The beacon switches on at the start of 2.1. |
| 4 and 5 | Island shoreline with a bunny settlement and a construction site | The bridge grows: 3 of 8 segments in 4.1 and 4.2, 4 in 4.3, finished in 5.1. 5.1 adds new places on the same map. |

## Rules

1. **Start from the last submodule.** A new submodule copies the previous submodule's folder (engine, world, bridge, Mission Check) and changes only the stages, activities and manifest.
2. **Open on the world as the last submodule left it.** Write a `prevMission()` (or set the progress at start, such as `setBridgeProgress(n)`) so the opening matches the previous ending.
3. **Progress is shown in the world, not in a menu.** Use named state setters such as `setBridgeProgress(n)`, `SEC.set(key, 'lock' | 'ok')` and `stationUpgrade(i)`. Each submodule moves the state forward.
4. **Build pieces you can switch on one at a time.** Anything that grows across submodules (a bridge, a building, lights) is made of segments or states from the start.
5. **Keep named anchors.** Hotspots, NPC spots and zones are named points in `WORLD.anchors`, so activities and cameras refer to names, not numbers.
6. **The first submodule leads.** The first submodule of each module (1.1, 4.1) owns the shared world, models, engine, dialogue box, activity kit, Mission Check and progress bar. The other submodules follow it:
   - When the lead changes a shared file, it tells every follower which files changed.
   - Each follower's `CLAUDE.md` names the lead files it copies and the version they came from. Before any work, it checks the lead for newer changes.
   - Followers never edit the lead's folder. They copy changes forward.
7. **Student data does not carry over yet.** The bridge sends only status and scores, so later submodules show fixed sample data for earlier work. See [integration.md](integration.md) §7.

## Art style

- Flat-shaded low-poly in the spirit of Google Interland: simple primitives, one limited palette (`PAL`), no textures except labels drawn on a canvas.
- Characters reuse one guide mesh, with a tint and one accessory per NPC (a hard hat, a scarf, glasses).
- A light idle motion everywhere (bob, blink, water, sway) keeps the world alive. Reduced motion turns it off.

## Performance

- Merge static scenery into one mesh per material (`bakeStatic`). Mark anything that moves or redraws `userData.live` before the merge.
- Target: about 200 draw calls or fewer and about 120k triangles or fewer on wide shots, shadow pass included.
- Check `renderStats` in the dev console after adding props.
