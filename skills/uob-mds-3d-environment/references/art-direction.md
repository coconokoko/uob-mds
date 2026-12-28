# Art direction

What each part of the world looks like. Colour names in `code` are palette keys; see [palettes.md](palettes.md).

## Terrain

- **Biomes are coloured per face:** grass, sand and stone, each with a cliff variant. Borders stay clean, neither jagged nor smoothed: a face whose neighbours mostly belong to another biome joins them.
- **Each biome has a low → high gradient by height**, interpolated per vertex so it is seamless across faces.
- Plains and high hills, with cliff edges where the slope is steep.

## Water

- A gradient from the centre of the view outward (`waterC` → `waterR`).
- A **foam line** at the shore. Options: **lapping**; a **double line** that moves outward and breaks into shrinking pieces; and a **polygon edge** (coarser ocean mesh). Foam motion can be paused.

## Grass

- Thin **rounded strokes** (capsule shape), not rectangles. Blades stand straight and **sway left and right** in wind waves.
- Blades turn to face the camera around their own up axis.
- **The base is exactly the ground colour under the blade**, using the same height gradient. The tip is **brighter in value at the same hue and saturation**: RGB scaled up, capped so no channel clips.
- Grass grows in **clumps** around trees, bushes and houses, plus open fields. Clump edges are shorter.
- Blades fade out with distance and are culled past the planet's curve.

## Trees and bushes

- **Oak only.** The canopy is 3 to 5 squashed blocks, slightly narrower at the top, with softened edges and a gentle low → high gradient.
- **Trunk:** a flared root collar, tapering from a wide base to a slim top, with a slight random lean.
- **Branches: the bare minimum.** At most two, only to side canopies that stick out past the main one. Each is about 40% of the trunk's width where it leaves, narrowing to half that. No twigs.
- Bushes are cuboid blobs with the same treatment.

## Buildings

- Pitched red roofs with chimneys (some palettes change the roof colour). Walls have a low → high gradient; roofs are flat-coloured.
- Taller houses get a row of windows per storey, front and sides.

## Clouds

- **Solid puffy rounded blocks**, bulging and slightly wonky, coloured as **one mass**. The sides of the top block use the top colour.
- They wrap gently around the planet's curve and drift along latitude lines.
- They **appear and disappear almost imperceptibly**: a 14 s fade, fully opaque at 20% of it, then still growing to full size.
- **Mostly over water, and big there; few and small over land**, where they also age faster.

## Sky and atmosphere

- **Sky:** a slow swirl of four colours on a dome centred on the camera. Stars fade out on bright skies.
- **Parallax:** the sky turns at a third of the planet's speed.
- **Distance haze** tints land and objects toward the haze colour (`bg`), between a start and a full distance measured as a percentage of the planet's width.
- **Air** is a thin shell around the planet whose density falls with height, in the colour `glow`. It uses the same distance scale as the haze, and produces the halo.

## Tried and removed

| Part | Don't add |
| --- | --- |
| Light | Hard 2-tone or 3-tone ramps, a day/night cycle |
| Water | Shallow-water band, trailing wash, glints, whitecaps |
| Grass | Rectangular blades, leaning blades, tips mixed toward white |
| Trees | Other species, twigs, extra branches |
| Buildings | Flat-roofed blocks |
| Clouds | Layered puffs, flat sprites |
| Atmosphere | A separate rim glow |
