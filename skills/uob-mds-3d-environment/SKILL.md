---
name: uob-mds-3d-environment
description: 3D art direction and environment modelling for the educational 3D web games (low-poly planet style, palettes, terrain, water, grass, trees, buildings, clouds, sky, lighting, haze). Use when building, changing or reviewing models, scenery, colours, materials or lighting in a module's world.
---

# 3D environment

**Owner:** 3D modelling team. **Look:** a flat low-poly diorama planet floating in space, with soft toon light and clear colours.

The source of truth is [assets/planet-style.html](assets/planet-style.html), a sandbox planet with a control for every style setting. If this text and the page disagree, the page wins. How to open it: [technical.md](references/technical.md).

The style is applied in the [main planet prototype](assets/main-planet-prototype/index.html): a barren stone planet that turns green as five modules are built. It is a visual prototype. For style settings, the sandbox still decides.

## Core rules (always)

1. **Flat low-poly.** Polygons are expected; shading is flat per face.
2. **Soft toon light.** One sun plus a fill light, with a soft ramp between light and shadow. No hard 2-tone or 3-tone steps.
3. **The sun is fixed relative to the camera**, so the lit side always reads well. No day/night cycle: mood comes from the palette and the sky preset.
4. **Clear colours, never dusty.** Take every colour from the palette by its key. No tone mapping, so colours appear exactly as picked.
5. **Low → high gradients.** Terrain, walls, canopies, bushes and clouds each run from a `Lo` to a `Hi` colour by height. Roofs are flat-coloured.
6. **Grass matches its ground.** The base is the ground colour under the blade; the tip is brighter at the same hue and saturation. Never mix toward white.
7. **Atmosphere is one system:** distance haze plus a shell of air. Never add a separate rim glow.
8. **Don't bring back what was tried and removed.** See the list in art-direction.

## Which reference to read

| Task | Read |
| --- | --- |
| Building or reviewing terrain, water, grass, trees, buildings, clouds or sky | [art-direction.md](references/art-direction.md) |
| Choosing or editing colours, light or sky presets | [palettes.md](references/palettes.md) |
| Reusing the shaders and geometry, or editing the sandbox | [technical.md](references/technical.md) |
| Working on the main planet, its five modules or their build animations | [main-planet-prototype/README.md](assets/main-planet-prototype/README.md) |

## With the game standards

`uob-mds-standards` still decides how a world behaves: one world per module, named anchors, state setters, directed camera, reduced motion and the performance target (references/world-and-modules.md and camera.md). This skill decides how it looks.

## Not decided yet

Ask the 3D team and game design before assuming an answer:

- **Existing worlds.** Whether the lighthouse room (Module 1) and the island shoreline (Modules 4 and 5) are restyled or moved onto the planet.
- **Interiors.** The style covers outdoor scenery only.
- **Characters and props.** Bunny, NPCs and activity objects are not covered. Follow the art style notes in world-and-modules.
- **One palette per module, or one for the whole game.** Relief Map is the sandbox default.
- **Phone settings.** The sandbox is a style study and is not tuned to the game's performance target. See technical.
