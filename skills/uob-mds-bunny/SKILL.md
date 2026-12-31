---
name: uob-mds-bunny
description: The 3D model of Bunny, the UOB mascot and guide character, with its rig, animations and face controls. Use when showing Bunny in 3D, making the dialogue portrait and its moods, choosing an animation for a line of dialogue, showing the bunny citizens (adult and child), or changing any of these models.
---

# Bunny, the UOB mascot

A low poly, rigged and animated model: 5,408 triangles, 47 bones, 14 animations at 30 fps, flat cel shading.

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
| Seeing every animation, or a crowd of citizens walking around with Bunny | [viewer.html](assets/viewer.html), served over HTTP |

## Bunny citizens

An adult and a child for the people Bunny meets: 1,348 triangles and 28 bones each, light enough for a small crowd. They have no dark face, goggles or scarf, and no UOB marks on their clothes; keep those for Bunny. They wear mittens: each hand has the bones `Fingers1`, `Fingers2`, `Thumb1` and `Thumb2`, and they have 12 of Bunny's 14 animations: not `Count` or `OK`, which need separate fingers. All other bone, animation and face control names match Bunny's, so the same code drives all three. Against Bunny's height, the adult is 1.07 and the child 0.70. Rebuild them with `python build_bunny.py adult` or `python build_bunny.py child`.

Each has eight outfits, with different shirts and trousers as well as colours. The model comes in the first one; for another, put its picture in place of the model's texture. The colours and patterns are in `OUTFITS` in `build_bunny.py`.

| Citizen | In the model | Other textures, `assets/UOB_Citizen_<Adult or Child>_Palette_<outfit>.png` |
| --- | --- | --- |
| Adult | Teal | `Coral` (T-shirt, shorts), `Plum` (striped jumper), `Leaf` (dungarees), `Rose` (heart T-shirt, turn-ups), `Denim` (open jacket), `Smart` (waistcoat and tie), `Sunny` (colour-block jumper) |
| Child | Yellow | `Sky` (sailor stripes, shorts), `Mint` (dungarees), `Pink` (heart T-shirt, shorts), `Lilac` (star jumper), `Tomato` (striped jumper), `Carrot` (carrot top), `Ocean` (open jacket, shorts) |

## Not decided yet

- **Lip sync.** `Talk` moves the mouth in a fixed rhythm; it is not matched to the words.
- **Live or image portrait.** Whether the box shows the live model or pictures rendered from it.
- **Unity and Unreal.** The files are checked in Blender and three.js only.
