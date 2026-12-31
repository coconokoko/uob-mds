---
name: uob-mds-bunny
description: The 3D model of Bunny, the UOB mascot and guide character, with its rig, animations and face controls. Use when showing Bunny in 3D, making the dialogue portrait and its moods, choosing an animation for a line of dialogue, showing the bunny citizens (adult and child), or changing any of these models.
---

# Bunny, the UOB mascot

A low poly, rigged and animated model: 5,408 triangles, 47 bones, 17 animations at 30 fps, flat cel shading.

## Core rules (always)

1. **Use the model as it is.** Load [assets/UOB_Bunny.glb](assets/UOB_Bunny.glb); don't rebuild Bunny from primitives.
2. **Dialogue rules come first.** `uob-mds-standards` (references/dialogue.md) decides how Bunny talks: a portrait in the dialogue box, not a 3D guide walking around. This skill supplies what the portrait shows.
3. **Flat cel shading, neutral light.** One light tone and one shadow tone, no shine on the goggles. Each part has its own colour gradient in the texture; to change them, use the Gradient panel in `viewer.html`, put its copied settings in `assets/UOB_Bunny_Gradients.json` and run `build_bunny.py`.
4. **Rounded face shapes.** Eyes and mouth never have sharp corners.
5. **Change the script, not the models.** `build_bunny.py` overwrites every model file.

## Which file to use

| Task | Use |
| --- | --- |
| Choosing an animation or mood, moving the eyes and mouth, loading in three.js, rebuilding | [animations.md](references/animations.md) |
| Bunny with all animations | [UOB_Bunny.glb](assets/UOB_Bunny.glb) |
| An adult bunny citizen | [UOB_Citizen_Adult.glb](assets/UOB_Citizen_Adult.glb) |
| A child bunny citizen | [UOB_Citizen_Child.glb](assets/UOB_Citizen_Child.glb) |
| Editing in Blender | [UOB_Bunny.blend](assets/UOB_Bunny.blend) |
| The goggles on their own | [UOB_Bunny_Goggles.glb](assets/UOB_Bunny_Goggles.glb) |
| The ledge used in `Peek` | [UOB_Bunny_Ledge.glb](assets/UOB_Bunny_Ledge.glb) |
| Seeing every animation, or a crowd of citizens walking around | [viewer.html](assets/viewer.html), served over HTTP |

## Bunny citizens

An adult and a child for the people Bunny meets: 1,348 triangles and 28 bones each, light enough for a small crowd. They have no dark face, goggles or scarf, and no UOB marks on their clothes; keep those for Bunny. They wear mittens: each hand has the bones `Fingers1`, `Fingers2`, `Thumb1` and `Thumb2`, and they have 12 of Bunny's 17 animations: not `Count`, `OK`, `Peek`, `Leap` or `FistPump`. All other bone, animation and face control names match Bunny's, so the same code drives all three. Against Bunny's height, the adult is 1.07 and the child 0.70. Rebuild them with `python build_bunny.py adult` or `python build_bunny.py child`.

Each has six outfits. The model comes in the first one; for another, put its picture in place of the model's texture. The colours are in `OUTFITS` in `build_bunny.py`.

| Citizen | In the model | Other textures, `assets/UOB_Citizen_<Adult or Child>_Palette_<outfit>.png` |
| --- | --- | --- |
| Adult | Teal | `Coral`, `Plum`, `Leaf`, `Rose`, `Denim` |
| Child | Yellow | `Sky`, `Mint`, `Pink`, `Lilac`, `Tomato` |

## Not decided yet

- **Lip sync.** `Talk` moves the mouth in a fixed rhythm; it is not matched to the words.
- **Live or image portrait.** Whether the box shows the live model or pictures rendered from it.
- **Unity and Unreal.** The files are checked in Blender and three.js only.
